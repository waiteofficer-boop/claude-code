"""CORPO v3 (pedido do Waite: "os personagens não têm nem bunda"). Importar DEPOIS de elad_style.

Construção clássica (Preston Blair, "Cartoon Animation"; Richard Williams, "The Animator's Survival Kit"; Andrew Loomis,
"Figure Drawing for All It's Worth"):
  - pélvis como massa própria (feijão/caixa) com GLÚTEO: de perfil sai para trás, de costas são duas formas com a dobra;
  - perna com volume: coxa grossa que afina no joelho, panturrilha que estufa atrás, tornozelo fino;
  - tronco = caixa torácica + cintura (aperta) + barriga/peito conforme o tipo;
  - calça com dobra na virilha e no joelho; costas com omoplatas, vinco do colete, cós e bolso de trás;
  - linha de espessura variável: mais grossa embaixo e no lado da sombra (luz vem da esquerda-alto).
"""
import math
import elad_style as ES2
import personagem as PG
import estilos as E
import sif

S = PG.S
CC, CURP = ES2.CC, ES2.CURP
_reg0, _out0 = ES2._reg0, ES2._out0
_outline_prev, _region_prev = PG.outline, PG.region
_saia_prev = E.saia_layers
BOD = {}                 # por personagem: glute, thigh, calf, waist, chest, lumbar, belly_low


def tipo(**k):
    return k


# tipo de corpo de cada um (fatores em torno de 1.0)
TIPO = {
    'elad':    tipo(glute=1.00, thigh=1.00, calf=1.00, waist=0.07, chest=0.03, lumbar=0.15, sag=0.0),
    'cutlar':  tipo(glute=0.80, thigh=0.85, calf=0.90, waist=0.10, chest=0.00, lumbar=0.10, sag=0.0, hipw=1.12),
    'griffin': tipo(glute=1.45, thigh=1.25, calf=1.15, waist=0.00, chest=0.00, lumbar=0.05, sag=0.10),
    'pickett': tipo(glute=1.05, thigh=0.95, calf=1.00, waist=0.12, chest=0.10, lumbar=0.45, sag=0.0),
    'hornby':  tipo(glute=1.15, thigh=1.20, calf=1.10, waist=0.02, chest=0.04, lumbar=0.10, sag=0.0),
    'kaiser':  tipo(glute=0.55, thigh=0.95, calf=0.85, waist=0.00, chest=0.00, lumbar=0.00, sag=0.35, flat=True),
}
for k_ in ('marinheiro', 'pastor'):
    TIPO[k_] = dict(TIPO['elad'])


def T(k, d=0.0):
    return TIPO.get(CURP.get('style', 'elad'), TIPO['elad']).get(k, d)


def view():
    th = math.radians(CURP.get('th', 0.0))
    return math.sin(th), math.cos(th)


def face_sx():
    st, _ = view()
    return 1 if st >= 0 else -1


def interp(prof, s):
    for (a, va), (b, vb) in zip(prof, prof[1:]):
        if a <= s <= b:
            t = (s - a) / (b - a)
            t = t * t * (3 - 2 * t)
            return va + (vb - va) * t
    return prof[-1][1]


def wline(pts, base, loop=True, shade=0.45):
    """Espessura variável: mais grossa embaixo e no lado da sombra (direita da tela)."""
    ys = [p[1] for p in pts]; xs = [p[0] for p in pts]
    y0, y1 = min(ys), max(ys); x0, x1 = min(xs), max(xs)
    w = []
    for x, y in pts:
        v = (y - y0) / max(1e-6, y1 - y0)
        u = (x - x0) / max(1e-6, x1 - x0)
        w.append(0.72 + 0.55 * v + shade * max(0.0, u - 0.55))
    return _out0(pts, ES2.LINE, base, loop=loop, widths=w)


def arclen(pts):
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return d


def taper(pts, half, back_bump=None, front_bump=None):
    """Polígono de um membro com largura que varia ao longo do caminho. back/front_bump: [(s, extra)] do lado de trás/da frente."""
    d = arclen(pts); L = d[-1] or 1.0
    st, _ = view()
    bdir = -face_sx() * abs(st)            # x da tela que aponta para as COSTAS (só conta de perfil/3-4)
    left, right = [], []
    n_ = len(pts)
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(n_ - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; tl = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tl, tx / tl
        s = d[i] / L
        w = half(s)
        wl = wr = w
        is_back_l = nx * bdir > 0
        if back_bump:
            e = interp(back_bump, s) * abs(bdir) ** 3      # em 3/4 quase nada (senão vira calombo do lado)
            if is_back_l: wl += e
            else: wr += e
        if front_bump:
            e = interp(front_bump, s) * abs(bdir) ** 3
            if is_back_l: wr += e
            else: wl += e
        left.append((p[0] + nx * wl, p[1] + ny * wl))
        right.append((p[0] - nx * wr, p[1] - ny * wr))
    return left + right[::-1]


def smooth(pts, n=2, loop=True):
    for _ in range(n):
        m = len(pts)
        if loop:
            pts = [((pts[i - 1][0] + 2 * pts[i][0] + pts[(i + 1) % m][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[(i + 1) % m][1]) / 4) for i in range(m)]
        else:
            pts = [pts[0]] + [((pts[i - 1][0] + 2 * pts[i][0] + pts[i + 1][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[i + 1][1]) / 4) for i in range(1, m - 1)] + [pts[-1]]
    return pts


LEGSTATE = {}


def leg_shape(pts, color, pants):
    W = PG.LEG_W / 2.0 * T('legw', 1.22)
    th_k, ca_k = T('thigh', 1.0), T('calf', 1.0)
    if pants:      # calça: tecido cai reto, marca de leve o joelho, boca da calça um pouco mais larga
        half = lambda s: W * 1.55 * interp([(0, 1.30 * th_k), (0.25, 1.18 * th_k), (0.48, 0.98), (0.55, 0.95), (0.75, 0.96 * ca_k), (1.0, 1.02)], s)
        gk = T('glute', 1.0)
        bb = [(0, 1.35 * W * gk), (0.16, 0.85 * W * gk), (0.36, 0.20 * W), (0.48, 0), (0.62, 0), (0.72, 0.06 * W * ca_k), (0.85, 0.02 * W), (1, 0)]   # topo da coxa largo atrás (posterior)
        fb = [(0, -0.30 * W * th_k), (0.22, -0.22 * W * th_k), (0.45, -0.04 * W), (0.6, 0), (1, 0)]   # de perfil a frente da coxa é RETA (a massa vai para trás)
    else:          # perna de pele: coxa -> joelho -> panturrilha -> tornozelo
        half = lambda s: W * interp([(0, 1.55 * th_k), (0.22, 1.40 * th_k), (0.44, 1.02), (0.52, 0.92), (0.60, 1.00 * ca_k), (0.72, 1.08 * ca_k), (0.86, 0.86), (1.0, 0.74)], s)
        bb = [(0, 0.9 * W * T('glute', 1.0)), (0.18, 0.45 * W), (0.40, 0.0), (0.56, 0.0), (0.68, 0.30 * W * ca_k), (0.80, 0.16 * W * ca_k), (0.92, 0.0), (1, 0)]
        fb = [(0, 0.10 * W * th_k), (0.22, 0.20 * W * th_k), (0.44, 0.0), (0.52, 0.05 * W), (1, 0)]
    poly = smooth(taper(pts, half, bb, fb), 2)
    return poly


def leg_layers(pts, color, desc):
    k = desc[-1]
    pants = not CC.get('shorts', True)
    poly = leg_shape(pts, color, pants)
    lw = 0.0115 * S
    sh = [(x - 0.014 * S, y - 0.004 * S) for x, y in poly]      # sombra própria do lado da sombra (luz da esquerda)
    o = wline(poly, lw * 2.0) + sif.group([_reg0(poly, color, desc='perna_v3_' + k), _reg0(sh, (0, 0, 0, 0.18), blend=13, invert=True)], desc='perna_grupo')
    if pants:      # dobras da calça no joelho (lado da frente) e na boca
        d = arclen(pts); L = d[-1]
        i = min(range(len(pts)), key=lambda j: abs(d[j] / L - 0.50))
        p = pts[i]; a = pts[max(0, i - 2)]; b = pts[min(len(pts) - 1, i + 2)]
        tx, ty = b[0] - a[0], b[1] - a[1]; tl = math.hypot(tx, ty) or 1
        nx, ny = -ty / tl, tx / tl
        W = PG.LEG_W * 0.75
        for j, off in enumerate((-0.25, 0.30)):
            c = (p[0] + tx / tl * off * W * 2, p[1] + ty / tl * off * W * 2)
            arc = [(c[0] - nx * W * 0.9, c[1] - ny * W * 0.9), (c[0] + tx / tl * W * 0.25, c[1] + ty / tl * W * 0.25), (c[0] + nx * W * 0.3, c[1] + ny * W * 0.3)]
            o += _out0(arc, ES2.LINE, 0.0045 * S)
    LEGSTATE[k] = dict(pts=pts, poly=poly)
    return o


def shorts_layers(pts, color):
    sp = ES2._cut(pts, 0.60)
    W = PG.LEG_W / 2.0
    th_k = T('thigh', 1.0)
    half = lambda s: W * interp([(0, 2.05 * th_k), (0.5, 1.95 * th_k), (1.0, 2.15)], s)
    poly = smooth(taper(sp, half, [(0, 1.2 * W * T('glute', 1.0)), (0.45, 0.45 * W), (1, 0.1 * W)], [(0, 0.05 * W), (1, 0.12 * W)]), 2)
    o = wline(poly, 0.0115 * S * 2.0) + _reg0(poly, color)
    hem = sp[-1]; a = sp[-3]
    tx, ty = hem[0] - a[0], hem[1] - a[1]; tl = math.hypot(tx, ty) or 1
    nx, ny = -ty / tl, tx / tl
    w = W * 2.0
    c = (hem[0] - tx / tl * 0.022 * S, hem[1] - ty / tl * 0.022 * S)
    o += _out0([(c[0] - nx * w, c[1] - ny * w), (c[0] + nx * w, c[1] + ny * w)], '#6b7a38', 0.010 * S)        # barra dobrada
    o += _out0([(c[0] - nx * w * 0.2, c[1] - ny * w * 0.2 - 0.03 * S), (c[0] + nx * w * 0.1, c[1] + ny * w * 0.1 - 0.012 * S)], ES2.LINE, 0.004 * S)   # ruga
    return o


TORSO = {}


def torso_def(pts):
    """Caixa torácica + cintura: aperta a cintura, estufa o peito (de perfil vai para a frente), arqueia a lombar."""
    if 'b' not in TORSO:
        return pts
    y0, y1, cx = TORSO['b']
    st, ct = view()
    fs = face_sx()
    wa, ch, lu, sag = T('waist'), T('chest'), T('lumbar'), T('sag')
    out = []
    for x, y in pts:
        v = (y1 - y) / max(1e-6, y1 - y0)               # 0 = embaixo, 1 = em cima
        bump = lambda c, r: math.exp(-((v - c) / r) ** 2)
        k = 1 - wa * bump(0.30, 0.13) * (1 - 0.5 * abs(st)) + 0.5 * ch * bump(0.66, 0.15) * (1 - abs(st))
        nx = cx + (x - cx) * k
        side = (x - cx) * fs                            # > 0 = lado da frente (de perfil)
        if abs(st) > 0.3:
            if side > 0:
                nx += fs * abs(st) * (ch * 0.07 * S * bump(0.64, 0.16) + sag * 0.05 * S * bump(0.10, 0.12) - wa * 0.02 * S * bump(0.30, 0.12))
            else:
                nx += fs * abs(st) * (lu * 0.05 * S * bump(0.24, 0.10))          # lombar: as costas entram acima da bunda
        out.append((nx, y))
    return out


def outline(pts, color, width_px, loop=False, widths=None, blend=0, amount=1.0, desc='outline'):
    if desc.startswith('perna_contorno_'):
        return ''
    if desc.startswith('perna_') and not desc.startswith('perna_v3'):
        return leg_layers(pts, color, desc)
    if desc.startswith('bermuda_'):
        return shorts_layers(pts, color)
    if CC.get('shorts', True) and color == ES2.LINE and not loop and desc == 'outline' and 0.055 * S < width_px < 0.075 * S:
        return ''                                         # contorno antigo da bermuda
    if desc == 'colete_contorno':
        p2 = torso_def(pts)
        o = wline(p2, width_px * 1.05)
        o += back_details(p2)
        return o
    if desc == 'cabeca_contorno':
        return wline(ES2.xf(pts), width_px * 1.05, shade=0.35)
    return _outline_prev(pts, color, width_px, loop, widths, blend, amount, desc)


def region(pts, color, blend=0, invert=False, amount=1.0, feather=0.0, desc='region'):
    if desc == 'colete':
        ys = [p[1] for p in pts]; xs = [p[0] for p in pts]
        TORSO['b'] = (min(ys), max(ys), (min(xs) + max(xs)) / 2)
        TORSO['x'] = (min(xs), max(xs))
        return _region_prev(torso_def(pts), color, blend, invert, amount, feather, desc)
    if desc == 'colete_sombra':
        return _region_prev(torso_def(pts), color, blend, invert, amount, feather, desc)
    return _region_prev(pts, color, blend, invert, amount, feather, desc)


PG.outline, PG.region = outline, region


def back_details(tp):
    """De costas: omoplatas, vinco do meio do colete. De perfil: nada (a forma já diz)."""
    st, ct = view()
    if ct > -0.5 or 'b' not in TORSO:
        return ''
    y0, y1, cx = TORSO['b']
    h = y1 - y0
    o = ''
    for sd in (-1, 1):
        x = cx + sd * 0.05 * S
        bl = [(x - sd * 0.010 * S, y0 + 0.22 * h), (x + sd * 0.012 * S, y0 + 0.32 * h), (x + sd * 0.006 * S, y0 + 0.42 * h)]
        o += _out0(bl, ES2.LINE, 0.0045 * S)
    o += _out0([(cx + 0.002 * S, y0 + 0.30 * h), (cx - 0.002 * S, y0 + 0.62 * h), (cx + 0.001 * S, y0 + 0.86 * h)], ES2.LINE, 0.0035 * S)
    return o


def glute_c(cxp, cyp, half, rx_, gl, fs, st):
    """Centro do glúteo: a parte de trás dele passa um pouco da linha das costas do colete (mais para o Griffin, menos para o Kaiser)."""
    sty = E.STYLE.get(CURP.get('style'), {})
    depth = PG.TORSO_B * sty.get('W', 1.0) * (1.06 + 2.2 * sty.get('pb', 0.0)) * 0.92     # meia-profundidade do tronco perto do quadril
    back = cxp - fs * depth
    out = (0.010 + 0.016 * gl) * S * (0.4 if T('flat', False) else 1.0)
    bx_full = back - fs * out + fs * rx_
    bx = cxp + (bx_full - cxp) * min(1.0, abs(st) / 0.9)
    return bx, cyp + 0.030 * S + (0.012 * S if T('flat', False) else 0.0)


PROF = {}


def _catmull(P, n=8, closed=True):
    out = []
    m = len(P)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        if not closed:
            p0 = P[max(0, i - 1)]; p3 = P[min(m - 1, i + 2)]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(P[-1])
    return out


def pelvis_profile(cxp, cyp, half, top, bot, gl, fs, a):
    """Pélvis de perfil como UMA forma (pera): devolve o polígono e o trecho de trás (aberto) que leva contorno."""
    sty = E.STYLE.get(CURP.get('style'), {})
    depth = PG.TORSO_B * sty.get('W', 1.0) * (1.06 + 2.2 * sty.get('pb', 0.0)) * 0.92
    dF = half + (depth * 0.80 - half) * a
    dB = half + (depth * 0.84 - half) * a
    flat = T('flat', False)
    out = a * (0.004 + 0.012 * gl) * S * (0.35 if flat else 1.0)
    gy = cyp + (0.045 if flat else 0.032 + 0.030 * max(0.0, gl - 1.0)) * S     # bunda de velho cai mais baixo; a grande sai por baixo do casaco
    pants = not CC.get('shorts', True)
    th = PG.LEG_W / 2.0 * 1.22 * (1.55 * 1.30 if pants else 1.55) * T('thigh', 1.0) * 0.95   # meia-largura da coxa no topo (leg_shape)
    X = lambda u: cxp + fs * u
    # onde a coxa REAL está (as pernas já foram montadas): a curva do glúteo tem que morrer na parte de trás dela
    yb = bot + 0.030 * S
    cand = []
    for v in LEGSTATE.values():
        near_ = [p for p in v['poly'] if abs(p[1] - yb) < 0.02 * S]
        if near_:
            cand.append(min(p[0] * fs for p in near_))
    tuck = fs * min(cand) + fs * 0.002 * S if cand else X(-th)
    # Blair: o quadril/bunda cabe ENTRE as linhas das pernas, só passa um pouco da coxa de trás
    tb = (cxp - tuck) * fs
    dB = min(dB, tb + a * 0.032 * S * gl)
    out = min(out, 0.022 * S * gl)
    pts = [(X(dF), top),                                       # frente em cima (some sob o colete)
           (X(-dB * 0.80), top + 0.006 * S),                   # lombar: começa DENTRO da barra do colete (sem espora)
           (X(-dB - out * 0.45), cyp + 0.004 * S),
           (X(-dB - out), gy),                                 # ponto mais de trás do glúteo
           (X(-dB - out * 0.55), gy + 0.040 * S),
           (tuck, bot + 0.030 * S),                           # entra na coxa por trás, tangente
           (X(0.0), bot + 0.002 * S),
           (X(dF * 0.96), bot - 0.010 * S)]
    poly = _catmull(pts, 8, True)
    back = _catmull(pts[1:6], 8, False)
    g0 = pts[4]; g1 = pts[5]
    PROF['fold'] = [(tuck + fs * 0.024 * S, bot + 0.006 * S), (tuck + fs * 0.036 * S, bot + 0.013 * S), (tuck + fs * 0.052 * S, bot + 0.011 * S)]   # vinco curto do glúteo, DENTRO da silhueta
    return poly, back



def pelvis_layers(sty, limbs, bo, lw):
    """Pélvis com glúteo, por cima do topo das pernas e por baixo do colete."""
    hp = {k: limbs[k]['hp'] for k in 'RL'}
    st, ct = view()
    fs = face_sx()
    pants = not CC.get('shorts', True)
    col = ES2.PG.C['leg'] if pants else sty.get('shorts', '#7d8f44')
    if not pants and not sty.get('shorts'):
        col = ES2.PG.C['leg']
    cxp = (hp['R'][0] + hp['L'][0]) / 2
    cyp = (hp['R'][1] + hp['L'][1]) / 2
    half = abs(hp['R'][0] - hp['L'][0]) / 2 + PG.LEG_W * (1.20 if pants else 1.10) * T('thigh', 1.0) * T('hipw', 1.0)
    gl = T('glute', 1.0)
    top, bot = cyp - 0.040 * S, cyp + 0.095 * S
    # base: feijão da pélvis (mais largo embaixo), a virilha um pouco abaixo do quadril
    base = []
    n = 40
    for i in range(n):
        a = 2 * math.pi * i / n
        ca, sa = math.cos(a), math.sin(a)
        rx = half * (1.0 + 0.10 * max(0, sa))
        ry = (bot - top) / 2
        base.append((cxp + rx * ca, (top + bot) / 2 + ry * sa))
    a3 = min(1.0, max(0.0, (abs(st) - 0.25) / 0.65))     # 0 = frente/costas, 1 = perfil
    o = ''
    if a3 <= 0.0:
        # FRENTE/COSTAS: feijão; só os lados têm contorno (a borda de baixo some dentro das coxas: sem "linha de fralda")
        side_pts = [p for p, a_ in zip(base, [2 * math.pi * i / n for i in range(n)]) if math.sin(a_) < 0.35]
        k0 = next(i for i in range(n) if math.sin(2 * math.pi * i / n) >= 0.35)
        ordered = [p for p in base[k0:] + base[:k0] if p in side_pts]
        o += wline(ordered, 0.0115 * S * 2.0, loop=False)
        o += _reg0(base, col)
    else:
        # PERFIL/3-4 (Blair: pera; o glúteo é a curva de trás da PRÓPRIA pélvis, não uma bola colada):
        # lombar entra -> curva do glúteo sai pouco além da linha das costas -> desce e entra na coxa por trás
        prof, back_open = pelvis_profile(cxp, cyp, half, top, bot, gl, fs, a3)
        o += wline(back_open, 0.0115 * S * 2.0, loop=False)   # contorno ANTES do preenchimento: só a metade de fora aparece
        o += _reg0(prof, col)
    # sombra embaixo da pélvis
    if a3 <= 0.0:
        o += _reg0([(cxp - half * 0.9, bot - 0.012 * S), (cxp + half * 0.9, bot - 0.012 * S), (cxp + half * 0.7, bot + 0.004 * S), (cxp - half * 0.7, bot + 0.004 * S)], (0, 0, 0, 0.12))
    L = ES2.LINE
    if ct < -0.5:                                       # COSTAS: dobra do meio, as duas formas, bolsos, cós
        o += _out0([(cxp, top + 0.020 * S), (cxp + 0.002 * S, bot + 0.004 * S)], L, 0.006 * S)
        for sd in (-1, 1):
            gx = cxp + sd * half * 0.48
            fold = [(gx - sd * half * 0.42, bot - 0.004 * S), (gx, bot + 0.010 * S * gl), (gx + sd * half * 0.40, bot - 0.010 * S)]
            o += _out0(fold, L, 0.006 * S)
            if not CC.get('shorts', True):              # calça: dobras em V nascem embaixo do assento e sobem para o quadril
                for j, (k1, k2) in enumerate(((0.36, 0.70), (0.42, 0.86))):
                    y0_ = bot + (0.030 + 0.022 * j) * S
                    o += _out0([(cxp + sd * half * k1, y0_), (cxp + sd * half * (k1 + k2) / 2, y0_ - 0.012 * S), (cxp + sd * half * k2, y0_ - 0.030 * S)], L, 0.0040 * S)
            hl =[(gx - sd * half * 0.25, top + 0.035 * S), (gx + sd * half * 0.05, top + 0.028 * S)]
            o += _out0(hl, (1, 1, 1, 0.35), 0.008 * S)                                  # brilho em cima de cada lado
            pk = [(gx - 0.024 * S, top + 0.034 * S), (gx + 0.024 * S, top + 0.034 * S), (gx + 0.021 * S, top + 0.066 * S), (gx, top + 0.074 * S), (gx - 0.021 * S, top + 0.066 * S)]
            o += _out0(pk, L, 0.0045 * S, loop=True)
        o += _out0([(cxp - half * 0.95, top + 0.022 * S), (cxp, top + 0.026 * S), (cxp + half * 0.95, top + 0.022 * S)], L, 0.0045 * S)
    elif ct > 0.5:                                      # FRENTE: dobra da virilha e a braguilha
        for sd in (-1, 1):
            o += _out0([(cxp + sd * 0.006 * S, bot - 0.004 * S), (cxp + sd * half * 0.30, bot - 0.030 * S), (cxp + sd * half * 0.55, bot - 0.034 * S)], L, 0.0045 * S)
        o += _out0([(cxp + 0.004 * S, top + 0.030 * S), (cxp + 0.006 * S, bot - 0.012 * S)], L, 0.004 * S)
    elif a3 > 0.0:                                      # 3/4 e perfil: vinco curto onde o glúteo vira coxa
        g = PROF['fold']
        o += _out0(g, L, 0.0050 * S)
    return o


def saia_layers(sty, limbs, bo, lw):
    out = _saia_prev(sty, limbs, bo, lw)
    if CURP.get('style') in ES2.CAST and not CURP.get('no_pelvis'):
        return [pelvis_layers(sty, limbs, bo, lw)] + out
    return out


E.saia_layers = saia_layers
