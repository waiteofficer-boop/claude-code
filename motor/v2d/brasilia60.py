"""BRASÍLIA, 21 DE ABRIL DE 1960 — cenário realista no Blender (Eevee), texturas de foto CC0 (ambientCG) e céu HDRI (Poly Haven).
Coordenadas do MOTOR (Y pra cima; o Eixo Monumental corre ao longo de Z; o Congresso fica em z ~ -560, a Rodoviária em z ~ +1200).
Peças: cerrado de terra vermelha, Eixo Monumental com o gramado da Esplanada, ministérios em fila (dominós), Congresso (duas torres,
cúpula do Senado, cuia da Câmara), Planalto e STF na Praça dos Três Poderes, superquadras ao longo do Eixo Rodoviário em arco,
Lago Paranoá, árvores tortas do cerrado, canteiro de obras dos candangos (esqueleto de prédio, guindaste, tijolos), poeira no ar."""
import bpy, math, random, os
from mathutils import Vector
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')


def B(x, y, z): return (x, -z, y)                       # motor -> blender


def limpa():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)


def mat_foto(nome, tex_id, tam=4.0, tint=(1, 1, 1), rough=None, metal=0.0, emis=None):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tam, 1 / tam, 1 / tam)
    L.new(geo.outputs['Position'], mp.inputs['Vector'])
    def img(suf, cor=True):
        p = os.path.join(TEX, tex_id, '%s_1K-JPG_%s.jpg' % (tex_id, suf))
        if not os.path.exists(p): return None
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.25
        if not cor: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    c = img('Color')
    if c:
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
        L.new(c.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1)
        L.new(mix.outputs[2], bs.inputs['Base Color'])
    else:
        bs.inputs['Base Color'].default_value = (*tint, 1)
    r = img('Roughness', False)
    if r and rough is None: L.new(r.outputs['Color'], bs.inputs['Roughness'])
    else: bs.inputs['Roughness'].default_value = rough if rough is not None else 0.8
    n = img('NormalGL', False)
    if n:
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6
        L.new(n.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Metallic'].default_value = metal
    if emis:
        bs.inputs['Emission Color'].default_value = (*emis[0], 1); bs.inputs['Emission Strength'].default_value = emis[1]
    return m


def mat_cor(nome, cor, rough=0.5, metal=0.0, transm=0.0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*cor, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    return m


def caixa(nome, cx, cy, cz, sx, sy, sz, mat, col=None):
    """caixa em coordenadas do MOTOR: centro (cx, cy, cz), tamanho (sx, sy, sz)"""
    hx, hy, hz = sx / 2, sz / 2, sy / 2                      # (blender: x, y=-z_motor, z=y_motor)
    V = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new(nome, me); o.location = B(cx, cy, cz)
    (col or bpy.context.scene.collection).objects.link(o)
    return o


def _move(o, col):
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o)


def colecao(nome):
    c = bpy.data.collections.get(nome) or bpy.data.collections.new(nome)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c


def mat_chao():
    m = bpy.data.materials.new('chao_cerrado'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; bs = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry')
    def camada(tid, tam, tint):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tam,) * 3; L.new(geo.outputs['Position'], mp.inputs['Vector'])
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, tid, '%s_1K-JPG_Color.jpg' % tid), check_existing=True); L.new(mp.outputs['Vector'], t.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        L.new(t.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); return mx.outputs[2]
    a = camada('Ground049A', 7, (0.98, 0.50, 0.32)); b = camada('Grass001', 6, (1.05, 0.92, 0.50)); c = camada('Ground107', 5, (1.0, 0.62, 0.48))
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.004; nz.inputs['Detail'].default_value = 6; L.new(geo.outputs['Position'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[1].position = 0.58; L.new(nz.outputs['Fac'], cr.inputs['Fac'])
    m1 = N.new('ShaderNodeMix'); m1.data_type = 'RGBA'; L.new(cr.outputs['Color'], m1.inputs['Factor']); L.new(a, m1.inputs[6]); L.new(b, m1.inputs[7])
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 0.03; L.new(geo.outputs['Position'], nz2.inputs['Vector'])
    m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.inputs['Factor'].default_value = 0.35; L.new(m1.outputs[2], m2.inputs[6]); L.new(c, m2.inputs[7])
    L.new(m2.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.95
    return m


def lago(nome, cx, cz, r, seed, mat, col):
    rnd = random.Random(seed); n = 64
    V = [(0, 0, 0)] + [((r * (1 + 0.35 * math.sin(k * 0.3 + seed) + 0.2 * math.sin(k * 0.71 + 2 * seed)) * math.cos(2 * math.pi * k / n)),
                          (r * 0.7 * (1 + 0.3 * math.cos(k * 0.45 + seed)) * math.sin(2 * math.pi * k / n)), 0) for k in range(n)]
    F = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new(nome, me); o.location = B(cx, -0.2, cz); col.objects.link(o); return o


def construir(S):
    limpa()
    random.seed(1960)
    sc = bpy.context.scene
    # ---------- render: Eevee com sombra macia, AO, reflexo; AgX; névoa de poeira pela passada de mist ----------
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    ee.taa_render_samples = S.get('amostras', 16); ee.use_gtao = True; ee.gtao_distance = 6.0; ee.use_soft_shadows = True
    ee.shadow_cascade_size = '4096'; ee.use_ssr = True; ee.use_bloom = False
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    # céu de verdade (HDRI) + sol de fim de tarde
    w = bpy.data.worlds.new('Ceu'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(TEX, 'ceu_2k.hdr'))
    mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(S.get('ceu_rot', 200)))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value = S.get('ceu_forca', 0.75)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 100))
    sol = bpy.context.object; sol.name = 'Sol'; sol.data.energy = S.get('sol_forca', 6.0); sol.data.angle = math.radians(0.8); sol.data.color = (1.0, 0.84, 0.64)
    sol.rotation_euler = (math.radians(90 - S.get('sol_alt', 24)), 0, math.radians(S.get('sol_az', 55)))
    sol.data.shadow_cascade_max_distance = 1200; sol.data.shadow_cascade_count = 4; sol.data.use_contact_shadow = True
    # névoa de poeira (mist + cor quente no compositor)
    sc.view_layers[0].use_pass_mist = True
    w.mist_settings.start = S.get('mist_ini', 1500); w.mist_settings.depth = S.get('mist_prof', 12000); w.mist_settings.falloff = 'QUADRATIC'
    sc.use_nodes = True; cn = sc.node_tree; cn.nodes.clear()
    rl = cn.nodes.new('CompositorNodeRLayers'); mx = cn.nodes.new('CompositorNodeMixRGB'); mx.blend_type = 'MIX'
    mx.inputs[2].default_value = (0.86, 0.74, 0.62, 1)
    mul = cn.nodes.new('CompositorNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = S.get('poeira', 0.22)
    cn.links.new(rl.outputs['Mist'], mul.inputs[0]); cn.links.new(mul.outputs[0], mx.inputs[0])
    cn.links.new(rl.outputs['Image'], mx.inputs[1])
    out = cn.nodes.new('CompositorNodeComposite'); cn.links.new(mx.outputs[0], out.inputs['Image'])

    # ---------- materiais ----------
    TERRA = mat_foto('terra_vermelha', 'Ground049A', 6, (0.95, 0.52, 0.34))
    TERRA2 = mat_foto('terra_batida', 'Ground107', 5, (1.0, 0.70, 0.55))
    CERR = mat_foto('capim_cerrado', 'Grass001', 5, (1.05, 0.95, 0.55))
    GRAMA = mat_foto('gramado', 'Grass005', 6, (0.85, 0.95, 0.70))
    ASF = mat_foto('asfalto', 'Asphalt026B', 6, (1.25, 1.22, 1.18))
    CONC = mat_foto('concreto', 'Concrete034', 6, (1.0, 0.98, 0.95))
    BRANCO = mat_foto('concreto_branco', 'Concrete034', 8, (1.15, 1.14, 1.12), rough=0.55)
    FACH = mat_foto('fachada_ministerio', 'Facade006', 9, (1.0, 1.0, 1.02))
    FACH2 = mat_foto('fachada_quadra', 'Facade017', 10, (1.05, 1.02, 0.98))
    VIDRO = mat_cor('vidro_verde', (0.18, 0.28, 0.30), rough=0.05, metal=0.6)
    AGUA = mat_cor('lago', (0.06, 0.16, 0.20), rough=0.04, metal=0.2)
    TIJ = mat_foto('tijolo', 'Facade018A', 3, (1.1, 0.8, 0.7))
    MAD = mat_cor('madeira', (0.42, 0.30, 0.18), rough=0.8)
    FERRO = mat_cor('ferro_amarelo', (0.85, 0.62, 0.10), rough=0.5, metal=0.5)
    TRONCO = mat_cor('tronco', (0.20, 0.13, 0.08), rough=0.9)
    FOLHA = mat_foto('copa', 'Grass001', 2, (0.55, 0.75, 0.40))

    cG = colecao('chao'); cE = colecao('esplanada'); cC = colecao('congresso'); cQ = colecao('superquadras'); cA = colecao('arvores'); cO = colecao('obra')
    # ---------- chão: cerrado de terra vermelha + capim, eixos de asfalto, gramado da Esplanada ----------
    caixa('cerrado', 0, -0.6, 0, 30000, 1.0, 30000, mat_chao(), cG)
    caixa('eixo_esq', -135, 0.02, 250, 30, 0.1, 2400, ASF, cG); caixa('eixo_dir', 135, 0.02, 250, 30, 0.1, 2400, ASF, cG)
    caixa('esplanada_gramado', 0, -0.02, -150, 240, 0.1, 900, GRAMA, cG)
    caixa('esplanada_terra', 0, 0.0, 300, 240, 0.1, 1100, TERRA2, cG)
    caixa('praca', 0, 0.03, -660, 600, 0.1, 160, CONC, cG)
    caixa('calcada_esq', -160, 0.05, 0, 18, 0.15, 1400, CONC, cG); caixa('calcada_dir', 160, 0.05, 0, 18, 0.15, 1400, CONC, cG)
    # ---------- Esplanada: ministérios em fila (como dominós), dos dois lados ----------
    for lado in (-1, 1):
        for i in range(10):
            z = -470 + i * 70
            caixa('min_%d_%d' % (lado, i), lado * 225, 21, z, 100, 42, 16, FACH, cE)
            caixa('min_topo_%d_%d' % (lado, i), lado * 225, 42.5, z, 101, 1.2, 17, CONC, cE)
    # ---------- Congresso Nacional ----------
    caixa('congresso_plataforma', 0, 5.5, -560, 240, 11, 90, BRANCO, cC)
    caixa('congresso_rampa', 0, 2.5, -495, 30, 5, 50, BRANCO, cC)
    for dx in (-11, 11):
        caixa('torre_%d' % dx, dx, 50, -612, 16, 100, 38, BRANCO, cC)
        for k in range(26):                                           # faixas de janela das torres
            caixa('torre_jan_%d_%d' % (dx, k), dx, 6 + k * 3.6, -612, 16.3, 1.2, 38.3, VIDRO, cC)
    caixa('torre_ponte', 0, 52, -612, 8, 12, 20, BRANCO, cC)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=20, location=B(-55, 11, -560))   # cúpula do Senado
    o = bpy.context.object; o.scale = (1, 1, 0.55); o.data.materials.append(BRANCO); _move(o, cC); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=31, location=B(55, 26, -560))    # cuia da Câmara
    o = bpy.context.object; o.scale = (1, 1, 0.42); o.data.materials.append(BRANCO); _move(o, cC); bpy.ops.object.shade_smooth()
    for v in o.data.vertices:                                         # corta a metade de cima: fica uma cuia aberta
        if v.co.z > 0: v.co.z = 0
    caixa('espelho_dagua', 0, 0.05, -470, 240, 0.1, 40, AGUA, cC)
    # ---------- Praça dos Três Poderes: Planalto e STF (caixa de vidro sobre colunas brancas) ----------
    for lado, nome in ((1, 'planalto'), (-1, 'stf')):
        cx = lado * 230
        caixa(nome + '_vidro', cx, 9, -680, 120, 10, 40, VIDRO, cC); caixa(nome + '_laje', cx, 14.5, -680, 140, 1.2, 56, BRANCO, cC)
        caixa(nome + '_piso', cx, 3.6, -680, 140, 1.0, 56, BRANCO, cC)
        for k in range(8):
            caixa(nome + '_col%d' % k, cx - 63 + k * 18, 7.5, -680 + 29 * (1 if lado > 0 else -1), 2.2, 15, 1.4, BRANCO, cC)
    # ---------- Eixo Rodoviário em arco com as superquadras (o "avião" visto de cima) ----------
    R = 4200.0; cz = 1200 + R                                          # centro do arco
    for asa in (-1, 1):
        for i in range(16):
            a = math.radians(4 + i * 3.6) * asa
            x, z = R * math.sin(a), cz - R * math.cos(a)
            caixa('eixao_%d_%d' % (asa, i), x, 0.02, z, 40, 0.1, 270, ASF, cQ).rotation_euler[2] = -a
            for lado in (-1, 1):                                       # uma superquadra de cada lado do eixão
                if random.random() < 0.25: continue                    # 1960: muita quadra ainda vazia
                qx, qz = x + lado * 230 * math.cos(a), z + lado * 230 * math.sin(a)
                caixa('qd_%d_%d_%d' % (asa, i, lado), qx, -0.01, qz, 270, 0.1, 270, GRAMA, cQ)
                for k in range(6):
                    bx, bz = qx + (k % 3 - 1) * 85, qz + (k // 3 - 0.5) * 120
                    caixa('bl_%d_%d_%d_%d' % (asa, i, lado, k), bx, 13, bz, 70, 18, 12, FACH2, cQ)
                    caixa('pil_%d_%d_%d_%d' % (asa, i, lado, k), bx, 2, bz, 66, 4, 9, CONC, cQ)
    caixa('rodoviaria', 0, 4, 1200, 300, 8, 60, CONC, cQ)
    # ---------- Lago Paranoá ----------
    lago('lago', 2200, -2600, 2600, 3, AGUA, cG); lago('lago2', -2400, -3300, 1900, 7, AGUA, cG)
    # ---------- árvores tortas do cerrado (cópias leves) ----------
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.25, depth=3, location=(0, 0, 1.5)); tr = bpy.context.object; tr.data.materials.append(TRONCO)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=2.2, location=(0.4, 0, 3.6)); cp = bpy.context.object; cp.scale = (1.3, 1.1, 0.7); cp.data.materials.append(FOLHA)
    bpy.ops.object.select_all(action='DESELECT'); tr.select_set(True); cp.select_set(True); bpy.context.view_layer.objects.active = tr; bpy.ops.object.join()
    arv = bpy.context.object; arv.name = 'arvore'; _move(arv, cA); arv.location = B(-5000, 0, 9000)   # a original fica longe
    for i in range(1800):
        x, z = random.uniform(-3500, 3500), random.uniform(-2000, 6000)
        if abs(x) < 330 and -760 < z < 1300: continue
        o = arv.copy(); o.location = B(x, 0, z); s_ = random.uniform(0.7, 1.6); o.scale = (s_, s_, s_ * random.uniform(0.8, 1.2)); o.rotation_euler[2] = random.uniform(0, 6.28); cA.objects.link(o)
    # ---------- canteiro de obras dos candangos (perto da Esplanada) ----------
    ox, oz = 330, 120
    caixa('obra_chao', ox + 40, 0.03, oz, 160, 0.1, 120, TERRA2, cO)
    for k in range(6):                                                 # esqueleto do prédio: lajes e pilares
        caixa('laje%d' % k, ox, 0.4 + k * 3.4, oz, 60, 0.35, 14, CONC, cO)
        if k < 5:
            for c_ in range(7):
                for d_ in (-1, 1):
                    caixa('pilar%d_%d_%d' % (k, c_, d_), ox - 27 + c_ * 9, 2.1 + k * 3.4, oz + d_ * 6, 0.5, 3.0, 0.5, CONC, cO)
    for k in range(40):                                                # andaime de madeira
        caixa('and%d' % k, ox - 30 + (k % 20) * 3, 9, oz + 7.8 + (k // 20) * 1.2, 0.12, 18, 0.12, MAD, cO)
    for k in range(6):
        caixa('and_h%d' % k, ox, 2 + k * 3.4, oz + 8.4, 62, 0.12, 0.12, MAD, cO)
    caixa('guindaste_torre', ox + 45, 20, oz - 15, 1.6, 40, 1.6, FERRO, cO); caixa('guindaste_lanca', ox + 30, 40.5, oz - 15, 50, 1.2, 1.2, FERRO, cO)
    caixa('guindaste_cabo', ox + 12, 30, oz - 15, 0.08, 20, 0.08, FERRO, cO)
    for k in range(14):
        caixa('tijolos%d' % k, ox + 60 + (k % 4) * 3, 0.6 + (k // 7) * 1.1, oz + 30 + (k % 7) * 2.2, 2.2, 1.0, 1.4, TIJ, cO)
    for k in range(3):                                                 # caminhões de obra
        caixa('cam_carroc%d' % k, ox + 80 + k * 14, 1.6, oz - 30, 7, 2.0, 2.6, mat_cor('cam%d' % k, [(0.6, 0.15, 0.1), (0.15, 0.3, 0.5), (0.5, 0.45, 0.2)][k]), cO)
        caixa('cam_cab%d' % k, ox + 76 + k * 14, 1.9, oz - 30, 2.4, 2.4, 2.4, mat_cor('cab%d' % k, (0.25, 0.3, 0.25)), cO)
    # ---------- o DIA DA INAUGURAÇÃO: multidão, carros da época, postes, bandeiras, árvores nas quadras ----------
    cP = colecao('multidao'); cV = colecao('carros'); cD = colecao('detalhes')
    ROUP = [mat_cor('roupa%d' % i, c_) for i, c_ in enumerate([(0.92, 0.92, 0.88), (0.88, 0.88, 0.84), (0.15, 0.17, 0.22), (0.55, 0.45, 0.35), (0.80, 0.70, 0.20), (0.20, 0.45, 0.25), (0.60, 0.18, 0.15), (0.30, 0.38, 0.60)])]
    PELE = [mat_cor('pele%d' % i, c_, rough=0.6) for i, c_ in enumerate([(0.85, 0.62, 0.48), (0.62, 0.42, 0.30), (0.40, 0.26, 0.18), (0.25, 0.16, 0.11)])]
    gente = []
    for i, r_ in enumerate(ROUP):                                     # modelos de pessoa (corpo + cabeça), uma por cor
        for j, pe in enumerate(PELE):
            me = bpy.data.meshes.new('p%d_%d' % (i, j)); o = bpy.data.objects.new('p%d_%d' % (i, j), me); cP.objects.link(o)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.22, depth=1.35, location=(0, 0, 0.68)); c1 = bpy.context.object; c1.data.materials.append(r_)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.13, location=(0, 0, 1.50)); c2 = bpy.context.object; c2.data.materials.append(pe)
            bpy.ops.object.select_all(action='DESELECT'); c1.select_set(True); c2.select_set(True); bpy.context.view_layer.objects.active = c1; bpy.ops.object.join()
            p_ = bpy.context.object; _move(p_, cP); p_.location = B(-9000, 0, 9000); gente.append(p_)
    def multidao(x0, x1, z0, z1, n):
        for k in range(n):
            g = random.choice(gente).copy(); g.location = B(random.uniform(x0, x1), 0, random.uniform(z0, z1)); g.rotation_euler[2] = random.uniform(0, 6.28)
            s_ = random.uniform(0.92, 1.08); g.scale = (s_, s_, s_); cP.objects.link(g)
    multidao(-110, 110, -650, -470, 2600)                             # a Praça e a frente do Congresso lotadas
    multidao(-118, 118, -460, -200, 1500)                             # gente vindo pela Esplanada
    multidao(-170, -152, -450, 300, 300); multidao(152, 170, -450, 300, 300)
    # carros da época (fuscas, rurais, caminhões) nos eixos
    CORES_C = [(0.70, 0.12, 0.10), (0.15, 0.30, 0.55), (0.85, 0.85, 0.80), (0.20, 0.35, 0.25), (0.75, 0.62, 0.25), (0.10, 0.10, 0.12)]
    for k in range(70):
        lado = random.choice((-1, 1)); x = lado * random.uniform(124, 146); z = random.uniform(-420, 1100)
        m_ = mat_cor('carro%d' % (k % 6), CORES_C[k % 6], rough=0.25, metal=0.6)
        caixa('car%d' % k, x, 0.75, z, 1.7, 0.9, 4.0, m_, cV); caixa('car_t%d' % k, x, 1.35, z + 0.3, 1.5, 0.6, 2.0, m_, cV)
        caixa('car_v%d' % k, x, 1.36, z + 0.3, 1.52, 0.45, 1.6, VIDRO, cV)
    # postes e bandeiras do Brasil ao longo do Eixo
    POSTE = mat_cor('poste', (0.35, 0.36, 0.38), rough=0.4, metal=0.7)
    for lado in (-1, 1):
        for k in range(30):
            z = -450 + k * 50
            caixa('poste%d_%d' % (lado, k), lado * 152, 6, z, 0.25, 12, 0.25, POSTE, cD); caixa('lum%d_%d' % (lado, k), lado * 150.5, 12, z, 3, 0.2, 0.5, POSTE, cD)
            if k % 2 == 0:
                caixa('mastro%d_%d' % (lado, k), lado * 118, 7, z, 0.12, 14, 0.12, POSTE, cD)
                fl = caixa('band%d_%d' % (lado, k), lado * 118 + lado * 1.6, 12.6, z, 3.0, 2.0, 0.05, mat_foto('bandeira', 'X', 1, (0.1, 0.55, 0.25)), cD)
    # árvores dentro das superquadras e ao longo da Esplanada
    for k in range(900):
        if k < 500:
            a = math.radians(random.uniform(4, 61)) * random.choice((-1, 1)); rr = 4200 + random.uniform(-380, 380)
            x, z = rr * math.sin(a), 1200 + 4200 - rr * math.cos(a)
        else:
            x, z = random.choice((-1, 1)) * random.uniform(160, 180), random.uniform(-450, 900)
        o = arv.copy(); o.location = B(x, 0, z); s_ = random.uniform(1.0, 2.0); o.scale = (s_, s_, s_); cA.objects.link(o)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.visible_shadow = True


_FEITO = [False]


def por_quadro(f, c):
    """esconde coleções pedidas no plano (hide); a multidão só aparece se o plano pedir (pesa no render)"""
    if _FEITO[0]: return
    _FEITO[0] = True
    esconder = set(SHOT.get('hide', []))
    if not SHOT.get('multidao'): esconder.add('multidao')
    for nome in esconder:
        col = bpy.data.collections.get(nome)
        if col: col.hide_render = True
