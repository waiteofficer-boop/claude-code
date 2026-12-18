"""Ponte Blender -> motor (16/12/2026): renderiza os fundos de um plano no Blender (Eevee, luz física) com a MESMA câmera do motor.
uso: xvfb-run -a blender -b -P bl_render.py -- cena.py shot.json pasta_saida
- shot.json: {scene, cams:[{pos, look, fov, ...}], hide:[...]} nas coordenadas do motor (Y pra cima, câmera olha pra -Z, como o three.js)
- cena.py: monta o cenário em coordenadas Blender (Z pra cima); a conversão é (x, y, z)_motor -> (x, -z, y)_blender
- saída: 0000.jpg ... e cam.json com a matriz projeção*vista (pv, coluna-major) por quadro, igual ao gravador antigo"""
import bpy, sys, json, os, math
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
CENA, SHOT, OUT = argv[0], argv[1], argv[2]
os.makedirs(OUT, exist_ok=True)
S = json.load(open(SHOT))
G = {'__file__': CENA, 'SHOT': S}
exec(open(CENA).read(), G)                      # a cena define construir(S) e (opcional) por_quadro(f, c)
if 'construir' in G: G['construir'](S)
sc = bpy.context.scene
W, H = 1080, 1920
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = int(S.get('res', 100))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
cam = bpy.data.objects.get('CamMotor')
if cam is None:
    cd = bpy.data.cameras.new('CamMotor'); cam = bpy.data.objects.new('CamMotor', cd); sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = S.get('near', 0.3); cam.data.clip_end = 20000   # near 0.05 dava briga de profundidade (superfícies coladas piscando) em plano aberto
def b(v): return Vector((v[0], -v[2], v[1]))
def pv_three(c, near=0.05, far=3000.0):
    f = 1.0 / math.tan(math.radians(c.get('fov', 40)) / 2); asp = W / H
    P = Matrix(((f / asp, 0, 0, 0), (0, f, 0, 0), (0, 0, (far + near) / (near - far), 2 * far * near / (near - far)), (0, 0, -1, 0)))
    p = Vector(c['pos']); z = (p - Vector(c['look'])).normalized()
    x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x)
    Mw = Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))
    M = P @ Mw.inverted()
    return [M[r][cc] for cc in range(4) for r in range(4)]     # coluna-major (igual ao three.js)
camjs = []
# ANTI-PISCA (dono, 17/12/2026): a câmera vira animação de verdade (1 chave por quadro) e o Eevee liga o motion blur.
# Sem isso, padrão repetido (janelas, pedras, telhas, árvores) pisca/estroboscopa quando a câmera anda rápido.
cam.rotation_mode = 'QUATERNION'
for f, c in enumerate(S['cams']):
    pos, look = b(c['pos']), b(c['look'])
    cam.location = pos; cam.keyframe_insert('location', frame=f + 1)
    cam.rotation_quaternion = (look - pos).to_track_quat('-Z', 'Y'); cam.keyframe_insert('rotation_quaternion', frame=f + 1)
    cam.data.angle_y = math.radians(c.get('fov', 40)); cam.data.keyframe_insert('lens', frame=f + 1)
if cam.animation_data and cam.animation_data.action:
    for fc in cam.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
sc.frame_start, sc.frame_end = 1, max(1, len(S['cams']))
sc.eevee.use_motion_blur = S.get('blur', True); sc.eevee.motion_blur_shutter = S.get('obturador', 0.5)
sc.eevee.motion_blur_position = 'CENTER'; sc.eevee.motion_blur_steps = 1
# RETOMAR (17/12/2026): a máquina pode reiniciar no meio. Quadro já feito DESTE render (mais novo que a marca _inicio) é pulado.
MARCA = os.path.join(OUT, '_inicio')
if not os.path.exists(MARCA): open(MARCA, 'w').close()
t_ini = os.path.getmtime(MARCA)
for f, c in enumerate(S['cams']):
    alvo = os.path.join(OUT, '%04d.jpg' % f)
    if os.path.exists(alvo) and os.path.getmtime(alvo) > t_ini:
        camjs.append({'pv': pv_three(c)}); continue
    sc.frame_set(f + 1)
    if 'near' not in S: cam.data.clip_start = max(0.3, min(4.0, 0.02 * c['pos'][1]))   # câmera alta (aérea): near maior = mais precisão de profundidade
    if 'por_quadro' in G: G['por_quadro'](f, c)
    sc.render.filepath = os.path.join(OUT, '%04d.jpg' % f)
    bpy.ops.render.render(write_still=True)
    camjs.append({'pv': pv_three(c)})
json.dump(camjs, open(os.path.join(OUT, 'cam.json'), 'w'))
os.remove(MARCA)
print('OK', len(camjs))
