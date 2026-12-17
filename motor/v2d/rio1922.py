"""RIO DE JANEIRO, 7 DE SETEMBRO DE 1922 — Exposição do Centenário. Cenário realista no Blender (Eevee), texturas de foto CC0.
Coordenadas do MOTOR (Y pra cima). O mar fica em z < -400 (baía); a cidade sobe pra +z.
Peças: baía com Pão de Açúcar e Urca (no mar, a sudoeste), Corcovado AINDA SEM O CRISTO (só em 1931) e morros verdes atrás,
Niterói do outro lado; cais de pedra; esplanada da Exposição (aterro do Morro do Castelo) com avenida central e palácios brancos
com colunas, cúpulas e a torre do Palácio dos Estados; o Morro do Castelo meio derrubado (corte de terra, vagonetes, trabalhadores);
o centro antigo (sobrados de 3-5 andares, telhado de barro), Avenida Rio Branco com bonde e palmeiras, Theatro Municipal;
o ALTO-FALANTE de corneta num poste na praça da Exposição; navios a vapor; bandeiras.
S['noite']=True: céu escuro, lua, janelas e lâmpadas acesas (os palácios iluminados), bloom."""
import bpy, math, random, os
from mathutils import Vector
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
NOITE = bool(SHOT.get('noite')) if 'SHOT' in globals() else False


def B(x, y, z): return (x, -z, y)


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


def mat_cor(nome, cor, rough=0.5, metal=0.0, emis=0.0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*cor, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    if emis:
        bs.inputs['Emission Color'].default_value = (*cor, 1); bs.inputs['Emission Strength'].default_value = emis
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


def morro(nome, cx, cz, r, h, mat, col, seed=0, achata=0.0, corte_x=None, n=56):
    """morro de malha (altura suave com ruído). corte_x: tudo a oeste dessa linha foi DERRUBADO (fica baixo, com paredão de terra)."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    V, F = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -r + 2 * r * i / n; z = -r + 2 * r * j / n
            d = math.hypot(x, z) / r
            y = 0.0
            if d < 1:
                y = h * (math.cos(d * math.pi / 2) ** (1.6 + achata))
                y *= 1 + 0.10 * math.sin(x * 0.02 + ph[0]) * math.sin(z * 0.025 + ph[1]) + 0.05 * math.sin(x * 0.07 + ph[2])
            if corte_x is not None and cx + x < corte_x:
                y = min(y, 0.5)
            V.append((x, -z, y - 1.0))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); me.update(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(nome, me); o.location = B(cx, 0, cz); col.objects.link(o); return o


def mat_morro(nome, rocha=False, terra=False):
    """verde de mata atlântica com pedra nas partes íngremes (ou terra vermelha do desmonte)"""
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; bs = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry')
    def tex(tid, tam, tint):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tam,) * 3; L.new(geo.outputs['Position'], mp.inputs['Vector'])
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, tid, '%s_1K-JPG_Color.jpg' % tid), check_existing=True)
        t.projection = 'BOX'; t.projection_blend = 0.3; L.new(mp.outputs['Vector'], t.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        L.new(t.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); return mx.outputs[2]
    mata = tex('Grass004', 14, (0.45, 0.62, 0.38))
    pedra = tex('Rock030', 18, (0.95, 0.92, 0.88)) if not terra else tex('Ground049A', 6, (1.0, 0.55, 0.36))
    # inclinação: normal.z baixo = íngreme -> pedra/terra
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], cr.inputs['Fac'])
    cr.color_ramp.elements[0].position = 0.55 if rocha else 0.80; cr.color_ramp.elements[1].position = 0.75 if rocha else 0.92
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cr.outputs['Color'], mx.inputs['Factor']); L.new(pedra, mx.inputs[6]); L.new(mata, mx.inputs[7])
    L.new(mx.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.92
    return m


def palacio(nome, cx, cz, w, d, h, mat, col, frente=1, cupula=None, torre=0.0, LUZ=None, COL=None, COBRE=None):
    """palácio da Exposição: corpo branco, colunata na frente, cornija, platibanda, janelas (acesas à noite), cúpula e/ou torre."""
    caixa(nome, cx, h / 2, cz, w, h, d, mat, col)
    caixa(nome + '_corn', cx, h + 0.6, cz, w + 1.6, 1.2, d + 1.6, mat, col)
    caixa(nome + '_plat', cx, h + 2.0, cz, w - 2, 1.8, d - 2, mat, col)
    caixa(nome + '_base', cx, 0.8, cz, w + 3, 1.6, d + 3, mat, col)
    fz = cz + frente * (d / 2 + 3.5)
    caixa(nome + '_porch', cx, 0.4, fz, w * 0.5, 0.8, 7, mat, col)
    nc = max(4, int(w * 0.5 / 5))
    for k in range(nc):                                               # colunata do pórtico
        x = cx - w * 0.25 + (k + 0.5) * (w * 0.5 / nc)
        caixa('%s_c%d' % (nome, k), x, h * 0.42, fz + frente * 2.5, 1.1, h * 0.84, 1.1, COL, col)
    caixa(nome + '_front', cx, h * 0.88, fz + frente * 1.0, w * 0.52, h * 0.12, 6.5, mat, col)   # frontão
    for fl in range(max(1, int(h / 6))):                              # janelas (2 faces compridas)
        y = 3.5 + fl * 6
        if y > h - 2: break
        for k in range(int(w / 6)):
            x = cx - w / 2 + 3 + k * 6
            if abs(x - cx) < w * 0.26: continue
            caixa('%s_j%d_%d' % (nome, fl, k), x, y, cz + frente * (d / 2 + 0.06), 1.8, 3.0, 0.12, LUZ, col)
            caixa('%s_jt%d_%d' % (nome, fl, k), x, y, cz - frente * (d / 2 + 0.06), 1.8, 3.0, 0.12, LUZ, col)
    if cupula:
        r = cupula
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r * 0.8, depth=r * 0.7, location=B(cx, h + 3 + r * 0.35, cz))
        o = bpy.context.object; o.data.materials.append(mat); _move(o, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=B(cx, h + 3 + r * 0.7, cz))
        o = bpy.context.object; o.scale = (0.8, 0.8, 0.9); o.data.materials.append(COBRE or mat); _move(o, col); bpy.ops.object.shade_smooth()
        caixa(nome + '_lant', cx, h + 3 + r * 1.55, cz, 1.6, 3.5, 1.6, mat, col)
    if torre:
        caixa(nome + '_torre', cx, h + torre / 2, cz, 9, torre, 9, mat, col)
        caixa(nome + '_torre2', cx, h + torre + 3, cz, 6.5, 6, 6.5, mat, col)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=5, radius2=0.2, depth=9, location=B(cx, h + torre + 10.5, cz))
        o = bpy.context.object; o.rotation_euler[2] = math.radians(45); o.data.materials.append(COBRE or mat); _move(o, col)
        for k in range(4):
            caixa(nome + '_tj%d' % k, cx, h + 6 + k * (torre / 4.5), cz + 4.56, 2.0, 3.2, 0.12, LUZ, col)


def construir(S):
    limpa()
    random.seed(1922)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    ee.taa_render_samples = S.get('amostras', 24); ee.use_gtao = S.get('gtao', True); ee.gtao_distance = 6.0; ee.use_soft_shadows = S.get('soft', True)
    ee.shadow_cascade_size = '4096'; ee.use_ssr = S.get('ssr', True)
    ee.use_bloom = NOITE
    if NOITE:
        ee.bloom_threshold = 0.9; ee.bloom_intensity = 0.06; ee.bloom_radius = 5.0
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.0 if not NOITE else 0.3
    # ---------- céu ----------
    w = bpy.data.worlds.new('Ceu'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bgn = nt.nodes['Background']
    if not NOITE:
        env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(TEX, 'ceu_2k.hdr'))
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(S.get('ceu_rot', 120)))
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
        nt.links.new(env.outputs['Color'], bgn.inputs['Color']); bgn.inputs['Strength'].default_value = S.get('ceu_forca', 0.8)
    else:                                                             # noite: degradê azul-escuro (mais claro no horizonte)
        tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sep.outputs['Z'], cr.inputs['Fac'])
        cr.color_ramp.elements[0].position = 0.48; cr.color_ramp.elements[0].color = (0.045, 0.040, 0.085, 1)
        cr.color_ramp.elements[1].position = 0.70; cr.color_ramp.elements[1].color = (0.002, 0.004, 0.014, 1)
        nt.links.new(cr.outputs['Color'], bgn.inputs['Color']); bgn.inputs['Strength'].default_value = 1.0
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 100))
    sol = bpy.context.object; sol.name = 'Sol'; sol.data.angle = math.radians(0.8)
    if not NOITE:
        sol.data.energy = S.get('sol_forca', 5.5); sol.data.color = (1.0, 0.90, 0.76)
        sol.rotation_euler = (math.radians(90 - S.get('sol_alt', 32)), 0, math.radians(S.get('sol_az', 140)))
    else:
        sol.data.energy = 0.35; sol.data.color = (0.55, 0.65, 1.0)
        sol.rotation_euler = (math.radians(90 - 40), 0, math.radians(200))
    sol.data.shadow_cascade_max_distance = 1500; sol.data.shadow_cascade_count = 4; sol.data.use_contact_shadow = True
    # névoa de maresia (mist + cor no compositor)
    sc.view_layers[0].use_pass_mist = True
    w.mist_settings.start = S.get('mist_ini', 900); w.mist_settings.depth = S.get('mist_prof', 9000); w.mist_settings.falloff = 'QUADRATIC'
    sc.use_nodes = True; cn = sc.node_tree; cn.nodes.clear()
    rl = cn.nodes.new('CompositorNodeRLayers'); mx = cn.nodes.new('CompositorNodeMixRGB'); mx.blend_type = 'MIX'
    mx.inputs[2].default_value = (0.78, 0.84, 0.90, 1) if not NOITE else (0.05, 0.06, 0.12, 1)
    mul = cn.nodes.new('CompositorNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = S.get('maresia', 0.30)
    cn.links.new(rl.outputs['Mist'], mul.inputs[0]); cn.links.new(mul.outputs[0], mx.inputs[0])
    cn.links.new(rl.outputs['Image'], mx.inputs[1])
    out = cn.nodes.new('CompositorNodeComposite'); cn.links.new(mx.outputs[0], out.inputs['Image'])

    # ---------- materiais ----------
    BR = mat_foto('palacio_branco', 'Concrete034', 8, (1.18, 1.15, 1.08), rough=0.6)
    COLU = mat_foto('colunas', 'Concrete026', 4, (1.2, 1.18, 1.12), rough=0.5)
    COBRE = mat_cor('cobre_verde', (0.20, 0.34, 0.27), rough=0.55, metal=0.25)
    OURO = mat_cor('dourado', (0.85, 0.65, 0.25), rough=0.3, metal=0.9)
    LUZ = mat_cor('janela', (1.0, 0.78, 0.45), rough=0.2, emis=(9.0 if NOITE else 0.0)) if NOITE else mat_cor('janela_dia', (0.10, 0.11, 0.13), rough=0.15, metal=0.4)
    BULB = mat_cor('lampada', (1.0, 0.85, 0.55), rough=0.2, emis=(25.0 if NOITE else 0.4))
    PAV = mat_foto('pedra_portuguesa', 'PavingStones070', 5, (1.12, 1.10, 1.04))
    RUA = mat_foto('paralelepipedo', 'PavingStones070', 2.5, (0.72, 0.70, 0.66))
    CAIS = mat_foto('cais_pedra', 'Rock030', 6, (0.9, 0.88, 0.84))
    AGUA = mat_cor('baia', (0.04, 0.13, 0.17) if not NOITE else (0.01, 0.02, 0.04), rough=0.06, metal=0.35)
    TELHA = mat_foto('telha_barro', 'RoofingTiles006', 3, (1.0, 0.82, 0.70))
    GRAMA = mat_foto('jardim', 'Grass005', 5, (0.80, 0.95, 0.65))
    TERRA = mat_foto('terra_desmonte', 'Ground049A', 5, (1.0, 0.58, 0.40))
    MAD = mat_cor('madeira', (0.40, 0.28, 0.17), rough=0.8)
    FERRO = mat_cor('ferro', (0.12, 0.12, 0.13), rough=0.4, metal=0.8)
    TRONCO = mat_cor('tronco_palmeira', (0.55, 0.52, 0.48), rough=0.9)
    FOLHA = mat_cor('folha_palmeira', (0.18, 0.34, 0.12), rough=0.7)
    FACHADAS = [mat_foto('sobrado%d' % i, t, 5, c) for i, (t, c) in enumerate([
        ('Facade001', (1.10, 1.00, 0.85)), ('Facade002', (1.05, 0.95, 0.95)), ('Facade009', (1.0, 1.0, 0.9)), ('Facade011', (1.1, 1.05, 0.95)),
        ('Facade013', (1.0, 0.95, 0.85)), ('Facade020A', (1.05, 1.0, 0.92)), ('Facade005', (1.1, 1.0, 0.9))])]
    PASTEL = [mat_cor('pastel%d' % i, c, rough=0.85) for i, c in enumerate([(0.86, 0.74, 0.52), (0.78, 0.58, 0.50), (0.70, 0.78, 0.74), (0.88, 0.84, 0.74), (0.60, 0.66, 0.78), (0.84, 0.66, 0.60)])]

    cG = colecao('chao'); cX = colecao('exposicao'); cM = colecao('morros'); cC = colecao('cidade'); cA = colecao('palmeiras'); cD = colecao('detalhes')
    # ---------- chão, mar, cais ----------
    caixa('mar', 0, -2.0, -40400, 90000, 1.0, 80000, AGUA, cG)
    caixa('terra', 0, -0.6, 20000, 90000, 1.0, 40800, mat_foto('chao_cidade', 'PavingStones070', 3, (0.62, 0.60, 0.56)), cG)
    caixa('cais', 0, -0.3, -405, 7000, 3.0, 12, CAIS, cG)
    caixa('esplanada', 0, -0.05, -200, 1500, 0.2, 400, PAV, cG)
    caixa('avenida_expo', 0, 0.02, -200, 1500, 0.1, 40, RUA, cG)
    for k in range(-6, 7):                                            # canteiros de jardim entre os palácios
        if k == 0: continue
        caixa('jard%d' % k, k * 100, 0.06, -200, 30, 0.1, 18, GRAMA, cG)
    caixa('praca_altofalante', 0, 0.04, -150, 70, 0.1, 50, PAV, cG)
    # ---------- Exposição: palácios dos dois lados da avenida (o do meio, com torre, é o Palácio dos Estados) ----------
    PAL = [(-560, 110, 34, 26, 'festas', 16, 0), (-400, 100, 32, 24, None, 0, 0), (-240, 110, 38, 28, 'industrias', 17, 0), (-80, 90, 34, 30, None, 0, 0),
           (80, 90, 34, 30, None, 0, 0), (240, 120, 38, 32, 'estados', 0, 70), (420, 100, 34, 26, None, 15, 0), (580, 110, 34, 24, None, 0, 0)]
    for lado in (-1, 1):
        for i, (x, w_, d_, h_, nm, cup, tor) in enumerate(PAL):
            if lado == 1 and nm != 'estados' and i % 2 == 1: cup = 13
            if lado == -1 and nm == 'estados': tor = 0; cup = 14
            palacio('pal_%d_%d' % (lado, i), x, -200 + lado * (24 + d_ / 2 + 8), w_, d_, h_, BR, cX, frente=-lado, cupula=cup or None, torre=tor, LUZ=LUZ, COL=COLU, COBRE=COBRE)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.45, location=(0, 0, -50)); GLOBO = bpy.context.object; GLOBO.data.materials.append(BULB); _move(GLOBO, cD)
    # postes de luz ao longo da avenida (globos acesos à noite) e cordões de lâmpadas
    for k in range(-14, 15):
        for lado in (-1, 1):
            x = k * 50; z = -200 + lado * 24
            caixa('poste%d_%d' % (k, lado), x, 3.5, z, 0.25, 7, 0.25, FERRO, cD)
            o = GLOBO.copy(); o.location = B(x, 7.3, z); cD.objects.link(o)
    if NOITE:                                                         # luz de verdade em alguns postes (Eevee aguenta ~100 luzes)
        for k in range(-12, 13, 2):
            for lado in (-1, 1):
                bpy.ops.object.light_add(type='POINT', location=B(k * 50, 7.0, -200 + lado * 24))
                l = bpy.context.object; l.data.energy = 9000; l.data.color = (1.0, 0.78, 0.5); l.data.shadow_soft_size = 0.5; l.data.use_shadow = False
        for i, (x, w_, d_, h_, nm, cup, tor) in enumerate(PAL):        # fachadas iluminadas (holofotes)
            for lado in (-1, 1):
                bpy.ops.object.light_add(type='AREA', location=B(x, 2.0, -200 + lado * 60))
                l = bpy.context.object; l.data.energy = 30000; l.data.size = w_ * 0.8; l.data.color = (1.0, 0.86, 0.66)
                l.rotation_euler = (math.radians(-60) if lado < 0 else math.radians(60), 0, 0); l.data.use_shadow = False
    # bandeiras do Brasil em mastros
    VERDEB = mat_cor('band_verde', (0.05, 0.45, 0.20), rough=0.7); AMAR = mat_cor('band_amar', (0.95, 0.80, 0.10), rough=0.7)
    for k in range(-13, 14, 2):
        for lado in (-1, 1):
            x, z = k * 50 + 25, -200 + lado * 18
            caixa('mastro%d_%d' % (k, lado), x, 6, z, 0.15, 12, 0.15, FERRO, cD)
            caixa('bv%d_%d' % (k, lado), x + 1.6, 10.8, z, 3.0, 2.0, 0.06, VERDEB, cD)
            caixa('ba%d_%d' % (k, lado), x + 1.6, 10.8, z, 1.6, 1.1, 0.08, AMAR, cD)
    # ---------- o ALTO-FALANTE (corneta num poste) na praça da Exposição ----------
    AFX, AFZ = 0.0, -150.0
    caixa('af_poste', AFX, 4.5, AFZ, 0.4, 9, 0.4, FERRO, cD)
    caixa('af_caixa', AFX, 9.2, AFZ, 1.1, 0.9, 1.1, MAD, cD)
    for k, ang in enumerate((0, 90, 180, 270)):                       # 4 cornetas, uma pra cada lado
        a = math.radians(ang)
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.12, radius2=0.95, depth=2.4, end_fill_type='NOTHING',
                                        location=B(AFX + 1.6 * math.sin(a), 9.6, AFZ + 1.6 * math.cos(a)))
        o = bpy.context.object; o.rotation_euler = (math.radians(90), 0, -a + math.pi); o.rotation_mode = 'XYZ'
        o.data.materials.append(OURO); _move(o, cD); bpy.ops.object.shade_smooth()
        o.modifiers.new('esp', 'SOLIDIFY').thickness = 0.04
    # ---------- Morro do Castelo, meio derrubado (a leste da Exposição) ----------
    MX, MZ = 1050.0, 150.0
    morro('castelo', MX, MZ, 330, 62, mat_morro('morro_castelo', terra=True), cM, seed=5, corte_x=MX - 60)
    caixa('igreja_castelo', MX + 60, 52, MZ + 20, 26, 14, 14, BR, cM); caixa('igreja_torre', MX + 74, 62, MZ + 20, 6, 16, 6, BR, cM)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=4.5, location=(0, 0, 3)); copa = bpy.context.object; copa.scale = (1.2, 1.2, 0.8)
    copa.data.materials.append(mat_foto('copa_mata', 'Grass004', 3, (0.42, 0.60, 0.34))); _move(copa, cM); copa.location = B(-9000, 0, 9000)
    for k in range(260):
        a = random.uniform(0, 6.28); rr = 300 * math.sqrt(random.random())
        x, z = MX + rr * math.cos(a), MZ + rr * math.sin(a)
        if x < MX - 50: continue
        d = rr / 330; y = 62 * (math.cos(d * math.pi / 2) ** 1.6) - 2
        o = copa.copy(); o.location = B(x, y, z); s_ = random.uniform(0.8, 1.6); o.scale = (s_ * 1.2, s_ * 1.2, s_ * 0.8); cM.objects.link(o)
    caixa('desmonte_chao', MX - 230, 0.03, MZ, 340, 0.1, 520, TERRA, cG)
    for k in range(10):                                               # montes de terra
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=random.uniform(5, 11), location=B(MX - 120 - k * 22, 0, MZ - 150 + (k % 3) * 120))
        o = bpy.context.object; o.scale = (1.4, 1.0, 0.45); o.data.materials.append(TERRA); _move(o, cM)
    for k in range(2):                                                # trilhos e vagonetes do desmonte
        z = MZ - 40 + k * 70
        caixa('trilho%d' % k, MX - 220, 0.15, z, 300, 0.2, 1.4, FERRO, cM)
        for v in range(7):
            x = MX - 330 + v * 30 + k * 10
            caixa('vag%d_%d' % (k, v), x, 1.3, z, 3.2, 1.6, 1.8, MAD, cM); caixa('vagt%d_%d' % (k, v), x, 2.3, z, 3.0, 0.7, 1.6, TERRA, cM)
    # ---------- morros do Rio: Pão de Açúcar e Urca no mar, Corcovado (SEM Cristo), Niterói ----------
    ROCHA = mat_morro('rocha', rocha=True); MATA = mat_morro('mata')
    morro('pao_acucar', -2600, -3400, 260, 395, ROCHA, cM, seed=1, achata=-0.9, n=64)
    morro('urca', -2150, -3150, 300, 220, ROCHA, cM, seed=2, achata=-0.6)
    morro('corcovado', -3200, 3600, 900, 710, ROCHA, cM, seed=3, achata=-0.4, n=72)
    morro('tijuca', -5200, 5200, 1800, 900, MATA, cM, seed=4)
    morro('santa_teresa', -1200, 2400, 700, 220, MATA, cM, seed=6)
    for k in range(9):
        morro('niteroi%d' % k, -4000 + k * 1300, -7600 - (k % 3) * 600, 1100, random.uniform(180, 420), MATA, cM, seed=10 + k)
    for k in range(6):
        morro('fundo%d' % k, 3000 + k * 1400, 5600 + (k % 2) * 900, 1300, random.uniform(250, 520), MATA, cM, seed=30 + k)
    # ---------- centro antigo: quadras de sobrados (telhado de barro), Av. Rio Branco, Theatro Municipal ----------
    AVX = 200.0
    for qz in range(100, 2600, 90):
        for qx in range(-1500, 900, 90):
            if abs(qx + 45 - AVX) < 40: continue                      # a avenida
            if (qx - MX) ** 2 + (qz - MZ) ** 2 < 420 ** 2: continue  # o morro e o desmonte
            if abs(qx + 45 - 260) < 60 and abs(qz + 45 - 640) < 70: continue  # Theatro Municipal
            for k in range(4):
                bx = qx + 10 + (k % 2) * 36; bz = qz + 10 + (k // 2) * 36
                hh = random.choice((9, 12, 12, 15, 18, 21)) if qz < 1500 else random.choice((7, 9, 12))
                fm = random.choice(FACHADAS) if random.random() < 0.7 else random.choice(PASTEL)
                caixa('sob_%d_%d_%d' % (qx, qz, k), bx + 16, hh / 2, bz + 16, 32, hh, 32, fm, cC)
                caixa('tel_%d_%d_%d' % (qx, qz, k), bx + 16, hh + 1.2, bz + 16, 33, 2.4, 33, TELHA, cC)
    caixa('rio_branco', AVX, 0.03, 1300, 34, 0.1, 2600, RUA, cG)
    for z in range(200, 2500, 30):                                    # palmeiras imperiais
        for lado in (-1, 1):
            pass
    caixa('trilho_bonde', AVX - 4, 0.12, 1300, 0.3, 0.1, 2600, FERRO, cD); caixa('trilho_bonde2', AVX - 2.6, 0.12, 1300, 0.3, 0.1, 2600, FERRO, cD)
    # Theatro Municipal (fachada com colunas, cúpula de cobre verde, águias douradas)
    TX, TZ = 262.0, 640.0
    caixa('theatro', TX + 30, 13, TZ, 60, 26, 46, BR, cC)
    caixa('theatro_base', TX + 30, 1.2, TZ, 64, 2.4, 50, COLU, cC)
    for k in range(8):
        caixa('th_col%d' % k, TX - 1.5, 9, TZ - 17.5 + k * 5, 1.3, 14, 1.3, COLU, cC)
    caixa('th_front', TX - 1, 18.5, TZ, 3, 3, 40, BR, cC)
    for k in range(5):
        caixa('th_jan%d' % k, TX + 0.1, 9, TZ - 14 + k * 7, 0.12, 6, 2.4, LUZ, cC)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=11, location=B(TX + 28, 30, TZ))
    o = bpy.context.object; o.scale = (1, 1, 1.15); o.data.materials.append(COBRE); _move(o, cC); bpy.ops.object.shade_smooth()
    caixa('th_lanterna', TX + 28, 43, TZ, 2.4, 4, 2.4, OURO, cC)
    for dz in (-19, 19):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=4.5, location=B(TX + 3, 28.5, TZ + dz))
        o = bpy.context.object; o.scale = (1, 1, 1.2); o.data.materials.append(COBRE); _move(o, cC); bpy.ops.object.shade_smooth()
        caixa('aguia%d' % dz, TX + 3, 34.5, TZ + dz, 1.5, 2.5, 3.2, OURO, cC)
    if NOITE:
        bpy.ops.object.light_add(type='AREA', location=B(TX - 30, 3, TZ)); l = bpy.context.object
        l.data.energy = 120000; l.data.size = 50; l.data.color = (1.0, 0.82, 0.6); l.rotation_euler = (0, math.radians(-70), 0); l.data.use_shadow = False
        for k in range(10):
            z = TZ - 300 + k * 60
            bpy.ops.object.light_add(type='POINT', location=B(AVX + 20, 7, z)); l = bpy.context.object; l.data.energy = 8000; l.data.color = (1.0, 0.78, 0.5); l.data.use_shadow = False
    # postes da Rio Branco
    for z in range(150, 2500, 40):
        for lado in (-1, 1):
            x = AVX + lado * 19
            caixa('pr%d_%d' % (z, lado), x, 3.5, z, 0.25, 7, 0.25, FERRO, cD)
            o = GLOBO.copy(); o.location = B(x, 7.3, z); cD.objects.link(o)
    # bonde (verde e amarelo, aberto)
    BV = mat_cor('bonde_verde', (0.12, 0.35, 0.18), rough=0.5); BA = mat_cor('bonde_amarelo', (0.90, 0.75, 0.30), rough=0.5)
    for k, z in enumerate((520, 980)):
        caixa('bonde%d' % k, AVX - 3.3, 1.6, z, 2.6, 1.6, 11, BV, cD); caixa('bonde_t%d' % k, AVX - 3.3, 3.7, z, 2.8, 0.3, 11.4, BA, cD)
        for c_ in range(6):
            for s_ in (-1, 1):
                caixa('bp%d_%d_%d' % (k, c_, s_), AVX - 3.3 + s_ * 1.25, 3.0, z - 5 + c_ * 2, 0.1, 1.4, 0.1, BA, cD)
    # palmeiras imperiais (Exposição + Rio Branco)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.35, depth=18, location=(0, 0, 9)); tr = bpy.context.object; tr.data.materials.append(TRONCO)
    partes = [tr]
    for k in range(14):
        a = 2 * math.pi * k / 14 + (0.2 if k % 2 else 0)
        for seg, (r0, z0, inc, comp) in enumerate(((1.4, 18.3, -25, 3.0), (3.9, 18.4, 38, 3.2))):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(r0 * math.cos(a), r0 * math.sin(a), z0))
            f = bpy.context.object; f.scale = (comp, 0.55 if seg == 0 else 0.42, 0.05); f.rotation_euler = (0, math.radians(inc), a); f.data.materials.append(FOLHA); partes.append(f)
    bpy.ops.object.select_all(action='DESELECT')
    for p in partes: p.select_set(True)
    bpy.context.view_layer.objects.active = tr; bpy.ops.object.join(); palm = bpy.context.object; palm.name = 'palmeira'; _move(palm, cA); palm.location = B(-9000, 0, 9000)
    for k in range(-14, 15):
        for lado in (-1, 1):
            o = palm.copy(); o.location = B(k * 50 + 12, 0, -200 + lado * 30); s_ = random.uniform(0.9, 1.1); o.scale = (s_, s_, s_); o.rotation_euler[2] = random.uniform(0, 6.28); cA.objects.link(o)
    for z in range(160, 2500, 45):
        for lado in (-1, 1):
            o = palm.copy(); o.location = B(AVX + lado * 13, 0, z); o.rotation_euler[2] = random.uniform(0, 6.28); cA.objects.link(o)
    for k in range(60):                                               # palmeiras no Morro e na beira-mar
        o = palm.copy(); o.location = B(random.uniform(-1400, 1400), 0, random.uniform(-395, -385)); cA.objects.link(o)
    # ---------- navios a vapor na baía ----------
    CASCO = mat_cor('casco', (0.08, 0.08, 0.09), rough=0.5); CHAM = mat_cor('chamine', (0.70, 0.20, 0.12), rough=0.5); BRN = mat_cor('conves', (0.85, 0.84, 0.80), rough=0.6)
    for k, (x, z, r) in enumerate([(-500, -900, 0.3), (300, -1300, -0.2), (900, -800, 0.1), (-1300, -1700, 0.5), (1600, -2100, -0.4)]):
        caixa('navio%d' % k, x, 2.5, z, 80, 7, 12, CASCO, cD, rot=r); caixa('nav_c%d' % k, x, 7.5, z, 40, 4, 9, BRN, cD, rot=r)
        caixa('nav_ch%d' % k, x, 13, z, 3.5, 8, 3.5, CHAM, cD)
    # ---------- MULTIDÃO de 1922 (terno, chapéu de palha, vestido) — escondida se o plano não pedir ----------
    cP = colecao('multidao')
    ROUP = [mat_cor('roupa%d' % i, c_) for i, c_ in enumerate([(0.92, 0.90, 0.84), (0.15, 0.15, 0.18), (0.30, 0.28, 0.26), (0.55, 0.48, 0.38), (0.86, 0.86, 0.82), (0.40, 0.45, 0.55), (0.65, 0.30, 0.30), (0.80, 0.72, 0.55)])]
    PELE = [mat_cor('pele%d' % i, c_, rough=0.6) for i, c_ in enumerate([(0.85, 0.62, 0.48), (0.62, 0.42, 0.30), (0.40, 0.26, 0.18), (0.25, 0.16, 0.11)])]
    PALHA = mat_cor('chapeu_palha', (0.86, 0.74, 0.46), rough=0.8)
    gente = []
    for i, r_ in enumerate(ROUP):
        for j, pe in enumerate(PELE):
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.22, depth=1.35, location=(0, 0, 0.68)); c1 = bpy.context.object; c1.data.materials.append(r_)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.13, location=(0, 0, 1.50)); c2 = bpy.context.object; c2.data.materials.append(pe)
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.19, depth=0.03, location=(0, 0, 1.61)); c3 = bpy.context.object; c3.data.materials.append(PALHA)
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.11, depth=0.08, location=(0, 0, 1.66)); c4 = bpy.context.object; c4.data.materials.append(PALHA)
            bpy.ops.object.select_all(action='DESELECT')
            for c_ in (c1, c2, c3, c4): c_.select_set(True)
            bpy.context.view_layer.objects.active = c1; bpy.ops.object.join()
            p_ = bpy.context.object; p_.name = 'p%d_%d' % (i, j); _move(p_, cP); p_.location = B(-9000, 0, 9000); gente.append(p_)
    def multidao(x0, x1, z0, z1, n, evita=None):
        for k in range(n):
            x, z = random.uniform(x0, x1), random.uniform(z0, z1)
            if evita and math.hypot(x - evita[0], z - evita[1]) < evita[2]: continue
            g = random.choice(gente).copy(); g.location = B(x, 0, z); g.rotation_euler[2] = random.uniform(0, 6.28)
            s_ = random.uniform(0.92, 1.08); g.scale = (s_, s_, s_); cP.objects.link(g)
    # em volta do alto-falante (olhando pra ele) + gente na avenida
    for k in range(700):
        a = random.uniform(0, 6.28); rr = random.uniform(5, 32)
        x, z = AFX + rr * math.cos(a), AFZ + rr * math.sin(a)
        if abs(x - AFX) < 6 and z > AFZ + 3 and z < AFZ + 16: continue   # corredor livre (onde o Elad fica)
        g = random.choice(gente).copy(); g.location = B(x, 0, z); g.rotation_euler[2] = math.atan2(AFX - x, -(AFZ - z)) + math.pi; cP.objects.link(g)
    multidao(-700, 700, -214, -186, 1400, evita=(AFX, AFZ, 40))
    multidao(-700, 700, -390, -330, 500)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.visible_shadow = True


_FEITO = [False]


def por_quadro(f, c):
    if _FEITO[0]: return
    _FEITO[0] = True
    esconder = set(SHOT.get('hide', []))
    if not SHOT.get('multidao'): esconder.add('multidao')
    for nome in esconder:
        col = bpy.data.collections.get(nome)
        if col: col.hide_render = True
