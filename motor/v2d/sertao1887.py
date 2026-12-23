"""SERTÃO DA BAHIA, 1784-1888 — o meteorito do Bendegó. Cenário realista no Blender (Eevee), texturas de foto CC0.
Coordenadas do MOTOR (x leste, y pra cima, z norte). Relevo: terreno1887.py (riacho seco perto de z = 0, morro do achado ao sul).
Peças:
- caatinga: chão de terra avermelhada com cascalho, mandacarus, arbustos secos, árvores baixas, capim seco (instâncias GN);
- o meteorito ('pedra'): ferro escuro com ferrugem e as 'marcas de dedo' (regmaglifos), 2,2 x 1,45 m;
- carro de boi de 1785 ('carro85': 2 rodas de madeira maciça + 12 juntas de bois);
- a expedição de 1887 ('carro87': carretão de 4 rodas sobre trilhos, 10 juntas de bois, trabalhadores, trilhos na frente, acampamento);
- gado pastando (1784), a estrada até a estação de Jacuricy com o trem a vapor;
- longe: o Paço de São Cristóvão (Museu Nacional) com gramado e palmeiras imperiais, e o salão com a pedra no pedestal.
SHOT: 'mostra' (coleções opcionais a mostrar: carro1785, gado, expedicao, estacao), 'pos' {obj: [x,y,z,rx,ry,rz]},
'anim' {obj: [(t, [x,y,z], [rx,ry,rz]), ...]} (segundos do plano; vira keyframe = motion blur), 'tarde' (sol baixo)."""
import bpy, math, random, os, sys
from mathutils import Vector, noise, Quaternion
D = os.path.dirname(os.path.abspath(__file__))
if D not in sys.path: sys.path.insert(0, D)
import terreno1887 as T
TEX = os.path.join(D, 'tex')
S_ = SHOT if 'SHOT' in globals() else {}


def B(x, y, z): return (x, -z, y)


def limpa():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)


def mat_foto(nome, tex_id, tam=4.0, tint=(1, 1, 1), rough=None, metal=0.0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; bs = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tam,) * 3
    L.new(geo.outputs['Position'], mp.inputs['Vector'])
    def img(suf, cor=True):
        p = os.path.join(TEX, tex_id, '%s_1K-JPG_%s.jpg' % (tex_id, suf))
        if not os.path.exists(p): return None
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.25
        if not cor: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    c = img('Color')
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
    L.new(c.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1); L.new(mix.outputs[2], bs.inputs['Base Color'])
    r = img('Roughness', False)
    if r and rough is None: L.new(r.outputs['Color'], bs.inputs['Roughness'])
    else: bs.inputs['Roughness'].default_value = rough if rough is not None else 0.8
    n = img('NormalGL', False)
    if n:
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.7
        L.new(n.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Metallic'].default_value = metal
    return m


def mat_cor(nome, cor, rough=0.6, metal=0.0, emis=0.0, ruido=0.0, alpha=1.0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; bs = N['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*cor, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    if ruido:                                                         # variação de cor (couro, pelagem, madeira) pra não parecer plástico
        tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; L.new(nz.outputs['Fac'], mx.inputs['Factor'])
        mx.inputs[6].default_value = (*cor, 1); mx.inputs[7].default_value = (1 - ruido, 1 - ruido, 1 - ruido, 1)
        L.new(mx.outputs[2], bs.inputs['Base Color'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
    if emis:
        bs.inputs['Emission Color'].default_value = (*cor, 1); bs.inputs['Emission Strength'].default_value = emis
    if alpha < 1:
        bs.inputs['Alpha'].default_value = alpha; m.blend_method = 'BLEND'; m.shadow_method = 'NONE'
    return m


def caixa(nome, cx, cy, cz, sx, sy, sz, mat, col=None, rot=0.0):
    hx, hy, hz = sx / 2, sz / 2, sy / 2
    V = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new(nome, me); o.location = B(cx, cy, cz); o.rotation_euler[2] = rot
    (col or bpy.context.scene.collection).objects.link(o)
    return o


def _move(o, col):
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o)


def colecao(nome):
    c = bpy.data.collections.get(nome) or bpy.data.collections.new(nome)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c


def juntar(partes, nome, col):
    bpy.ops.object.select_all(action='DESELECT')
    for p in partes: p.select_set(True)
    bpy.context.view_layer.objects.active = partes[0]; bpy.ops.object.join()
    o = bpy.context.object; o.name = nome
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)   # origem no chão (0,0,0), sem giro/escala herdados da 1ª peça
    _move(o, col); return o


def prim(tipo, mat, **k):
    getattr(bpy.ops.mesh, 'primitive_%s_add' % tipo)(**k)
    o = bpy.context.object
    if mat: o.data.materials.append(mat)
    return o


def galho(mat, r, p0, p1):
    """cilindro de p0 a p1 (coordenadas do Blender)"""
    d = p1 - p0
    o = prim('cylinder', mat, vertices=5, radius=r, depth=d.length, location=(p0 + p1) / 2)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o


def metabola(nome, elems, mat, res=0.06):
    """forma orgânica (boi, gente) com metaballs, convertida em malha"""
    mb = bpy.data.metaballs.new(nome); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    for e in elems:
        el = mb.elements.new(); el.type = e[0]; el.co = e[1]; el.radius = e[2]
        if e[0] in ('ELLIPSOID', 'CAPSULE'):
            sz = e[3]; el.size_x, el.size_y, el.size_z = sz if e[0] == 'ELLIPSOID' else (sz, 0, 0)
        if len(e) > 4: el.rotation = e[4]
    o = bpy.data.objects.new(nome, mb); bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o


VERT = Quaternion((0, 1, 0), math.radians(90))       # cápsula deitada -> em pé


def remesh(o, voxel):
    """une as peças numa malha só, orgânica (sem emendas)"""
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    o.data.remesh_voxel_size = voxel; bpy.ops.object.voxel_remesh()
    m = o.modifiers.new('suave', 'SMOOTH'); m.factor = 0.6; m.iterations = 2
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
    return o


def boi(nome, mat, chifre, col, cabeca_baixa=False):
    """boi zebu (de carro): corpo, cupim, barbela, pescoço, cabeça, pernas afinando — fundidos por remesh; chifres e cascos à parte"""
    hd = -0.40 if cabeca_baixa else 0.0
    P = []
    def esf(c, r, sc):
        o = prim('uv_sphere', mat, segments=24, ring_count=12, radius=r, location=c); o.scale = sc; P.append(o)
    def perna(x, y):
        o = prim('cone', mat, vertices=12, radius1=0.055, radius2=0.12, depth=1.0, location=(x, y, 0.55)); P.append(o)
        j = prim('uv_sphere', mat, segments=10, ring_count=6, radius=0.075, location=(x + 0.02, y, 0.40)); P.append(j)
    esf((0, 0, 1.25), 1.0, (1.20, 0.38, 0.40))           # corpo
    esf((-0.55, 0, 1.28), 1.0, (0.52, 0.38, 0.40))       # anca
    esf((0.60, 0, 1.58), 0.22, (1.2, 0.8, 1.0))          # cupim
    esf((0.92, 0, 0.98), 1.0, (0.30, 0.09, 0.30))        # barbela
    n = prim('cylinder', mat, vertices=16, radius=0.22, depth=0.75, location=(1.12, 0, 1.38 + hd * 0.4)); n.rotation_euler = (0, math.radians(60 if not cabeca_baixa else 110), 0); P.append(n)
    esf((1.50, 0, 1.40 + hd), 1.0, (0.40, 0.17, 0.20))   # cabeça
    esf((1.82, 0, 1.24 + hd), 0.15, (1.1, 1.0, 0.85))    # focinho
    for x in (0.80, -0.72):
        for y in (0.20, -0.20): perna(x, y)
    t = prim('cylinder', mat, vertices=8, radius=0.04, depth=0.8, location=(-1.12, 0, 0.92)); P.append(t)
    corpo = juntar(P, nome, col); remesh(corpo, 0.03)
    corpo.data.materials.clear(); corpo.data.materials.append(mat)
    partes = [corpo]
    for s in (1, -1):
        c = prim('cone', chifre, vertices=10, radius1=0.05, radius2=0.01, depth=0.34, location=(1.40, s * 0.17, 1.64 + hd))
        c.rotation_euler = (s * math.radians(-35), math.radians(-15), 0); partes.append(c)
        o = prim('uv_sphere', mat, segments=10, ring_count=6, radius=0.12, location=(1.34, s * 0.25, 1.48 + hd)); o.scale = (0.5, 1.4, 0.35); partes.append(o)
    for x in (0.80, -0.72):
        for y in (0.20, -0.20):
            partes.append(prim('cylinder', chifre, vertices=10, radius=0.065, depth=0.08, location=(x, y, 0.04)))
    return juntar(partes, nome, col)


def gente(nome, camisa, calca, pele, chapeu, col, braco_frente=False):
    """trabalhador da expedição: calça, camisa, pele e chapéu de couro de vaqueiro (peças lisas com material próprio)"""
    MC = mat_cor(nome + '_cam', camisa, rough=0.85, ruido=0.15); MP = mat_cor(nome + '_cal', calca, rough=0.85, ruido=0.15); MK = mat_cor('pele_%s' % str(pele), pele, rough=0.6)
    P = []
    for y in (0.10, -0.10):
        P.append(prim('cone', MP, vertices=10, radius1=0.065, radius2=0.10, depth=0.86, location=(0, y, 0.45)))
        P.append(prim('uv_sphere', MP, segments=10, ring_count=6, radius=0.07, location=(0.04, y, 0.04)))
    o = prim('uv_sphere', MP, segments=14, ring_count=8, radius=0.19, location=(0, 0, 0.92)); o.scale = (0.75, 1.0, 0.55); P.append(o)
    o = prim('cylinder', MC, vertices=14, radius=0.17, depth=0.55, location=(0, 0, 1.22)); o.scale = (0.7, 1.15, 1.0); P.append(o)
    o = prim('uv_sphere', MC, segments=14, ring_count=8, radius=0.2, location=(0, 0, 1.46)); o.scale = (0.7, 1.12, 0.45); P.append(o)
    for y in (0.25, -0.25):
        if braco_frente:
            a = prim('cylinder', MC, vertices=8, radius=0.055, depth=0.55, location=(0.22, y, 1.30)); a.rotation_euler = (0, math.radians(80), 0); P.append(a)
            P.append(prim('uv_sphere', MK, segments=8, ring_count=5, radius=0.06, location=(0.50, y, 1.33)))
        else:
            P.append(prim('cylinder', MC, vertices=8, radius=0.055, depth=0.58, location=(0, y, 1.17)))
            P.append(prim('uv_sphere', MK, segments=8, ring_count=5, radius=0.06, location=(0, y, 0.86)))
    P.append(prim('cylinder', MK, vertices=8, radius=0.05, depth=0.12, location=(0, 0, 1.56)))
    o = prim('uv_sphere', MK, segments=14, ring_count=8, radius=0.115, location=(0, 0, 1.68)); o.scale = (1.0, 0.9, 1.1); P.append(o)
    P.append(prim('cylinder', chapeu, vertices=16, radius=0.25, depth=0.025, location=(0, 0, 1.77)))
    o = prim('uv_sphere', chapeu, segments=14, ring_count=7, radius=0.125, location=(0, 0, 1.80)); o.scale = (1, 1, 0.75); P.append(o)
    g = juntar(P, nome, col)
    for p in g.data.polygons: p.use_smooth = True
    return g


def pedra_malha(nome, mat, col):
    """o meteorito: ferro, 2,2 x 1,45 m, achatado, com regmaglifos (as 'marcas de dedo' do fogo da entrada na atmosfera)"""
    o = prim('ico_sphere', mat, subdivisions=5, radius=1.0, location=(0, 0, 0))
    me = o.data
    for v in me.vertices:
        p = v.co.copy()
        n = noise.noise(p * 1.3) * 0.16 + noise.noise(p * 3.1 + Vector((5, 1, 2))) * 0.05
        cel = noise.voronoi(p * 3.5)[0][0] if hasattr(noise, 'voronoi') else 0.0
        v.co = p * (1.0 + n - 0.06 * max(0.0, 0.35 - cel))
    for p in me.polygons: p.use_smooth = True
    o.scale = (1.10, 0.72, 0.40)
    bpy.ops.object.transform_apply(scale=True)
    o.name = nome; _move(o, col)
    return o


def mat_pedra():
    m = bpy.data.materials.new('meteorito'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; bs = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 5.0; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ferr = N.new('ShaderNodeTexImage'); ferr.image = bpy.data.images.load(os.path.join(TEX, 'Rust004', 'Rust004_1K-JPG_Color.jpg'), check_existing=True)
    ferr.projection = 'BOX'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.8, 0.8, 0.8); L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], ferr.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0.07, 0.06, 0.055, 1)
    L.new(ferr.outputs['Color'], mx.inputs[7]); L.new(nz.outputs['Fac'], mx.inputs['Factor'])
    L.new(mx.outputs[2], bs.inputs['Base Color'])
    bs.inputs['Metallic'].default_value = 0.6; bs.inputs['Roughness'].default_value = 0.55
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.04
    L.new(vo.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
    return m


def espalha(nome, tmpl, pts, col, esc=(0.7, 1.3)):
    """instâncias (Geometry Nodes) do modelo nos pontos (coordenadas do motor), giro e escala sorteados"""
    me = bpy.data.meshes.new(nome); me.from_pydata([B(*p) for p in pts], [], []); me.update()
    o = bpy.data.objects.new(nome, me); col.objects.link(o)
    ng = bpy.data.node_groups.new(nome + '_gn', 'GeometryNodeTree')
    ng.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    iop = N.new('GeometryNodeInstanceOnPoints'); oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = tmpl
    rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'; rr.inputs['Max'].default_value = (0, 0, 6.283); rr.inputs['Min'].default_value = (0, 0, 0)
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; rs.inputs[2].default_value = esc[0]; rs.inputs[3].default_value = esc[1]
    L.new(gi.outputs['Geometry'], iop.inputs['Points']); L.new(oi.outputs['Geometry'], iop.inputs['Instance'])
    L.new(rr.outputs[0], iop.inputs['Rotation']); L.new(rs.outputs[1], iop.inputs['Scale'])
    L.new(iop.outputs['Instances'], go.inputs['Geometry'])
    o.modifiers.new('gn', 'NODES').node_group = ng
    return o


def morro(nome, cx, cz, r, h, mat, col, seed=0, n=110):
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    V, F = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -r + 2 * r * i / n; z = -r + 2 * r * j / n; d = math.hypot(x, z) / r; y = 0.0
            if d < 1:
                y = h * (math.cos(d * math.pi / 2) ** 1.6)
                y *= 1 + 0.22 * math.sin(x * 0.004 + ph[0]) * math.sin(z * 0.005 + ph[1]) + 0.06 * math.sin(x * 0.011 + z * 0.007 + ph[2])
            V.append((x, -z, y - 1.0))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i; F.append((a, a + n + 1, a + n + 2, a + 1))
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); me.update(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(nome, me); o.location = B(cx, 0, cz); col.objects.link(o); return o


def mat_serra():
    """serra seca do sertão: mato ralo marrom-oliva nas partes planas, pedra cinza nas íngremes"""
    m = bpy.data.materials.new('serra'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; bs = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry')
    def tex(tid, tam, tint):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tam,) * 3; L.new(geo.outputs['Position'], mp.inputs['Vector'])
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, tid, '%s_1K-JPG_Color.jpg' % tid), check_existing=True)
        t.projection = 'BOX'; t.projection_blend = 0.3; L.new(mp.outputs['Vector'], t.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        L.new(t.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); return mx.outputs[2]
    mato = tex('Ground068', 140, (0.55, 0.47, 0.36)); pedra = tex('Rock022', 90, (0.85, 0.80, 0.74))
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], cr.inputs['Fac']); cr.color_ramp.elements[0].position = 0.62; cr.color_ramp.elements[1].position = 0.82
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cr.outputs['Color'], mx.inputs['Factor']); L.new(pedra, mx.inputs[6]); L.new(mato, mx.inputs[7])
    L.new(mx.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.95
    return m


def mat_chao():
    """chão do sertão: terra vermelha com cascalho + manchas de areia clara e de capim seco (sem repetição visível)"""
    m = bpy.data.materials.new('chao_sertao'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; bs = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry')
    def tex(tid, tam, tint, suf='Color', cor=True):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tam,) * 3; L.new(geo.outputs['Position'], mp.inputs['Vector'])
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, tid, '%s_1K-JPG_%s.jpg' % (tid, suf)), check_existing=True)
        if not cor: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.2; L.new(mp.outputs['Vector'], t.inputs['Vector'])
        if not cor: return t.outputs['Color']
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        L.new(t.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); return mx.outputs[2]
    terra = tex('Ground107', 3.0, (0.78, 0.58, 0.46)); areia = tex('Ground026', 5.0, (0.80, 0.66, 0.52)); capim = tex('Ground068', 4.0, (0.70, 0.58, 0.40))
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.025; n1.inputs['Detail'].default_value = 4; L.new(geo.outputs['Position'], n1.inputs['Vector'])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 0.05; n2.inputs['Detail'].default_value = 3; L.new(geo.outputs['Position'], n2.inputs['Vector'])
    c1 = N.new('ShaderNodeValToRGB'); L.new(n1.outputs['Fac'], c1.inputs['Fac']); c1.color_ramp.elements[0].position = 0.45; c1.color_ramp.elements[1].position = 0.60
    c2 = N.new('ShaderNodeValToRGB'); L.new(n2.outputs['Fac'], c2.inputs['Fac']); c2.color_ramp.elements[0].position = 0.55; c2.color_ramp.elements[1].position = 0.68
    m1 = N.new('ShaderNodeMix'); m1.data_type = 'RGBA'; L.new(c1.outputs['Color'], m1.inputs['Factor']); L.new(terra, m1.inputs[6]); L.new(areia, m1.inputs[7])
    m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; L.new(c2.outputs['Color'], m2.inputs['Factor']); L.new(m1.outputs[2], m2.inputs[6]); L.new(capim, m2.inputs[7])
    L.new(m2.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.95
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.8; L.new(tex('Ground107', 3.0, None, 'NormalGL', False), nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    return m


def construir(S):
    limpa()
    random.seed(1887)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    ee.taa_render_samples = S.get('amostras', 16); ee.use_gtao = S.get('gtao', True); ee.gtao_distance = 4.0; ee.use_soft_shadows = S.get('soft', True)
    ee.shadow_cascade_size = '2048'; ee.use_ssr = S.get('ssr', True)
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    TARDE = bool(S.get('tarde'))
    sc.view_settings.exposure = S.get('expo', 0.0)
    # ---------- céu e sol do sertão (forte, quase sem nuvem) ----------
    w = bpy.data.worlds.new('Ceu'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bgn = nt.nodes['Background']
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(TEX, 'ceu_2k.hdr'))
    mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(S.get('ceu_rot', 40)))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    if TARDE:                                                         # fim de tarde: céu esquentado
        mixc = nt.nodes.new('ShaderNodeMix'); mixc.data_type = 'RGBA'; mixc.blend_type = 'MULTIPLY'; mixc.inputs['Factor'].default_value = 1
        nt.links.new(env.outputs['Color'], mixc.inputs[6]); mixc.inputs[7].default_value = (1.25, 0.78, 0.55, 1); nt.links.new(mixc.outputs[2], bgn.inputs['Color'])
    else:
        nt.links.new(env.outputs['Color'], bgn.inputs['Color'])
    bgn.inputs['Strength'].default_value = S.get('ceu_forca', 0.9)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 100))
    sol = bpy.context.object; sol.name = 'Sol'; sol.data.angle = math.radians(0.6)
    alt = S.get('sol_alt', 9 if TARDE else 48)
    sol.data.energy = S.get('sol_forca', 3.2 if TARDE else 6.0); sol.data.color = (1.0, 0.62, 0.38) if TARDE else (1.0, 0.92, 0.80)
    sol.rotation_euler = (math.radians(90 - alt), 0, math.radians(S.get('sol_az', 230 if TARDE else 145)))
    sol.data.shadow_cascade_max_distance = S.get('sombra_dist', 600); sol.data.shadow_cascade_count = 4; sol.data.use_contact_shadow = True
    sc.view_layers[0].use_pass_mist = True
    w.mist_settings.start = S.get('mist_ini', 500); w.mist_settings.depth = S.get('mist_prof', 6000); w.mist_settings.falloff = 'QUADRATIC'
    sc.use_nodes = True; cn = sc.node_tree; cn.nodes.clear()
    rl = cn.nodes.new('CompositorNodeRLayers'); mx = cn.nodes.new('CompositorNodeMixRGB'); mx.blend_type = 'MIX'
    mx.inputs[2].default_value = (0.86, 0.80, 0.70, 1) if not TARDE else (0.95, 0.62, 0.42, 1)
    mul = cn.nodes.new('CompositorNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = S.get('poeira', 0.22)
    cn.links.new(rl.outputs['Mist'], mul.inputs[0]); cn.links.new(mul.outputs[0], mx.inputs[0]); cn.links.new(rl.outputs['Image'], mx.inputs[1])
    out = cn.nodes.new('CompositorNodeComposite'); cn.links.new(mx.outputs[0], out.inputs['Image'])

    # ---------- materiais ----------
    CHAO = mat_chao(); SERRA = mat_serra(); PEDRA = mat_pedra()
    MAD = mat_foto('madeira', 'Wood049', 1.5, (0.85, 0.72, 0.58)); MADV = mat_foto('madeira_velha', 'WoodSiding008', 2.0, (1.1, 1.0, 0.9))
    FERRO = mat_cor('ferro', (0.10, 0.10, 0.11), rough=0.45, metal=0.85)
    CASCA = mat_foto('casca', 'Bark007', 0.8, (0.85, 0.82, 0.78)); FOLHA = mat_cor('folha_caatinga', (0.20, 0.23, 0.11), rough=0.85, ruido=0.45)
    SECO = mat_cor('galho_seco', (0.30, 0.27, 0.24), rough=0.9, ruido=0.3); CACTO = mat_cor('mandacaru', (0.20, 0.33, 0.20), rough=0.55, ruido=0.25)
    CAPIM = mat_cor('capim_seco', (0.72, 0.60, 0.36), rough=0.9, ruido=0.3)
    BOIS = [mat_cor('boi_%d' % i, c, rough=0.75, ruido=0.25) for i, c in enumerate([(0.42, 0.38, 0.33), (0.24, 0.22, 0.20), (0.17, 0.09, 0.05), (0.50, 0.47, 0.42), (0.08, 0.06, 0.05)])]
    CHIF = mat_cor('chifre', (0.22, 0.20, 0.17), rough=0.5)
    COURO = mat_cor('couro', (0.36, 0.22, 0.12), rough=0.7, ruido=0.2)
    CAL = mat_foto('cal', 'Concrete034', 6, (1.15, 1.10, 1.0), rough=0.8); TELHA = mat_foto('telha', 'RoofingTiles006', 3, (1.0, 0.82, 0.70))
    LONA = mat_cor('lona', (0.85, 0.80, 0.68), rough=0.9, ruido=0.15)

    cG = colecao('chao'); cV = colecao('vegetacao'); cM = colecao('serras'); cT = colecao('modelos')
    # ---------- chão: plano grande + retalho com o relevo (riacho e morro) ----------
    for k, (cx_, cz_, sx_, sz_) in enumerate([(0, 15125, 60000, 29750), (0, -15125, 60000, 29750), (15125, 0, 29750, 500), (-15125, 0, 29750, 500)]):
        caixa('chao%d' % k, cx_, -0.5, cz_, sx_, 1.0, sz_, CHAO, cG)          # moldura em volta do retalho (sem tampar o riacho)
    n = 300; R = T.PATCH
    V, F = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -R + 2 * R * i / n; z = -R + 2 * R * j / n
            V.append(B(x, T.H(x, z), z))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i; F.append((a, a + n + 1, a + n + 2, a + 1))
    me = bpy.data.meshes.new('relevo'); me.from_pydata(V, [], F); me.update(); me.materials.append(CHAO)
    for p in me.polygons: p.use_smooth = True
    cG.objects.link(bpy.data.objects.new('relevo', me))
    # pedras soltas no leito do riacho (seixos)
    SEIXO = mat_foto('seixo', 'Rock030', 1.0, (1.0, 0.92, 0.85))
    sx = prim('ico_sphere', SEIXO, subdivisions=2, radius=0.3); sx.scale = (1.3, 1.0, 0.6); _move(sx, cT); sx.location = (90000, 0, 0)
    pts = []
    for k in range(700):
        x = random.uniform(-240, 240); z = T.meandro(x) + random.uniform(-6, 6)
        pts.append((x, T.H(x, z) + 0.05, z))
    espalha('seixos', sx, pts, cV, (0.4, 1.6))

    # ---------- serras ao redor (Monte Santo) ----------
    for k, (x, z, r, h) in enumerate([(-2000, 2900, 1500, 360), (1700, 3900, 1800, 480), (3300, 900, 1300, 280), (-3100, -400, 1600, 400),
                                      (600, -2700, 1400, 320), (-2600, 5200, 2000, 560), (4300, -2600, 1700, 360), (-4200, -3400, 1800, 440), (300, 6500, 2600, 700)]):
        morro('serra%d' % k, x, z, r, h, SERRA, cM, seed=k + 3)

    # ---------- vegetação da caatinga (modelos + instâncias) ----------
    def arbusto(nome, seed, seco=False):
        rnd = random.Random(seed); partes = []
        for k in range(rnd.randint(9, 13)):
            a = rnd.uniform(0, 6.28); inc = math.radians(rnd.uniform(12, 55)); comp = rnd.uniform(0.9, 2.0)
            dv = Vector((math.sin(inc) * math.cos(a), math.sin(inc) * math.sin(a), math.cos(inc)))
            partes.append(galho(SECO, 0.018, Vector((0, 0, 0)), dv * comp))
            if (not seco and rnd.random() < 0.55) or rnd.random() < 0.15:
                for q in range(rnd.randint(3, 5)):
                    pz = dv * comp * rnd.uniform(0.6, 1.05) + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.1, 0.1)))
                    f = prim('ico_sphere', FOLHA, subdivisions=1, radius=rnd.uniform(0.13, 0.24), location=pz); f.scale = (1, 1, 0.7); partes.append(f)
        o = juntar(partes, nome, cT); o.location = (90000, 0, 0)
        for p_ in o.data.polygons: p_.use_smooth = True
        return o

    def arvore(nome, seed):
        rnd = random.Random(seed); partes = []
        h = rnd.uniform(2.2, 3.4)
        partes.append(prim('cylinder', CASCA, vertices=7, radius=0.12, depth=h, location=(0, 0, h / 2)))
        for k in range(5):
            a = rnd.uniform(0, 6.28); L_ = rnd.uniform(1.0, 1.8); p0 = Vector((0, 0, h * rnd.uniform(0.7, 0.95)))
            partes.append(galho(CASCA, 0.05, p0, p0 + Vector((math.cos(a) * L_ * 0.8, math.sin(a) * L_ * 0.8, L_ * 0.6))))
        for k in range(9):
            a = rnd.uniform(0, 6.28); rr = rnd.uniform(0.4, 1.6)
            f = prim('ico_sphere', FOLHA, subdivisions=2, radius=rnd.uniform(0.5, 0.85), location=(rr * math.cos(a), rr * math.sin(a), h + rnd.uniform(0.5, 1.3)))
            f.scale = (1.2, 1.2, 0.55); partes.append(f)
        o = juntar(partes, nome, cT); o.location = (90000, 0, 0)
        for p_ in o.data.polygons: p_.use_smooth = True
        return o

    def mandacaru(nome, seed):
        rnd = random.Random(seed); partes = []
        h = rnd.uniform(3.0, 5.0)
        partes.append(prim('cylinder', CACTO, vertices=9, radius=0.17, depth=h, location=(0, 0, h / 2)))
        for k in range(rnd.randint(2, 5)):
            a = rnd.uniform(0, 6.28); z0 = rnd.uniform(1.0, h * 0.6); L_ = rnd.uniform(0.5, 0.9); up = rnd.uniform(1.0, h - z0)
            b = prim('cylinder', CACTO, vertices=8, radius=0.12, depth=L_, location=(L_ / 2 * math.cos(a), L_ / 2 * math.sin(a), z0))
            b.rotation_euler = (math.radians(90) * -math.sin(a), math.radians(90) * math.cos(a), 0); partes.append(b)
            c = prim('cylinder', CACTO, vertices=8, radius=0.12, depth=up, location=(L_ * math.cos(a), L_ * math.sin(a), z0 + up / 2)); partes.append(c)
            partes.append(prim('uv_sphere', CACTO, segments=8, ring_count=5, radius=0.12, location=(L_ * math.cos(a), L_ * math.sin(a), z0 + up)))
        partes.append(prim('uv_sphere', CACTO, segments=9, ring_count=5, radius=0.17, location=(0, 0, h)))
        o = juntar(partes, nome, cT); o.location = (90000, 0, 0); return o

    def touceira(nome, seed):
        rnd = random.Random(seed); partes = []
        for k in range(14):
            a = rnd.uniform(0, 6.28); inc = rnd.uniform(5, 35); hh = rnd.uniform(0.35, 0.7)
            c = prim('cone', CAPIM, vertices=3, radius1=0.03, radius2=0.0, depth=hh, location=(0.08 * math.cos(a), 0.08 * math.sin(a), hh / 2))
            c.rotation_euler = (math.radians(inc) * -math.sin(a), math.radians(inc) * math.cos(a), 0); partes.append(c)
        o = juntar(partes, nome, cT); o.location = (90000, 0, 0); return o

    MOD = dict(arb=[arbusto('arb%d' % i, i) for i in range(3)] + [arbusto('arbs%d' % i, 10 + i, seco=True) for i in range(3)],
               arv=[arvore('arv%d' % i, 20 + i) for i in range(3)], cac=[mandacaru('cac%d' % i, 30 + i) for i in range(3)],
               cap=[touceira('cap%d' % i, 40 + i) for i in range(2)])

    # nada de planta grudada na câmera nem entre a câmera e o que ela olha (a câmera de cada plano vem no SHOT)
    CAMS_ = [c for i_, c in enumerate(S.get('cams', [])) if i_ % 4 == 0] + (S.get('cams', [])[-1:] if S.get('cams') else [])
    def na_frente(x, z):
        for c in CAMS_:
            px, pz = c['pos'][0], c['pos'][2]; lx, lz = c['look'][0], c['look'][2]
            dx, dz = lx - px, lz - pz; L2 = dx * dx + dz * dz
            if (x - px) ** 2 + (z - pz) ** 2 < 14.0 ** 2: return True
            if L2 > 1:
                k = ((x - px) * dx + (z - pz) * dz) / L2
                if 0 < k < 0.85:
                    qx, qz = px + k * dx, pz + k * dz
                    if (x - qx) ** 2 + (z - qz) ** 2 < (2.5 + 4.0 * min(1.0, k * 3)) ** 2 and c['pos'][1] < 40: return True
        return False

    def livre(x, z, extra=0.0):
        if na_frente(x, z): return False
        if abs(z - T.meandro(x)) < 9 + extra and abs(x) < 300: return False             # leito do riacho
        if abs(x) < 9 + extra and -190 < z < 0: return False                           # a descida do carro de 1785
        if abs(x - T.estrada_x(z)) < (18 if z < 160 else 10) + extra and 0 < z < T.ESTACAO[1] + 30: return False   # estrada da expedição (larga perto do carretão: a câmera anda ali)
        if math.hypot(x - T.ESTACAO[0], z - T.ESTACAO[1]) < 90: return False
        for (sx_, sz_, r_) in T.LIVRES:
            if math.hypot(x - sx_, z - sz_) < r_ + extra: return False
        return True

    def pontos(nq, x0, x1, z0, z1, extra=0.0):
        P = []
        while len(P) < nq:
            x, z = random.uniform(x0, x1), random.uniform(z0, z1)
            if livre(x, z, extra): P.append((x, T.H(x, z), z))
        return P

    ESC = dict(arb=(1.1, 2.3), arv=(0.9, 1.5), cac=(0.8, 1.3), cap=(0.8, 1.6))
    for tipo, (nq_perto, nq_longe) in dict(arb=(9000, 0), arv=(1200, 0), cac=(800, 1000), cap=(5000, 0)).items():
        ms = MOD[tipo]
        perto = pontos(nq_perto, -260, 260, -260, 260)
        longe = pontos(nq_longe, -1600, 1600, -1400, 2400) if nq_longe else []
        for i, m_ in enumerate(ms):
            espalha('%s_p%d' % (tipo, i), m_, perto[i::len(ms)], cV, ESC[tipo])
            if longe: espalha('%s_l%d' % (tipo, i), m_, longe[i::len(ms)], cV, ESC[tipo])

    # longe: versões leves (moita = 1 bolota achatada; árvore = tronco + 2 bolotas), muitas
    mo = prim('ico_sphere', FOLHA, subdivisions=1, radius=0.8); mo.scale = (1.3, 1.1, 0.75); mo.location = (90000, 0, 0.5); _move(mo, cT)
    bpy.ops.object.transform_apply(location=False, scale=True)
    me_ = prim('ico_sphere', SECO, subdivisions=1, radius=0.7); me_.scale = (1.2, 1.2, 0.8); me_.location = (90000, 0, 0.5); _move(me_, cT)
    a1_ = prim('cylinder', CASCA, vertices=5, radius=0.12, depth=2.6, location=(0, 0, 1.3)); a2_ = prim('ico_sphere', FOLHA, subdivisions=1, radius=1.3, location=(0.3, 0, 2.9)); a2_.scale = (1.3, 1.2, 0.6)
    a3_ = prim('ico_sphere', FOLHA, subdivisions=1, radius=1.0, location=(-0.6, 0.4, 2.7)); a3_.scale = (1.2, 1.2, 0.6)
    av_ = juntar([a1_, a2_, a3_], 'arv_lod', cT); av_.location = (90000, 0, 0)
    for nm_, tm_, nq_, es_ in (('lod_moita', mo, 26000, (0.8, 2.0)), ('lod_seca', me_, 12000, (0.8, 1.8)), ('lod_arv', av_, 5000, (0.8, 1.5))):
        P_ = []
        while len(P_) < nq_:
            x, z = random.uniform(-2600, 2600), random.uniform(-2200, 3200)
            if (abs(x) < 255 and abs(z) < 255) or not livre(x, z): continue
            P_.append((x, T.H(x, z), z))
        espalha(nm_, tm_, P_, cV, es_)

    # ---------- o METEORITO ----------
    cP = colecao('pedra_c')
    pedra = pedra_malha('pedra', PEDRA, cP)
    x0, z0 = T.PEDRA_RIACHO[0], T.meandro(T.PEDRA_RIACHO[0])
    pedra.location = B(x0, T.H(x0, z0) + 0.22, z0); pedra.rotation_euler = (0.08, -0.05, 0.4)

    # ---------- modelos de bois e de gente ----------
    bois_m = [boi('boi%d' % i, BOIS[i], CHIF, cT) for i in range(5)]
    for b_ in bois_m: b_.location = (90000, 0, 0)
    bois_b = [boi('boib%d' % i, BOIS[i], CHIF, cT, cabeca_baixa=True) for i in (0, 2, 3)]
    for b_ in bois_b: b_.location = (90000, 0, 0)
    CAMISAS = [(0.60, 0.58, 0.52), (0.42, 0.36, 0.26), (0.28, 0.20, 0.13), (0.55, 0.52, 0.46), (0.22, 0.24, 0.27)]
    PELES = [(0.62, 0.42, 0.30), (0.40, 0.26, 0.18), (0.78, 0.56, 0.42), (0.28, 0.18, 0.12)]
    homens = [gente('h%d' % i, CAMISAS[i % 5], (0.25, 0.22, 0.20) if i % 2 else (0.45, 0.38, 0.30), PELES[i % 4], COURO, cT, braco_frente=(i % 3 == 0)) for i in range(8)]
    for h_ in homens: h_.location = (90000, 0, 0)

    def poe(o, x, y, z, rz=0.0, col=None, esc=1.0):
        c = o.copy(); c.location = B(x, y, z); c.rotation_euler = (0, 0, rz); c.scale = (esc,) * 3; (col or cT).objects.link(c); return c

    def juntas(par, x, z, ang, npar, col, esp=3.0):
        """npar juntas de bois em fila, puxando na direção ang (rad, no plano x-z, 0 = +x); devolve a ponta de trás"""
        dx, dz = math.cos(ang), math.sin(ang)
        objs = []
        for k in range(npar):
            cxk, czk = x + dx * esp * k, z + dz * esp * k
            for s in (-1, 1):
                bx, bz = cxk - dz * 0.75 * s, czk + dx * 0.75 * s
                objs.append(poe(random.choice(bois_m), bx, 0, bz, rz=ang, col=par))
            cang = caixa('canga_%s_%d' % (par.name, k), cxk + dx * 0.95, 1.55, czk + dz * 0.95, 0.18, 0.16, 2.0, MAD, par, rot=ang)
            objs.append(cang)
        cab = caixa('cab_%s' % par.name, x + dx * esp * (npar - 1) / 2 - dx * 0.5, 0.75, z + dz * esp * (npar - 1) / 2, esp * npar + 1.0, 0.12, 0.12, MAD, par, rot=-ang)
        objs.append(cab)
        return objs

    # ---------- 1784: gado pastando perto da pedra no morro ----------
    cGa = colecao('gado')
    for k in range(9):
        a = random.uniform(0, 6.28); rr = random.uniform(8, 40)
        x, z = T.TOPO[0] + rr * math.cos(a), T.TOPO[1] + rr * math.sin(a)
        poe(random.choice(bois_b + bois_m), x, T.H(x, z), z, rz=random.uniform(0, 6.28), col=cGa)

    # ---------- 1785: o carro de boi (2 rodas maciças) com 12 juntas — grupo móvel 'carro85' (vazio pai) ----------
    c85 = colecao('carro1785')
    pai85 = bpy.data.objects.new('carro85', None); c85.objects.link(pai85)
    partes = []
    partes.append(caixa('mesa85', 0, 1.05, 0, 3.6, 0.18, 1.7, MAD, c85))
    for s in (-1, 1):
        r_ = prim('cylinder', MADV, vertices=24, radius=0.82, depth=0.16, location=B(0, 0.82, s * 0.95)); r_.rotation_euler = (math.radians(90), 0, 0); _move(r_, c85); partes.append(r_)
        partes.append(caixa('fueiro85_%d' % s, 0, 1.4, s * 0.8, 3.4, 0.6, 0.08, MADV, c85))
    partes.append(caixa('eixo85', 0, 0.82, 0, 0.16, 0.16, 2.1, MAD, c85))
    partes.append(caixa('cabecalho85', 4.0, 0.95, 0, 5.0, 0.14, 0.14, MAD, c85))
    for o in partes: o.parent = pai85
    for o in juntas(c85, 7.6, 0, 0.0, 12, c85): o.parent = pai85
    pai85.location = (90000, 0, 0)

    # ---------- 1887: a expedição — carretão de 4 rodas nos trilhos + 10 juntas + trabalhadores ----------
    c87 = colecao('expedicao')
    pai87 = bpy.data.objects.new('carro87', None); c87.objects.link(pai87)
    partes = [caixa('plat87', 0, 1.0, 0, 3.8, 0.28, 2.0, MAD, c87), caixa('long87a', 0, 0.78, 0.7, 4.0, 0.2, 0.25, MAD, c87), caixa('long87b', 0, 0.78, -0.7, 4.0, 0.2, 0.25, MAD, c87)]
    for xr in (-1.3, 1.3):
        for s in (-1, 1):
            r_ = prim('cylinder', MADV, vertices=24, radius=0.55, depth=0.22, location=B(xr, 0.55, s * 0.62)); r_.rotation_euler = (math.radians(90), 0, 0); _move(r_, c87); partes.append(r_)
            ar = prim('torus', FERRO, major_radius=0.55, minor_radius=0.05, location=B(xr, 0.55, s * 0.62)); ar.rotation_euler = (math.radians(90), 0, 0); _move(ar, c87); partes.append(ar)
    partes.append(caixa('cab87', 4.0, 0.9, 0, 4.6, 0.16, 0.16, MAD, c87))
    for o in partes: o.parent = pai87
    for o in juntas(c87, 7.8, 0, 0.0, 10, c87): o.parent = pai87
    for k in range(6):                                                # homens em volta do carretão (alavancas, cordas)
        h_ = poe(random.choice(homens), random.uniform(-3, 4), 0, random.choice((-1, 1)) * random.uniform(1.8, 3.2), rz=random.uniform(0, 6.28), col=c87); h_.parent = pai87
    pai87.location = (90000, 0, 0)
    # trilhos (fixos, ao longo da estrada): 'trilho_ini'..'trilho_fim' em z; trilhos soltos e dormentes empilhados na frente
    dorm_m = caixa('dorm_m', 0, 0, 0, 0.22, 0.12, 2.0, MADV, cT); dorm_m.location = (90000, 0, 0)
    tri0, tri1 = S.get('trilhos', (20.0, 110.0))
    for s in (-1, 1):
        zz = (tri0 + tri1) / 2
        caixa('trilho%d' % s, T.estrada_x(zz) + s * 0.62, 0.30, zz, 0.08, 0.12, tri1 - tri0, FERRO, c87)
    for zq in [tri0 + 0.8 * k for k in range(int((tri1 - tri0) / 0.8))]:
        d_ = dorm_m.copy(); d_.location = B(T.estrada_x(zq), 0.20, zq); d_.rotation_euler[2] = math.radians(90); c87.objects.link(d_)
    for k in range(5):                                                # homens carregando/assentando trilho na frente
        z_ = tri1 + random.uniform(-2, 5); x_ = T.estrada_x(z_) + random.choice((-1, 1)) * random.uniform(1.0, 2.6)
        poe(homens[(k * 3) % 8], x_, 0, z_, rz=random.uniform(0, 6.28), col=c87)
    for k in range(4):                                                # pilha de trilhos e dormentes
        caixa('pilha_t%d' % k, T.estrada_x(tri1) + 4.0, 0.1 + k * 0.13, tri1 - 3, 0.6, 0.12, 6.0, FERRO if k % 2 else MADV, c87)
    # acampamento da expedição (barracas de lona) perto do riacho
    for k, (x, z) in enumerate([(-22, 28), (-30, 34), (-16, 40), (24, 36)]):
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.4, radius2=0.05, depth=2.4, location=B(x, T.H(x, z) + 1.2, z))
        o = bpy.context.object; o.rotation_euler[2] = math.radians(45); o.data.materials.append(LONA); _move(o, c87)

    # ---------- a estrada até a estação de Jacuricy, e o trem ----------
    cE = colecao('estacao')
    TERRA = mat_foto('estrada', 'Ground026', 4, (0.62, 0.44, 0.33), rough=0.95)
    zs = [z for z in range(14, int(T.ESTACAO[1]) - 2, 6)]
    V, F = [], []
    for z in zs:
        x = T.estrada_x(z); V += [B(x - 3.2, T.H(x - 3.2, z) + 0.12, z), B(x + 3.2, T.H(x + 3.2, z) + 0.12, z)]
    for k in range(len(zs) - 1):
        F.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
    me = bpy.data.meshes.new('estrada'); me.from_pydata(V, [], F); me.update(); me.materials.append(TERRA)
    cG.objects.link(bpy.data.objects.new('estrada', me))
    ex, ez = T.ESTACAO
    caixa('est_corpo', ex, 2.4, ez + 10, 16, 4.8, 7, CAL, cE)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=12.5, radius2=0.1, depth=3.0, location=B(ex, 6.3, ez + 10))
    o = bpy.context.object; o.scale = (1.0, 0.62, 1.0); o.rotation_euler[2] = math.radians(45); o.data.materials.append(TELHA); _move(o, cE)
    caixa('est_plataforma', ex, 0.4, ez + 4.5, 30, 0.8, 4, CAL, cE)
    for k in range(5): caixa('est_porta%d' % k, ex - 6 + k * 3, 1.5, ez + 6.48, 1.2, 2.6, 0.06, MADV, cE)
    for s in (-1, 1): caixa('linha%d' % s, ex, 0.12, ez + s * 0.62, 2400, 0.12, 0.08, FERRO, cE)
    for k in range(-300, 300):
        caixa('ld%d' % k, ex + k * 4.0, 0.04, ez, 0.25, 0.1, 2.0, MADV, cE) if abs(k) < 60 else None
    PRETO = mat_cor('loco_preto', (0.05, 0.05, 0.055), rough=0.35, metal=0.6); VERM = mat_cor('loco_verm', (0.45, 0.08, 0.06), rough=0.4)
    lx = ex - 30
    o = prim('cylinder', PRETO, vertices=24, radius=0.85, depth=6.0, location=B(lx, 2.1, ez)); o.rotation_euler = (0, math.radians(90), 0); _move(o, cE)
    o = prim('cone', PRETO, vertices=16, radius1=0.35, radius2=0.6, depth=1.6, location=B(lx + 2.3, 3.6, ez)); _move(o, cE)
    caixa('cabine', lx - 3.6, 2.5, ez, 2.2, 2.8, 2.4, PRETO, cE); caixa('cab_teto', lx - 3.6, 4.0, ez, 2.6, 0.15, 2.8, VERM, cE)
    caixa('tender', lx - 6.6, 1.6, ez, 3.4, 1.8, 2.3, PRETO, cE)
    caixa('prancha', lx - 11.5, 1.1, ez, 6.0, 0.3, 2.4, MADV, cE)
    for xw in (lx + 1.6, lx + 0.2, lx - 1.2):
        for s in (-1, 1):
            r_ = prim('cylinder', VERM, vertices=18, radius=0.62, depth=0.12, location=B(xw, 0.7, ez + s * 0.72)); r_.rotation_euler = (math.radians(90), 0, 0); _move(r_, cE)
    FUMA = mat_cor('fumaca', (0.82, 0.82, 0.84), rough=1.0, alpha=0.55)
    for k in range(7):
        f = prim('ico_sphere', FUMA, subdivisions=4, radius=0.7 + k * 0.45, location=B(lx + 2.3 - k * 1.6, 4.6 + k * 0.9, ez + k * 0.3)); _move(f, cE); bpy.ops.object.shade_smooth()

    # ---------- RIO: o Paço de São Cristóvão (Museu Nacional) e o salão com a pedra ----------
    cR = colecao('rio')
    PX, PZ = T.PACO
    GRAMA = mat_foto('gramado', 'Grass004', 5, (0.55, 0.68, 0.45)); FACH = mat_foto('fachada_paco', 'Concrete034', 7, (1.20, 1.14, 1.0), rough=0.7)
    VID = mat_cor('janela_paco', (0.12, 0.13, 0.15), rough=0.2, metal=0.3); MOLD = mat_foto('molduras', 'Concrete026', 3, (1.25, 1.22, 1.15), rough=0.5)
    caixa('gramado', PX, 0.02, PZ - 60, 400, 0.1, 160, GRAMA, cR)
    caixa('paco', PX, 10, PZ, 110, 20, 20, FACH, cR)
    for s in (-1, 1): caixa('torreao%d' % s, PX + s * 58, 13, PZ, 16, 26, 24, FACH, cR)
    caixa('paco_centro', PX, 12, PZ - 2, 28, 24, 20, FACH, cR)
    caixa('paco_corn', PX, 20.6, PZ, 112, 1.0, 21, MOLD, cR)
    for fl in range(3):
        for k in range(-26, 27):
            x = PX + k * 3.6
            if abs(k) in (14, 15): continue
            caixa('pj%d_%d' % (fl, k), x, 3.2 + fl * 6.0, PZ - 10.06 - (2 if abs(k) < 4 else 0) - (2 if abs(k) > 15 else 0), 1.5, 3.0, 0.12, VID, cR)
    for k in range(-3, 4):
        caixa('pcol%d' % k, PX + k * 3.6, 6, PZ - 13.5, 0.9, 12, 0.9, MOLD, cR)
    for k in range(-10, 11):
        caixa('estatua%d' % k, PX + k * 5.2, 22.2, PZ - 10, 0.6, 2.2, 0.6, MOLD, cR)
    cI = colecao('imperio')                                          # bandeira do Império (só em 1887; hoje o museu não tem)
    caixa('mastro', PX, 30, PZ - 2, 0.25, 12, 0.25, FERRO, cI)
    VERDEI = mat_cor('band_imperio', (0.05, 0.40, 0.18), rough=0.8); AMARI = mat_cor('band_amarelo', (0.95, 0.80, 0.10), rough=0.8)
    caixa('bandeira_imp', PX + 2.4, 34.5, PZ - 2, 4.4, 3.0, 0.06, VERDEI, cI)
    o = caixa('band_losango', PX + 2.4, 34.5, PZ - 2.05, 2.2, 2.2, 0.06, AMARI, cI); o.rotation_euler = (0, math.radians(45), 0)
    TRONCO = mat_cor('tronco_palmeira', (0.58, 0.55, 0.50), rough=0.9, ruido=0.2); FPAL = mat_cor('folha_palmeira', (0.18, 0.34, 0.12), rough=0.7, ruido=0.25)
    tr = prim('cylinder', TRONCO, vertices=8, radius=0.35, depth=18, location=(0, 0, 9)); partes = [tr]
    for k in range(14):
        a = 2 * math.pi * k / 14 + (0.2 if k % 2 else 0)
        for seg, (r0, z0, inc, comp) in enumerate(((1.4, 18.3, -25, 3.0), (3.9, 18.4, 38, 3.2))):
            f = prim('cube', FPAL, size=1, location=(r0 * math.cos(a), r0 * math.sin(a), z0)); f.scale = (comp, 0.55 if seg == 0 else 0.42, 0.05); f.rotation_euler = (0, math.radians(inc), a); partes.append(f)
    palm = juntar(partes, 'palmeira', cT); palm.location = (90000, 0, 0)
    for k in range(-8, 9):
        for s in (-1, 1):
            poe(palm, PX + k * 12, 0, PZ - 40 + s * 14, rz=random.uniform(0, 6.28), col=cR)
    # salão do museu (interior): piso claro, paredes, colunas, a pedra no pedestal e luz quente
    SX, SZ = T.SALAO
    PISO = mat_foto('piso_salao', 'Concrete026', 2, (1.05, 1.0, 0.92), rough=0.3); PAR = mat_cor('parede_salao', (0.72, 0.66, 0.58), rough=0.8, ruido=0.1)
    caixa('s_piso', SX, -0.1, SZ, 34, 0.2, 18, PISO, cR); caixa('s_teto', SX, 9.1, SZ, 34, 0.2, 18, PAR, cR)
    caixa('s_fundo', SX, 4.5, SZ + 9, 34, 9, 0.3, PAR, cR); caixa('s_frente', SX, 4.5, SZ - 9, 34, 9, 0.3, PAR, cR)
    caixa('s_esq', SX - 17, 4.5, SZ, 0.3, 9, 18, PAR, cR); caixa('s_dir', SX + 17, 4.5, SZ, 0.3, 9, 18, PAR, cR)
    for k in range(-3, 4):
        for s in (-1, 1): caixa('s_col%d_%d' % (k, s), SX + k * 4.6, 4.5, SZ + s * 6.5, 0.8, 9, 0.8, MOLD, cR)
    caixa('pedestal', SX, 0.45, SZ, 3.0, 0.9, 2.0, MADV, cR)
    ps = pedra.copy(); ps.name = 'pedra_salao'; ps.location = B(SX, 1.25, SZ); ps.rotation_euler = (0, 0, 0.3); cR.objects.link(ps)
    bpy.ops.object.light_add(type='AREA', location=B(SX, 8.5, SZ)); l = bpy.context.object; l.data.energy = 2500; l.data.size = 6; l.data.color = (1.0, 0.86, 0.68); _move(l, cR)
    bpy.ops.object.light_add(type='SPOT', location=B(SX + 4, 7, SZ - 5)); l = bpy.context.object; l.data.energy = 3000; l.data.spot_size = math.radians(40); l.data.color = (1.0, 0.8, 0.6)
    l.rotation_euler = (Vector(B(SX, 1.2, SZ)) - Vector(B(SX + 4, 7, SZ - 5))).to_track_quat('-Z', 'Y').to_euler(); _move(l, cR)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.visible_shadow = True
    # ---------- posições e animações pedidas pelo plano ----------
    def aplica(o, p, r):
        o.location = B(*p); o.rotation_euler = (math.radians(r[0]), math.radians(-r[2]), math.radians(r[1]))
    for nome, v in S.get('pos', {}).items():
        o = bpy.data.objects.get(nome)
        if o: aplica(o, v[:3], v[3:6] if len(v) >= 6 else (0, 0, 0))
    for nome, ks in S.get('anim', {}).items():
        o = bpy.data.objects.get(nome)
        if not o: continue
        for t, p, r in ks:
            aplica(o, p, r); fr = int(round(t * 24)) + 1
            o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)


_FEITO = [False]
OPCIONAIS = ('carro1785', 'gado', 'expedicao', 'estacao', 'imperio')


def por_quadro(f, c):
    if _FEITO[0]: return
    _FEITO[0] = True
    mostra = set(SHOT.get('mostra', []))
    for nome in OPCIONAIS:
        col = bpy.data.collections.get(nome)
        if col and nome not in mostra: col.hide_render = True
    for nome in SHOT.get('hide', []):
        col = bpy.data.collections.get(nome)
        if col: col.hide_render = True
    if 'modelos' in bpy.data.collections: bpy.data.collections['modelos'].hide_render = True
