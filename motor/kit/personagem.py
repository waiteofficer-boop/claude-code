"""Desenhista do ferroviário (ep1) para o Synfig: cada chamada de draw(pose, seed)
devolve as camadas de UM desenho. O tremor de linha (boil) vem do seed: desenho novo
a cada 2 quadros = traço que treme a cada 2 quadros.
"""
import math
import sif as _sif
import random
from sif import region, outline, group, BLEND_ONTO

S = 1000.0          # altura do personagem em px
R = 0.16 * S        # raio da cabeça (Rick: cabeça ~0,33 da altura)

C = dict(
    line='#1c1514', skin='#f4efe6', skin_sh='#ddd2c2',
    vest='#31b393', vest_sh='#23927a', vest_dk='#1d4a3c',
    leg='#3b2b29', cap='#f2f3f8', cap_sh='#c9cede', stripe='#2e4d8f', brim='#232b45',
    red='#d7262b', red_sh='#a81a20', hair='#6b3d1e', hair_dk='#4a2912', btn='#e8b440',
    eye='#3a2418', white='#ffffff', steel='#5d6670', steel_lt='#9aa3ad', wood='#8a4f26', wood_dk='#5e3416',
    spark='#ffc23a', sweat='#9fd8f5', shadow='#000000',
)

LINE = 0.0085 * S       # contorno do corpo
ARM_W = 0.0175 * S      # braço "de macarrão" aprovado
LEG_W = 0.021 * S
SH_V = 0.80                     # altura do ombro no tronco (0 = quadril, 1 = topo)
L_ARM = (0.12 * S, 0.12 * S)
ARM_HOOK = None
ARM_ANAT = False                 # teste de 16/12 piorou o braço relaxado: desligado até o dono dizer o que está errado


def _anat(m, side, face_sx, dobra_min=18.0, dobra_max=150.0):
    """cotovelo: dobra entre dobra_min e dobra_max graus (nada de braço travado reto nem dobrado pra trás).
    O lado da dobra é o natural: o cotovelo fica pra FORA do corpo e pra BAIXO; o comprimento dos ossos não muda."""
    import math as _m
    sh, el, hd = m['sh'], m['el'], m['hand']
    L1 = _m.hypot(el[0] - sh[0], el[1] - sh[1]); L2 = _m.hypot(hd[0] - el[0], hd[1] - el[1])
    if L1 < 1 or L2 < 1: return
    a1 = _m.atan2(el[1] - sh[1], el[0] - sh[0]); a2 = _m.atan2(hd[1] - el[1], hd[0] - el[0])
    d = (a2 - a1 + _m.pi) % (2 * _m.pi) - _m.pi              # dobra atual (com sinal)
    out = side * (1 if face_sx >= 0 else -1)                  # +1: cotovelo pro lado de fora desta mão
    # sinal "natural": a mão volta pra dentro/pra cima em relação ao braço de cima
    nat = -out if _m.cos(a1) * 0 + _m.sin(a1) >= -0.2 else out
    mag = abs(_m.degrees(d))
    if _m.copysign(1, d) != nat and mag > 4:                  # dobrado pro lado errado: espelha
        d = -d
    mag = abs(_m.degrees(d))
    if mag < dobra_min: d = _m.radians(dobra_min) * nat
    elif mag > dobra_max: d = _m.radians(dobra_max) * nat
    a2n = a1 + d
    m['hand'] = (el[0] + L2 * _m.cos(a2n), el[1] + L2 * _m.sin(a2n))
L_LEG = (0.17 * S, 0.17 * S)
TORSO_H = 0.27 * S
TORSO_A = 0.097 * S      # meia largura (frente)
TORSO_B = 0.66 * TORSO_A  # meia profundidade


# ----------------------------------------------------------------- utilidades
class Boil:
    """Tremor de linha suave: cada forma ganha uma onda própria por desenho."""

    def __init__(self, seed, amp=1.6):
        self.rng = random.Random(seed)
        self.amp = amp

    def wob(self, pts, amp=None, closed=False):
        a = self.amp if amp is None else amp
        if a <= 0 or len(pts) < 2:
            return pts
        r = self.rng
        p1, p2, p3 = r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0, 6.28)
        k1, k2 = r.choice([1, 2]), r.choice([2, 3])
        n = len(pts)
        out = []
        for i, (x, y) in enumerate(pts):
            t = i / (n if closed else max(n - 1, 1))
            dx = a * (0.7 * math.sin(2 * math.pi * k1 * t + p1) + 0.3 * math.sin(2 * math.pi * k2 * t + p2))
            dy = a * (0.7 * math.cos(2 * math.pi * k1 * t + p3) + 0.3 * math.sin(2 * math.pi * k2 * t + p1))
            out.append((x + dx, y + dy))
        return out

    def w(self, width):
        return width * self.rng.uniform(0.93, 1.07)


def ellipse(cx, cy, rx, ry, n=72, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return pts


def shift(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def rot_about(p, c, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def ik2(a, t, l1, l2, pref):
    """IK de 2 ossos, comprimentos fixos. pref = direção preferida da junta."""
    dx, dy = t[0] - a[0], t[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    d2 = min(max(d, abs(l1 - l2) + 1.0), l1 + l2 - 0.5)
    ux, uy = dx / d, dy / d
    tt = (a[0] + ux * d2, a[1] + uy * d2)
    ca = (l1 * l1 + d2 * d2 - l2 * l2) / (2 * l1 * d2)
    ang = math.acos(max(-1, min(1, ca)))
    best = None
    for sgn in (1, -1):
        c, s = math.cos(sgn * ang), math.sin(sgn * ang)
        ex, ey = ux * c - uy * s, ux * s + uy * c
        j = (a[0] + ex * l1, a[1] + ey * l1)
        mid = ((a[0] + tt[0]) / 2, (a[1] + tt[1]) / 2)
        score = (j[0] - mid[0]) * pref[0] + (j[1] - mid[1]) * pref[1]
        if best is None or score > best[0]:
            best = (score, j)
    return best[1], tt


def arm_path(a, j, t, n=10, mole=0.55):
    """BRAÇO ORGÂNICO (dono, 16/12: 'duro, parece robô'): em vez de dois palitos com uma quina no cotovelo,
    uma curva contínua que passa pelo cotovelo (bezier) misturada com o desenho de juntas: o braço tem dobra macia e peso."""
    base = limb_path(a, j, t, n)
    cx, cy = 2 * j[0] - (a[0] + t[0]) / 2, 2 * j[1] - (a[1] + t[1]) / 2       # controle: a curva passa pelo cotovelo no meio
    m = len(base)
    out = []
    for i, (px, py) in enumerate(base):
        u = i / (m - 1)
        bx = (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * cx + u * u * t[0]
        by = (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * cy + u * u * t[1]
        out.append((px + (bx - px) * mole, py + (by - py) * mole))
    return out


def limb_path(a, j, t, n=10):
    """Dois trechos quase retos com filete curto na junta (cotovelo/joelho em curva)."""
    l1 = math.hypot(j[0] - a[0], j[1] - a[1])
    l2 = math.hypot(t[0] - j[0], t[1] - j[1])
    r = 0.22 * min(l1, l2)
    d1 = ((j[0] - a[0]) / (l1 or 1), (j[1] - a[1]) / (l1 or 1))
    d2 = ((t[0] - j[0]) / (l2 or 1), (t[1] - j[1]) / (l2 or 1))
    p0 = (j[0] - d1[0] * r, j[1] - d1[1] * r)
    p2 = (j[0] + d2[0] * r, j[1] + d2[1] * r)
    pts = [a]
    for i in range(1, n):
        f = i / n
        pts.append((a[0] + (p0[0] - a[0]) * f, a[1] + (p0[1] - a[1]) * f))
    for i in range(0, n + 1):
        f = i / n
        x = (1 - f) ** 2 * p0[0] + 2 * (1 - f) * f * j[0] + f * f * p2[0]
        y = (1 - f) ** 2 * p0[1] + 2 * (1 - f) * f * j[1] + f * f * p2[1]
        pts.append((x, y))
    for i in range(1, n + 1):
        f = i / n
        pts.append((p2[0] + (t[0] - p2[0]) * f, p2[1] + (t[1] - p2[1]) * f))
    return pts


def dashed(pts, dash=7, gap=6):
    """Divide uma polilinha em tracinhos (costura do suspensório)."""
    segs, cur, acc, on = [], [pts[0]], 0.0, True
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        pos = 0.0
        while pos < L:
            lim = (dash if on else gap) - acc
            step = min(lim, L - pos)
            pos += step
            acc += step
            p = (x0 + (x1 - x0) * pos / L, y0 + (y1 - y0) * pos / L)
            if on:
                cur.append(p)
            if acc >= (dash if on else gap) - 1e-6:
                if on and len(cur) > 1:
                    segs.append(cur)
                on = not on
                acc = 0.0
                cur = [p]
    return segs


# ----------------------------------------------------------------- o desenho
def draw(P, seed):
    """P = pose (dict). Devolve lista de camadas Synfig."""
    bo = Boil(seed, amp=P.get('boil', 1.7))
    import estilos as E
    sty = E.set_style(P)
    PLONG[0] = P.get('plong', 0.0) or 0.0
    if PLONG[0]:                               # de cima: tronco mais curto, boné desce um pouco (mostra a copa)
        P = dict(P, squash=P.get('squash', 1.0) * (1 - 0.28 * PLONG[0]), cap_dy=P.get('cap_dy', 0.0) + 0.10 * R * PLONG[0])
    TORSO_A = globals()['TORSO_A'] * sty.get('W', 1.0)
    TORSO_B = globals()['TORSO_B'] * sty.get('W', 1.0)
    pb = sty.get('pb', 0.0)
    L = []
    th = math.radians(P['th'])
    hth = math.radians(P.get('hth', P['th']))
    ct0, st0 = math.cos(th), math.sin(th)          # quadril
    face_sx = 1 if st0 >= 0 else -1          # para que lado da tela ele olha
    tw = math.radians(P.get('twist', 0.0))
    ct, st = math.cos(th + tw), math.sin(th + tw)  # tronco (gira contra o quadril)
    G = P['G']
    Hc = (P['x'], G - P['hip'] * S)
    lean = math.radians(P.get('lean', 0.0)) * face_sx
    squash = P.get('squash', 1.0)
    bend = P.get('bend', 0.0)
    lw = bo.w(LINE)

    # --- tronco: cápsula "feijão", larga em baixo
    hwS = math.hypot(TORSO_A * ct, TORSO_B * st)
    th_h = TORSO_H * squash
    widen = 1.0 / max(squash, 0.6) ** 0.5
    bottom = (Hc[0], Hc[1] + 0.018 * S)

    def tor(u, v):
        """u em [-1,1] (largura), v em [0,1] (de baixo para cima) -> tela."""
        prof = (1.0 + (0.06 + 2.2 * pb) * (1 - v) * (1 + 1.5 * pb * math.sin(math.pi * v))) * (1 - 0.35 * max(0, v - 0.80) ** 2 / 0.04 * 0.3)
        x = bottom[0] + u * hwS * prof * widen
        y = bottom[1] - v * th_h
        x -= face_sx * bend * 0.035 * S * 4 * v * (1 - v)
        return rot_about((x, y), Hc, lean)

    def torso_outline(n=80):
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            ca_, sa_ = math.cos(a), math.sin(a)
            u = math.copysign(abs(ca_) ** 0.62, ca_)
            # metade de cima mais redonda (ombros), metade de baixo mais cheia
            vv = math.copysign(abs(sa_) ** (0.75 if sa_ < 0 else 0.55), sa_)
            v = 0.5 - 0.5 * vv
            pts.append(tor(u, 1 - v))
        return pts

    def body_pt(phi, v, rad=1.0):
        """Ponto na superfície do tronco no ângulo phi (0 = peito)."""
        px = TORSO_A * rad * math.sin(phi) * ct + TORSO_B * rad * math.cos(phi) * st
        nx, nz = math.sin(phi) / TORSO_A, math.cos(phi) / TORSO_B
        nn = math.hypot(nx, nz)
        vis = (-nx * st + nz * ct) / nn
        u = max(-0.97, min(0.97, px / hwS))
        return tor(u, v), vis

    def local_to_screen(xl, zl):
        return xl * ct + zl * st, -xl * st + zl * ct   # (x na tela, profundidade)

    # --- pontos de encaixe
    def shoulder(side):          # side: +1 esquerda do personagem, -1 direita
        X, dep = local_to_screen(side * TORSO_A * 0.86, 0)
        u = max(-0.9, min(0.9, X / hwS))
        return tor(u, SH_V), dep

    def hip(side):
        xl = side * TORSO_A * 0.55
        X, dep = xl * ct0, -xl * st0
        u = X / hwS
        return tor(u, 0.07), dep

    head_c = tor(0, 1.0)
    head_c = (head_c[0] + P.get('head_dx', 0.0), head_c[1] - 0.68 * R + P.get('head_dy', 0.0))
    htilt = math.radians(P.get('htilt', 0.0))

    # --- membros
    limbs = {}
    for side, key in ((-1, 'R'), (1, 'L')):
        sh, sdep = shoulder(side)
        hp, hdep = hip(side)
        if P.get('hip_tilt') or P.get('sh_tilt'):       # andar de frente: quadril cai do lado da perna livre, ombro ao contrário
            hp = (hp[0], hp[1] + side * TORSO_A * 0.55 * ct0 * math.sin(math.radians(P.get('hip_tilt', 0.0))))
            sh = (sh[0], sh[1] + side * TORSO_A * 0.86 * ct * math.sin(math.radians(P.get('sh_tilt', 0.0))))
        if P.get('shrug'):                               # ombros sobem (recuo/encolhida)
            sh = (sh[0], sh[1] - P['shrug'])
        su = P.get('sh_up', {}).get(key)                 # ombro de UM lado sobe/avança (acompanha o braço)
        if su:
            sh = (sh[0] + su[0] * face_sx, sh[1] - su[1])
        hand_t = P['hands'][key]
        if 'arm_ang' in P:          # balanço do braço a partir do ombro real
            a = math.radians(P['arm_ang'][key])
            r = P.get('arm_reach', 0.94) * (L_ARM[0] + L_ARM[1])
            hand_t = (sh[0] + face_sx * r * math.sin(a), sh[1] + r * math.cos(a))
        foot_t = P['feet'][key]
        roll = P.get('foot_roll', {}).get(key, 0.0)
        ankle_t = shoe_ankle(foot_t, roll, face_sx, abs(st0))
        epx, _ = local_to_screen(side * 1.0, -0.6)
        epref = P.get('elbow_pref', {}).get(key, (epx, 0.15))
        kpx, _ = local_to_screen(side * 0.25, 1.0)
        kpref = P.get('knee_pref', {}).get(key, (kpx, -0.25))
        el, hand = ik2(sh, hand_t, L_ARM[0], L_ARM[1], epref)
        kn, ankle = ik2(hp, ankle_t, L_LEG[0], L_LEG[1], kpref)
        if abs(st0) < 0.6 and not P.get('thigh_front'):
            # de frente/3/4 o joelho dobra PARA A CÂMERA: perna reta (escorço), leve curva para fora
            ankle = ankle_t
            mx, my = (hp[0] + ankle[0]) / 2, (hp[1] + ankle[1]) / 2
            kn = (mx + side * 0.006 * S * ct0, my)
        # a sola acompanha o tornozelo que a IK alcançou (o pé nunca se solta da perna)
        foot = (foot_t[0] + ankle[0] - ankle_t[0], foot_t[1] + ankle[1] - ankle_t[1])
        limbs[key] = dict(sh=sh, el=el, hand=hand, hp=hp, kn=kn, foot=foot, ankle=ankle, roll=roll, dep=sdep)
        lj = P.get('leg_j', {}).get(key)           # juntas e sapato já calculados (andar clássico)
        if lj:
            limbs[key].update(kn=lj['kn'], ankle=lj['ankle'], shoe=lj['shoe'], foot=lj.get('sole', lj['ankle']))
        fk = P.get('arm_fk', {}).get(key)          # braço por ÂNGULOS (ombro, cotovelo): comprimento fixo, cotovelo em arco
        if fk:
            a1 = math.radians(fk[0]); a2 = math.radians(fk[0] + fk[1])
            el_ = (sh[0] + face_sx * L_ARM[0] * math.sin(a1), sh[1] + L_ARM[0] * math.cos(a1))
            limbs[key].update(el=el_, hand=(el_[0] + face_sx * L_ARM[1] * math.sin(a2), el_[1] + L_ARM[1] * math.cos(a2)))
        aj = P.get('arm_rel', {}).get(key)         # braço dado em relação ao ombro
        if aj:
            limbs[key].update(el=(sh[0] + aj['el'][0], sh[1] + aj['el'][1]), hand=(sh[0] + aj['hand'][0], sh[1] + aj['hand'][1]))
        if ARM_ANAT:                               # anatomia (dono, 16/12): o braço nunca fica um palito reto; o cotovelo dobra pro lado natural
            _anat(limbs[key], side, face_sx)
        if ARM_HOOK:                               # pós-processo do braço (ombro que sobe, cotovelo para fora)
            ARM_HOOK(limbs[key], key, side, dict(tor=tor, face_sx=face_sx, ct=ct, st=st, sh0=shoulder(side)[0], P=P))

    def arm_layers(k):
        m = limbs[k]
        pts = bo.wob(arm_path(m['sh'], m['el'], m['hand']), 1.0)
        out = [outline(pts, C['line'], bo.w(ARM_W), desc='braco_' + k)]
        hx, hy = m['hand']
        if P.get('pockets'):          # mão no bolso: some
            return out
        hr = 0.8 * 1.6 * ARM_W
        out.append(region(bo.wob(ellipse(hx, hy, hr, hr * 0.92, 36), 0.6, True), C['line'], desc='mao_' + k))
        if k in P.get('grip', {}):                   # punho fechado no cabo: dedos por cima, polegar marcado
            a = math.radians(P['grip'][k])
            d = (math.cos(a), math.sin(a))
            th_ = [(hx - d[1] * hr * 0.9 - d[0] * hr * 0.2, hy + d[0] * hr * 0.9 - d[1] * hr * 0.2),
                   (hx - d[0] * hr * 0.1, hy - d[1] * hr * 0.1)]
            out.append(outline(th_, '#3a2c2a', 0.004 * S, desc='polegar'))
        return out

    def leg_layers(k, dark=False):
        m = limbs[k]
        pts = bo.wob(limb_path(m['hp'], m['kn'], m['ankle']), 1.0)
        out = [outline(pts, C['line'], bo.w(LEG_W + 2 * lw * 0.75), desc='perna_contorno_' + k),
               outline(pts, C.get('leg_far', '#2b1f1d') if dark else C['leg'], LEG_W, desc='perna_' + k)]
        if sty.get('shorts'):                              # bermuda: a coxa vestida, a canela na cor da pele
            th_ = bo.wob(limb_path(m['hp'], ((m['hp'][0] + m['kn'][0]) / 2, (m['hp'][1] + m['kn'][1]) / 2), m['kn']), 0.8)
            out.append(outline(th_, C['line'], bo.w(LEG_W * 1.75 + 2 * lw * 0.75)))
            out.append(outline(th_, sty['shorts'], LEG_W * 1.75, desc='bermuda_' + k))
        sh_pts = m.get('shoe') or shoe_shape(m['foot'], m['roll'] + math.degrees(P.get('foot_rot', {}).get(k, 0.0)), face_sx, abs(st0))
        out.append(region(bo.wob(sh_pts, 0.6, True), C['line'], desc='sapato_' + k))
        out.append(outline(bo.wob(sh_pts, 0.6, True), C['line'], 0.004 * S, loop=True))
        return out

    # --- sombra de contato no chão
    fxs = [limbs[k]['foot'][0] for k in 'RL']
    sw = (max(fxs) - min(fxs)) / 2 + 0.11 * S
    lift = min(G - limbs[k]['foot'][1] for k in 'RL')
    if not P.get('no_shadow'):
        L.append(region(ellipse((max(fxs) + min(fxs)) / 2, G + 0.004 * S, sw, 0.022 * S, 60),
                        (0.23, 0.13, 0.07, max(0.18, 0.42 - lift / S)), feather=6, desc='sombra_contato'))

    # --- serra (fica atrás das mãos)
    saw = P.get('saw')
    if saw:
        L += saw_layers(saw, bo)

    near = 'R' if limbs['R']['dep'] >= limbs['L']['dep'] else 'L'
    far = 'L' if near == 'R' else 'R'
    front_both = abs(st) < 0.2 and ct > 0       # de frente: os dois braços por fora
    back_view = ct < -0.5

    # aba do boné atrás da cabeça (vista de costas)
    hat = None if P.get('noHat') else sty.get('hat', 'cap')
    if hat == 'none':
        hat = None
    brim = brim_layers(head_c, hth, htilt, bo, lw) if hat in ('cap', 'flatcap') and not sem_bone(P) else []
    brim_behind = math.cos(hth) < -0.05
    if brim_behind:
        L += brim

    # braço de trás
    if not front_both:
        L += arm_layers(far)
    # pernas atrás do colete (a coxa da frente pode vir por cima quando agachado)
    L += leg_layers(far, dark=abs(st) > 0.5)
    thigh_front = P.get('thigh_front', False)
    if not thigh_front:
        L += leg_layers(near)
    L += E.saia_layers(sty, limbs, bo, lw)

    # mechas laterais do cabelo (atrás da cabeça)
    L += hair_tufts(head_c, hth, htilt, bo, lw)

    # --- colete
    tpts = bo.wob(torso_outline(), 1.5, True)
    inner = []
    sh_off = 0.045 * S
    inner.append(region(tpts, C['vest'], desc='colete'))
    # faixa de sombra do lado contrário à luz (luz vem da esquerda-alto da tela)
    inner.append(region(shift(tpts, -_sif.LSX[0] * sh_off, -0.02 * S), C['vest_sh'], blend=BLEND_ONTO, invert=True, desc='colete_sombra'))
    outfit = sty.get('outfit', 'vest')
    inner += E.outfit_layers(outfit, tor, body_pt, ct, bo)
    # cinto
    belt = [tor(u / 10.0, 0.17) for u in range(-12, 13)]
    inner.append(outline(bo.wob(belt, 0.8), C['line'], 0.013 * S, blend=BLEND_ONTO, desc='cinto'))
    # suspensórios
    if ct > -0.2 and outfit == 'vest':
        for sgn in (-1, 1):
            pts, vis = [], []
            for i in range(13):
                v = 1.02 - i * (0.83 / 12)
                ph = sgn * (0.52 - 0.10 * i / 12)
                p, vv = body_pt(ph, v)
                if vv > 0.02:
                    pts.append(p)
            if len(pts) > 2:
                pts = bo.wob(pts, 0.6)
                inner.append(outline(pts, C['vest_dk'], 0.014 * S, blend=BLEND_ONTO, desc='suspensorio'))
                for seg in dashed(pts, 0.008 * S, 0.006 * S):
                    inner.append(outline(seg, '#d9efe6', 0.0028 * S, blend=BLEND_ONTO, desc='costura'))
                inner.append(region(ellipse(pts[-1][0], pts[-1][1], 0.0085 * S, 0.0085 * S, 24), C['btn'], blend=BLEND_ONTO))
                inner.append(outline(ellipse(pts[-1][0], pts[-1][1], 0.0085 * S, 0.0085 * S, 24), C['line'], 0.003 * S, loop=True, blend=BLEND_ONTO))
    if ct < 0.2 and outfit in ('vest', 'plaid'):   # costas: suspensório em X
        for sgn in (-1, 1):
            pts = []
            for i in range(15):
                f = i / 14
                v = 1.02 - f * 0.84
                ph = math.pi + sgn * (0.55 - 1.05 * f)
                p, vv = body_pt(ph, v)
                if vv > 0.02:
                    pts.append(p)
            if len(pts) > 2:
                pts = bo.wob(pts, 0.6)
                inner.append(outline(pts, C['vest_dk'], 0.014 * S, blend=BLEND_ONTO, desc='suspensorio_costas'))
                for seg in dashed(pts, 0.008 * S, 0.006 * S):
                    inner.append(outline(seg, '#d9efe6', 0.0028 * S, blend=BLEND_ONTO))
    # bolsos
    for sgn in (-1, 1):
        c0, vis = body_pt(sgn * 0.95, 0.56)
        if vis > 0.35 and outfit in ('vest', 'suit', 'yellow'):
            sq = min(1.0, vis)
            w2, h2 = 0.022 * S * sq, 0.019 * S
            rect = [(c0[0] - w2, c0[1] - h2), (c0[0] + w2, c0[1] - h2), (c0[0] + w2, c0[1] + h2), (c0[0] - w2, c0[1] + h2), (c0[0] - w2, c0[1] - h2)]
            inner.append(outline(bo.wob(rect, 0.5), C['vest_dk'], 0.0045 * S, blend=BLEND_ONTO, desc='bolso'))
    L.append(group(inner, desc='colete_grupo'))
    L.append(outline(tpts, C['line'], lw, loop=True, desc='colete_contorno'))

    # --- lenço vermelho de bolinhas (no peito)
    pc, pvis = body_pt(0, 0.85)
    L += E.outfit_front(outfit, body_pt, bo, lw)
    if pvis > 0.15 and outfit == 'vest':
        a, _ = body_pt(-0.62, 1.0)
        b, _ = body_pt(0.62, 1.0)
        tip, _ = body_pt(0.0, 0.70)
        tip = (tip[0] + P.get('scarf_dx', 0.0), tip[1] + P.get('scarf_dy', 0.0))
        if math.cos(th) < 0.5:   # de lado o triângulo fica estreito
            pass
        tri = [a, ((a[0] + tip[0]) / 2, (a[1] + tip[1]) / 2), tip, ((b[0] + tip[0]) / 2, (b[1] + tip[1]) / 2), b,
               ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.01 * S)]
        tri = bo.wob(tri, 0.7, True)
        ins = [region(tri, C['red'])]
        for (du, dv) in ((-0.25, 0.93), (0.22, 0.95), (0.0, 0.82), (-0.1, 0.76)):
            p, vv = body_pt(du * 1.2, dv)
            if vv > 0.2:
                ins.append(region(ellipse(p[0], p[1], 0.0055 * S, 0.0055 * S, 16), C['white'], blend=BLEND_ONTO))
        ins.append(region(shift(tri, -_sif.LSX[0] * 0.012 * S, 0), C['red_sh'], blend=BLEND_ONTO, invert=True))
        L.append(group(ins, desc='lenco'))
        L.append(outline(tri, C['line'], lw * 0.8, loop=True, desc='lenco_contorno'))

    if thigh_front:
        L += leg_layers(near)
    # braço da frente (de frente: os dois)
    if front_both:
        L += arm_layers(far)
    # braço do lado da câmera levantado acima do ombro (marreta, aceno): passa pela FRENTE da cabeça
    arm_up = (P.get('arm_front') or (limbs[near]['hand'][1] < limbs[near]['sh'][1] - 0.02 * S)) and not P.get('arm_behind')   # arm_behind: o braço estica para o fundo da cena, atrás da cabeça
    held = P.get('held_layers', [])
    if not arm_up:
        L += held
        L += arm_layers(near)

    # --- cabeça
    if P.get('so_cabeca'):                       # só a cabeça (corpos desenhados à parte: menino de quatro, bebê no cesto)
        L = hair_tufts(head_c, hth, htilt, bo, lw)
        arm_up = False
    L += E.hair_back(sty, head_c, hth, htilt, bo, lw, P)      # volume do cabelo por trás da cabeça (curto, afro, cachos, comprido)
    hpts = bo.wob(ellipse(head_c[0], head_c[1], R, R, 90), 1.3, True)
    hin = [region(hpts, C['skin'], desc='cabeca')]
    hin += hair_mass(head_c, hth, htilt, bo)
    hin += hair_top(head_c, hth, htilt, bo, P)
    hin += E.head_inner(sty, head_c, hth, htilt, bo)
    hin.append(region(shift(hpts, -_sif.LSX[0] * 0.16 * R, -0.12 * R), C['skin_sh'], blend=BLEND_ONTO, invert=True, desc='cabeca_sombra'))
    # sombra da aba do boné na testa
    if math.cos(hth) > -0.2 and hat and not sem_bone(P):
        cl = CAP_LINE
        band = [(head_c[0] - 1.2 * R, head_c[1] - cl - 0.02 * R), (head_c[0] + 1.2 * R, head_c[1] - cl - 0.02 * R),
                (head_c[0] + 1.2 * R, head_c[1] - cl + 0.16 * R), (head_c[0] - 1.2 * R, head_c[1] - cl + 0.10 * R)]
        band = [rot_about(p, head_c, htilt) for p in band]
        hin.append(region(band, (0.83, 0.79, 0.72, 0.55), blend=BLEND_ONTO, desc='sombra_aba'))
    L.append(group(hin, desc='cabeca_grupo'))
    L.append(outline(hpts, C['line'], lw, loop=True, desc='cabeca_contorno'))
    L += face_layers(head_c, hth, htilt, P, bo)
    if ((sem_bone(P) and sty.get('hat', 'cap') != 'none') or (P.get('wind') and not hat)) and not P.get('penteado'):
        L += hair_wild(head_c, hth, htilt, bo, P, lw)
    L += E.face_extras(head_c, hth, htilt, sty, bo)

    if not brim_behind:
        L += brim
    if hat in ('cap', 'flatcap'):
        L += cap_layers(head_c, hth, htilt, P, bo, lw, flat=(hat == 'flatcap'))
    elif hat:
        L += E.hat_layers(hat, head_c, hth, htilt, P, bo, lw)
    L += E.hair_front(sty, head_c, hth, htilt, bo, lw, P)     # coque e cachos por cima
    if not P.get('so_cabeca'):
        L += E.props_layers(P, limbs, head_c, bo)
    if arm_up:
        L += held
        L += arm_layers(near)

    if P.get('sweat'):
        L += sweat_layers(head_c, hth, P['sweat'], bo)
    if P.get('sparks'):
        L += spark_layers(P['sparks'], seed)
    if P.get('effort_lines'):
        L += effort_lines(head_c, face_sx, bo)
    limbs['head'] = head_c
    L += P.get('top_layers', [])                 # objetos que ficam por cima de tudo (celular, mãos sobre a boca)
    return L, limbs


# ----------------------------------------------------------------- cabeça
PLONG = [0.0]


def face_yaw(hth):
    """Yaw 'de desenho' do rosto: de perfil o rosto fica no meio da metade da frente."""
    h = math.atan2(math.sin(hth), math.cos(hth))
    sg, h = (1 if h >= 0 else -1), abs(h)
    e = 0.5 * h if h <= math.pi / 2 else math.pi / 4 + (h - math.pi / 2) * 1.5
    return sg * e


def hpt(head_c, hth, phi, vy, htilt, rr=1.0):
    """Ponto na esfera da cabeça. phi=0 é o rosto; vy em raios (para cima +)."""
    vy = vy + 0.30 * PLONG[0] * (1 - 0.3 * vy)      # câmera de cima: o rosto sobe na cabeça
    ring = math.sqrt(max(0.0, 1 - vy * vy))
    a = phi + face_yaw(hth)
    x = head_c[0] + R * 0.86 * rr * ring * math.sin(a)
    y = head_c[1] - R * vy
    return rot_about((x, y), head_c, htilt), math.cos(a) * ring


def sem_bone(P):
    """O boné saiu da cabeça (voou) ou o personagem está sem chapéu: o cabelo inteiro aparece."""
    return bool(P.get('noHat')) or math.hypot(P.get('cap_dx', 0.0), P.get('cap_dy', 0.0)) > 0.30 * R


def hair_top(head_c, hth, htilt, bo, P):
    """Couro cabeludo: cobre o topo da cabeça e desce em FRANJA de mechas na testa e na frente das orelhas (2 tons).
    Com o boné na cabeça só a franja e as laterais aparecem por baixo dele; sem o boné aparece tudo."""
    cf = math.cos(hth)                                   # 1 = rosto de frente, -1 = de costas
    sf = math.sin(hth)
    n = 26
    solto = sem_bone(P)
    wind = P.get('wind', 0.0)
    base = -0.36 if not solto else -0.30                 # linha do cabelo na testa (em R, negativo = acima do centro)
    pts = [(head_c[0] - 1.1 * R, head_c[1] - 1.15 * R), (head_c[0] + 1.1 * R, head_c[1] - 1.15 * R)]
    low = []
    for i in range(n + 1):
        u = 1.0 - 2.0 * i / n                            # da direita para a esquerda da tela
        cen = u - 0.55 * sf                              # o rosto fica deslocado para o lado em que ele olha
        testa = max(0.0, 1.0 - (cen / 0.62) ** 2) * max(0.0, cf * 0.5 + 0.5)   # 1 no meio da testa, 0 nas têmporas
        y = base - 0.20 * testa                          # sobe no meio da testa, desce nas têmporas (frente das orelhas)
        if abs(cen) > 0.62:
            y = base + 0.30 * min(1.0, (abs(cen) - 0.62) / 0.3)       # costeleta
        zig = (0.075 if i % 2 else -0.02) * (1.5 if solto else 1.0)   # pontas das mechas
        cob = max(0.0, min(1.0, (-cf + 0.15) / 0.5))                  # 0 de frente e de perfil, 1 de costas: o cabelo desce e cobre a cabeça inteira
        y = y + (P.get('nuca_y', 1.20) - y) * cob
        zig = zig * (1.0 - cob * (0.0 if 'nuca_y' in P else 1.0) - (0.5 * cob if 'nuca_y' in P else 0.0))
        low.append((head_c[0] + u * 1.05 * R + (wind * 0.05 * R if i % 2 else 0.0), head_c[1] + (y + zig) * R))
    pts = [rot_about(p, head_c, htilt) for p in pts + low]
    out = [region(bo.wob(pts, 0.6, True), C['hair'], desc='cabelo_topo')]
    for k in range(5):                                   # fios: traços curvos seguindo o penteado
        u = -0.7 + 0.35 * k
        ln = [(head_c[0] + u * R, head_c[1] - 0.98 * R), (head_c[0] + (u + 0.06 + 0.05 * wind) * R, head_c[1] - 0.72 * R), (head_c[0] + (u + 0.02 + 0.10 * wind) * R, head_c[1] - 0.46 * R)]
        out.append(outline(bo.wob([rot_about(p, head_c, htilt) for p in ln], 0.4), C['hair_dk'], 0.0045 * S, blend=BLEND_ONTO, desc='fio_topo'))
    out.append(region(shift(pts, -_sif.LSX[0] * 0.10 * R, -0.04 * R), C['hair_dk'], blend=BLEND_ONTO, invert=True, amount=0.55))
    return [group(out, desc='cabelo_topo_grupo', blend=BLEND_ONTO)]


def hair_wild(head_c, hth, htilt, bo, P, lw):
    """Sem o boné: mechas bagunçadas saindo PARA FORA da cabeça, puxadas pelo vento, cada uma num tempo (overlap)."""
    wind = P.get('wind', 0.0)
    ph = P.get('wind_ph', 0.0)
    out = []
    for k, (a0, ln_) in enumerate(((-62, 0.30), (-38, 0.40), (-14, 0.46), (10, 0.42), (34, 0.36), (58, 0.28))):
        a = math.radians(a0)
        bx, by = head_c[0] + 0.95 * R * math.sin(a), head_c[1] - 0.95 * R * math.cos(a)
        fl = 0.10 * math.sin(ph * 2.3 + k * 1.9)                               # tremula
        tip = (bx + (math.sin(a) * 0.5 + wind * (0.9 + fl)) * ln_ * R, by - (math.cos(a) * 0.75 + 0.25 * fl) * ln_ * R)
        w = 0.13 * R
        tri = [(bx - w * math.cos(a), by - w * math.sin(a)), tip, (bx + w * math.cos(a), by + w * math.sin(a))]
        tri = bo.wob([rot_about(p, head_c, htilt) for p in tri], 0.5, True)
        out.append(region(tri, C['hair'], desc='mecha_solta'))
        out.append(outline(tri[:3], C['line'], lw * 0.8))
        out.append(outline([tri[0], ((tri[0][0] + tri[1][0]) / 2, (tri[0][1] + tri[1][1]) / 2)], C['hair_dk'], 0.004 * S))
    return out


def hair_mass(head_c, hth, htilt, bo):
    """Cabelo da nuca em MECHAS pontudas (como costas.png), recortado na cabeça."""
    top = 0.55
    n = 72
    phis = [math.pi - 1.40 + 2.80 * i / n for i in range(n + 1)]
    vis = [math.cos(ph + hth) > 0 for ph in phis]
    if not any(vis):
        return []
    idx = [i for i, v in enumerate(vis) if v]
    nl = 9                                    # mechas ao longo da nuca
    lens = [0.20, 0.28, 0.22, 0.31, 0.24, 0.30, 0.21, 0.27, 0.19]

    def low(i):
        u = i / n * nl
        k = min(nl - 1, int(u))
        fr = u - k
        tri = 1 - abs(2 * fr - 1)             # 0 nas juntas, 1 na ponta
        return 0.02 + 0.08 * (1 - tri) - (lens[k] + 0.02) * tri

    upper, lower = [], []
    for n_, i in enumerate(idx):
        a = phis[i] + hth
        x = head_c[0] + R * math.sin(a)
        if (n_ == 0 and i > 0) or (n_ == len(idx) - 1 and i < n):
            x = head_c[0] + R * 1.05 * (1 if math.sin(a) > 0 else -1)
        upper.append(rot_about((x, head_c[1] - R * top), head_c, htilt))
        lower.append(rot_about((x, head_c[1] - R * low(i)), head_c, htilt))
    pts = upper + lower[::-1]
    out = [region(bo.wob(pts, 0.7, True), C['hair'], desc='cabelo_nuca')]
    # fios: um traço curvo descendo até a ponta de cada mecha
    for k in range(nl):
        i = int((k + 0.5) / nl * n)
        a = phis[i] + hth
        if math.cos(a) < 0.25:
            continue
        x0 = head_c[0] + R * math.sin(a)
        y1 = head_c[1] - R * low(i) - 0.04 * R
        bend_ = 0.06 * R * math.sin(a)
        ln = [(x0 + bend_ * 0.3, head_c[1] - R * 0.36), (x0 + bend_ * 0.8, head_c[1] - R * 0.12), (x0 + bend_, y1)]
        ln = [rot_about(p, head_c, htilt) for p in ln]
        out.append(outline(bo.wob(ln, 0.4), C['hair_dk'], 0.0045 * S, blend=BLEND_ONTO, desc='fio'))
    # sombra do cabelo do lado contrário à luz
    out.append(region(shift(pts, -_sif.LSX[0] * 0.10 * R, 0), C['hair_dk'], blend=BLEND_ONTO, invert=True, amount=0.6))
    return [group(out, desc='cabelo_grupo', blend=BLEND_ONTO)]


def hair_tufts(head_c, hth, htilt, bo, lw):
    out = []
    for side in (-1, 1):
        ph = side * math.radians(98)
        a = ph + hth
        if math.cos(a) > 0.35:
            continue
        sx = math.sin(a)
        bx = head_c[0] + R * 0.93 * sx
        by = head_c[1] - R * 0.28
        o = 1 if sx > 0 else -1
        k = min(1.0, abs(sx) * 1.2)
        pts = [(bx - o * 0.05 * R, by - 0.12 * R), (bx + o * 0.20 * R * k, by - 0.06 * R), (bx + o * 0.23 * R * k, by + 0.10 * R),
               (bx + o * 0.12 * R * k, by + 0.06 * R), (bx + o * 0.10 * R * k, by + 0.30 * R), (bx - o * 0.04 * R, by + 0.16 * R)]
        pts = [rot_about(p, head_c, htilt) for p in pts]
        pts = bo.wob(pts, 0.6, True)
        out.append(region(pts, C.get('tuft', C['hair']), desc='mecha'))
        out.append(outline(pts, C['line'], lw * 0.8, loop=True))
    return out


def face_layers(head_c, hth, htilt, P, bo):
    S = globals()['S'] * (R / (0.135 * globals()['S']))   # traços do rosto na escala da cabeça
    out = []
    expr = P.get('expr', 'smug')
    look = P.get('look', (0.0, 0.0))
    blink = float(P.get('blink', 0.0) or 0.0)
    lwf = 0.0075 * S
    for side in (-1, 1):
        ph = side * 0.36
        (ex, ey), vis = hpt(head_c, hth, ph + look[0] * 0.10, -0.12 + look[1] * 0.06, htilt)
        if vis < 0.12:
            continue
        sq = max(0.35, vis)
        rx, ry = 0.0115 * S * sq * P.get("eye_scale", 1.0), 0.0150 * S * P.get("eye_scale", 1.0)
        closed = blink >= 0.75 or (expr in ('happy', 'laugh') and not P.get('olho_aberto')) or (expr == 'wink' and side > 0)
        if expr == 'shock' and not blink:
            rx, ry = rx * 1.25, ry * 1.3
        if closed:
            arc = [(ex - rx * 1.3, ey + (0.002 * S if blink else 0.004 * S)), (ex, ey - (0.0 if blink else 0.006 * S)),
                   (ex + rx * 1.3, ey + (0.002 * S if blink else 0.004 * S))]
            out.append(outline(bo.wob(arc, 0.4), C['line'], lwf * 0.7, desc='olho_fechado'))
        else:
            if expr in ('effort', 'angry', 'grumpy', 'yell'):
                ry *= 0.6
            half = 0.25 <= blink < 0.75
            if expr == 'sad':                        # triste: olho caído
                ry *= 0.78
            if half:                                 # meio piscar: pálpebra desce até o meio do olho
                ry *= 0.45
            if P.get('eye_white'):                    # olho ARREGALADO: branco grande com contorno e pupila pequena
                eb = ellipse(ex, ey, rx * 2.3, ry * 1.9, 32)
                out.append(region(eb, '#fbfbf6', desc='branco_do_olho'))
                out.append(outline(eb, C['line'], lwf * 0.8, loop=True))
                rx, ry = rx * 0.62, ry * 0.62
            e = ellipse(ex, ey, rx, ry, 28)
            out.append(region(bo.wob(e, 0.4, True), C['eye'], desc='olho'))
            if expr not in ('effort', 'angry', 'yell'):
                out.append(region(ellipse(ex - rx * 0.35 + look[0] * rx * 0.3, ey - ry * 0.35 + look[1] * ry * 0.3, rx * 0.32, rx * 0.32, 12), C['white']))
            if expr in ('smug', 'focus', 'effort', 'angry', 'grumpy', 'yell', 'suspicious', 'sad') or half:
                hard = expr in ('effort', 'angry', 'grumpy', 'yell')
                lid = [(ex - rx * 1.6, ey - ry * (0.9 if hard else 0.45)), (ex + rx * 1.6, ey - ry * (0.9 if hard else 0.55))]
                out.append(outline(bo.wob(lid, 0.3), C['line'], lwf * 0.65, desc='palpebra'))
        # sobrancelha
        (bx, by), bvis = hpt(head_c, hth, side * 0.38, 0.13, htilt)
        if bvis > 0.12:
            bw = 0.023 * S * max(0.4, bvis)
            if expr in ('effort', 'angry', 'yell', 'grumpy'):
                inn, outr = 0.014 * S, -0.010 * S     # bravo: ponta de dentro desce
            elif expr == 'sad':
                inn, outr = -0.017 * S, 0.009 * S     # triste: a ponta de dentro SOBE e a de fora cai
            elif expr == 'shock':
                inn, outr = -0.018 * S, -0.012 * S    # susto: sobem
            elif expr == 'suspicious':
                inn, outr = (-0.014 * S, -0.016 * S) if side < 0 else (0.008 * S, -0.002 * S)
            elif expr == 'focus':
                inn, outr = 0.004 * S, -0.002 * S
            elif expr == 'happy':
                inn, outr = -0.004 * S, 0.0
            else:
                inn, outr = 0.0 + (0.004 * S if side < 0 else -0.003 * S), 0.0
            p_in = (bx - side * bw, by + inn)
            p_out = (bx + side * bw, by + outr)
            out.append(outline(bo.wob([p_in, p_out], 0.3), C['line'], 0.0115 * S, desc='sobrancelha'))
    # boca
    (mx, my), mvis = hpt(head_c, hth, 0.08, -0.52, htilt)
    if mvis > 0.15:
        sq = max(0.4, mvis)
        vis_m = P.get('mouth')
        if vis_m == 'teeth':
            expr = 'effort'
        shape_m = {'B': (0.020, 0.006), 'C': (0.020, 0.011), 'D': (0.026, 0.018), 'E': (0.014, 0.013), 'F': (0.009, 0.008), 'G': (0.020, 0.008)}
        if vis_m in shape_m or (vis_m is None and expr in ('laugh', 'yell', 'shock')):
            mw, mh = shape_m.get(vis_m, {'laugh': (0.028, 0.018), 'yell': (0.030, 0.022), 'shock': (0.012, 0.016)}.get(expr, (0.02, 0.01)))
            e = ellipse(mx, my + 0.002 * S, mw * S * sq, mh * S, 30)
            if expr == 'laugh' and vis_m is None:     # sorriso aberto: metade de cima reta
                e = [(x_, max(y_, my - 0.004 * S)) for x_, y_ in e]
            out.append(region(bo.wob(e, 0.3, True), '#5a1e1e', desc='boca_aberta'))
            out.append(region(ellipse(mx, my + mh * S * 0.55, mw * S * sq * 0.6, mh * S * 0.35, 20), '#d8606a'))
            if vis_m in ('B', 'G'):
                out.append(region(ellipse(mx, my - mh * S * 0.35, mw * S * sq * 0.8, mh * S * 0.35, 20), C['white']))
            out.append(outline(e, C['line'], 0.005 * S, loop=True, desc='boca'))
            return out
        if vis_m == 'A' or expr in ('grumpy', 'angry', 'sad'):
            m = [(mx - 0.016 * S * sq, my + 0.006 * S), (mx, my - 0.002 * S), (mx + 0.016 * S * sq, my + 0.006 * S)] if vis_m != 'A' else \
                [(mx - 0.014 * S * sq, my), (mx + 0.014 * S * sq, my)]
            out.append(outline(bo.wob(m, 0.3), C['line'], 0.0055 * S, desc='boca'))
            return out
        if expr == 'effort':
            w2, h2 = 0.030 * S * sq, 0.0115 * S
            box = [(mx - w2, my - h2), (mx + w2, my - h2 * 1.1), (mx + w2 * 1.05, my + h2), (mx - w2 * 0.95, my + h2 * 1.1)]
            box = bo.wob(box, 0.4, True)
            out.append(region(box, C['white'], desc='dentes'))
            out.append(outline([(mx - w2, my), (mx + w2, my)], C['line'], 0.003 * S))
            for k in (-0.5, 0.0, 0.5):
                out.append(outline([(mx + k * w2, my - h2), (mx + k * w2, my + h2)], C['line'], 0.0025 * S))
            out.append(outline(box, C['line'], 0.005 * S, loop=True, desc='boca'))
        elif expr == 'smug':
            m = [(mx - 0.016 * S * sq, my), (mx - 0.004 * S * sq, my + 0.007 * S), (mx + 0.010 * S * sq, my + 0.003 * S), (mx + 0.020 * S * sq, my - 0.008 * S)]
            out.append(outline(bo.wob(m, 0.3), C['line'], 0.0055 * S, desc='boca'))
        elif expr in ('happy', 'wink'):
            m = [(mx - 0.02 * S * sq, my - 0.004 * S), (mx, my + 0.009 * S), (mx + 0.02 * S * sq, my - 0.004 * S)]
            out.append(outline(bo.wob(m, 0.3), C['line'], 0.0055 * S, desc='boca'))
        elif expr == 'oh':
            out.append(region(ellipse(mx, my, 0.007 * S * sq, 0.009 * S, 20), C['line']))
        else:
            m = [(mx - 0.012 * S * sq, my + 0.002 * S), (mx + 0.012 * S * sq, my)]
            out.append(outline(bo.wob(m, 0.3), C['line'], 0.005 * S, desc='boca'))
    return out


# ----------------------------------------------------------------- boné
CAP_W = 1.14 * R
CAP_H = 1.02 * R
CAP_LINE = 0.50 * R      # Rick: boné mais para trás, testa aparece


def cap_frame(head_c, P):
    dx, dy = P.get('cap_dx', 0.0), P.get('cap_dy', 0.0)
    return (head_c[0] + dx, head_c[1] - CAP_LINE + dy)


def cap_layers(head_c, hth, htilt, P, bo, lw, flat=False):
    out = []
    cx, cy = cap_frame(head_c, P)
    ctilt = htilt + math.radians(P.get('cap_rot', 0.0) - 5.0)   # boné assentado: no máximo 5 graus de lado
    ey, rx, ry = cy - 0.24 * R, 1.04 * R, 0.60 * R
    pc = math.asin(-(cy - ey) / ry)            # ângulo do corte na borda
    n = 70
    dome = []
    for i in range(n + 1):
        ps = (math.pi - pc) - (math.pi - 2 * pc) * i / n
        dome.append((cx + rx * math.cos(ps), ey - ry * math.sin(ps)))
    rim = []
    half = rx * math.cos(pc)
    for i in range(1, n):
        f = i / n
        x = cx + half * (1 - 2 * f)
        rim.append((x, cy + 0.07 * R * math.sin(math.pi * f) * max(0.2, math.cos(hth) * 0.5 + 0.5)))
    shape = dome + rim
    shape = [rot_about(p, (cx, cy), ctilt) for p in shape]
    shape = bo.wob(shape, 1.1, True)
    ins = [region(shape, C['capW'] if flat else C['cap'], desc='bone')]
    # gomos listrados: meridianos que giram com a cabeça
    N = 34
    for k in range(N):
        al = 2 * math.pi * k / N + hth
        if math.cos(al) <= 0.03 or flat:
            continue
        pts = []
        for j in range(15):
            ps = math.pi / 2 - (math.pi / 2 - pc) * j / 14
            x = cx + rx * math.cos(ps) * math.sin(al)
            y = ey - ry * math.sin(ps) + 0.07 * R * (j / 14) ** 2 * math.cos(al)
            pts.append(rot_about((x, y), (cx, cy), ctilt))
        ins.append(outline(bo.wob(pts, 0.5), C['stripe'], 0.0085 * S * (0.55 + 0.45 * math.cos(al)), blend=BLEND_ONTO, desc='listra'))
    if flat:
        ins.append(region(shift(shape, -_sif.LSX[0] * 0.20 * R, -0.10 * R), (0, 0, 0, 0.28), blend=BLEND_ONTO, invert=True, desc='bone_sombra'))
    else:
        ins.append(region(shift(shape, -_sif.LSX[0] * 0.20 * R, -0.10 * R), C['cap_sh'], blend=BLEND_ONTO, invert=True, desc='bone_sombra'))
        ins.append(region(shift(shape, -_sif.LSX[0] * 0.20 * R, -0.10 * R), (0.10, 0.18, 0.40, 0.25), blend=BLEND_ONTO, invert=True))
    out.append(group(ins, desc='bone_grupo'))
    out.append(outline(shape, C['line'], lw, loop=True, desc='bone_contorno'))
    bt = rot_about((cx, ey - ry * 0.99), (cx, cy), ctilt)
    out.append(region(ellipse(bt[0], bt[1], 0.025 * R * 5 * 0.2 * 1.1 + 0.01 * S, 0.01 * S + 0.025 * R, 24), C['line']))
    out.append(region(ellipse(bt[0], bt[1], 0.0095 * S, 0.0095 * S, 24), C['stripe'], desc='botao'))
    return out


def brim_layers(head_c, hth, htilt, bo, lw):
    """Aba projetada pelo ângulo da cabeça (some atrás, vira ponta de perfil)."""
    cx, cy = head_c[0], head_c[1] - CAP_LINE + 0.02 * R
    rc = 0.98 * R
    wb, db = 0.70 * R, 0.62 * R
    loc = []
    n = 24
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi * i / n
        loc.append((wb * math.sin(t), rc * 0.55 + db * math.cos(t) + 0.15 * R))
    t0 = math.asin(min(0.99, wb / rc))
    for i in range(n + 1):
        t = t0 - 2 * t0 * i / n
        loc.append((rc * math.sin(t), rc * math.cos(t)))
    ch, sh = math.cos(hth), math.sin(hth)
    pts = []
    for xl, zl in loc:
        X = xl * ch + zl * sh
        dep = -xl * sh + zl * ch
        pts.append(rot_about((cx + X, cy + 0.11 * dep), head_c, htilt))
    pts = bo.wob(pts, 0.6, True)
    return [region(pts, C['brim'], desc='aba'), outline(pts, C['line'], lw * 0.9, loop=True, desc='aba_contorno')]


# ----------------------------------------------------------------- extras
def saw_layers(sw, bo):
    """Serra de arco. sw = dict(cx, y) centro da lâmina no topo do trilho."""
    cx, y = sw['cx'], sw['y']
    hl = 0.13 * S
    hh = 0.10 * S
    out = []
    blade = [(cx - hl, y), (cx + hl, y)]
    frame = [(cx - hl + 0.004 * S, y), (cx - hl + 0.01 * S, y - hh), (cx + hl - 0.01 * S, y - hh), (cx + hl, y - 0.004 * S)]
    out.append(outline(bo.wob(frame, 0.6), C['line'], 0.016 * S, desc='arco_contorno'))
    out.append(outline(bo.wob(frame, 0.6), C['steel'], 0.009 * S, desc='arco'))
    out.append(outline(blade, C['line'], 0.010 * S))
    out.append(outline(blade, C['steel_lt'], 0.005 * S, desc='lamina'))
    g = [(cx - hl - 0.002 * S, y - 0.01 * S), (cx - hl - 0.035 * S, y - 0.03 * S), (cx - hl - 0.045 * S, y - 0.10 * S),
         (cx - hl - 0.022 * S, y - 0.115 * S), (cx - hl + 0.006 * S, y - 0.095 * S), (cx - hl + 0.008 * S, y - 0.03 * S)]
    g = bo.wob(g, 0.6, True)
    out.append(group([region(g, C['wood']), region(shift(g, -_sif.LSX[0] * 0.008 * S, 0), C['wood_dk'], blend=BLEND_ONTO, invert=True)], desc='cabo'))
    out.append(outline(g, C['line'], 0.006 * S, loop=True, desc='cabo_contorno'))
    return out


def saw_grip(sw):
    return (sw['cx'] - 0.13 * S - 0.025 * S, sw['y'] - 0.075 * S)


def saw_top(sw, f=0.25):
    return (sw['cx'] - 0.13 * S + 0.26 * S * f, sw['y'] - 0.10 * S)


def sweat_layers(head_c, hth, amt, bo):
    sx = 1 if math.sin(hth) >= 0 else -1
    x = head_c[0] - sx * 0.55 * R
    y = head_c[1] - 0.05 * R + amt * 0.25 * R
    d = [(x, y - 0.20 * R), (x + 0.08 * R, y), (x, y + 0.08 * R), (x - 0.08 * R, y)]
    d = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        r = 0.075 * R
        px = x + r * math.sin(a)
        py = y + r * math.cos(a) * (1.0 if math.cos(a) > 0 else 2.2)
        d.append((px, py))
    return [region(d, C['sweat'], desc='suor'), outline(d, C['line'], 0.004 * S, loop=True)]


def spark_layers(sp, seed):
    rng = random.Random(seed * 7 + 3)
    out = []
    x0, y0 = sp['x'], sp['y']
    for i in range(sp.get('n', 6)):
        a = math.radians(rng.uniform(-170, -10))
        r0 = rng.uniform(0.01, 0.03) * S
        r1 = r0 + rng.uniform(0.02, 0.06) * S
        p0 = (x0 + r0 * math.cos(a), y0 + r0 * math.sin(a))
        p1 = (x0 + r1 * math.cos(a), y0 + r1 * math.sin(a))
        out.append(outline([p0, p1], C['spark'], 0.006 * S, desc='faisca'))
    return out


def effort_lines(head_c, sx, bo):
    out = []
    for k, ang in enumerate((-60, -35, -10)):
        a = math.radians(ang)
        r0, r1 = 1.25 * R, 1.55 * R
        bx = head_c[0] - sx * 0.0
        p0 = (bx + sx * r0 * math.cos(a) * -1, head_c[1] + r0 * math.sin(a))
        p1 = (bx + sx * r1 * math.cos(a) * -1, head_c[1] + r1 * math.sin(a))
        out.append(outline(bo.wob([p0, p1], 0.6), C['line'], 0.006 * S, desc='esforco'))
    return out



# ----------------------------------------------------------------- sapato (bico e calcanhar) com rolagem
def _shoe_local(prof):
    """Contorno do sapato em coordenadas locais (x para a frente, y para cima), sola em y=0, tornozelo em x=0."""
    toe = 0.020 * S + 0.050 * S * prof
    heel = 0.022 * S
    h = 0.034 * S
    pts = [(-heel, 0.0)]
    for i in range(9):                               # bico arredondado
        a = -math.pi / 2 + math.pi * i / 8
        pts.append((toe - 0.6 * h + 0.6 * h * math.cos(a), 0.5 * h + 0.5 * h * math.sin(a)))
    pts += [(0.012 * S, h * 1.05), (-heel * 0.8, h * 0.95)]
    for i in range(5):                               # calcanhar redondo
        a = math.pi / 2 + math.pi / 2 * i / 4
        pts.append((-heel + 0.4 * h * (1 + math.cos(a)) * 0.6, 0.4 * h + 0.55 * h * math.sin(a)))
    return pts, toe, heel


def _roll(pts, roll, toe, heel):
    """roll > 0: bico para cima, gira no calcanhar; roll < 0: calcanhar sobe, gira na ponta."""
    if abs(roll) < 0.01:
        return pts
    piv = (-heel * 0.8, 0.0) if roll > 0 else (toe * 0.9, 0.0)
    a = math.radians(roll)
    ca, sa = math.cos(a), math.sin(a)
    return [(piv[0] + (x - piv[0]) * ca - (y - piv[1]) * sa, piv[1] + (x - piv[0]) * sa + (y - piv[1]) * ca) for x, y in pts]


def shoe_shape(sole, roll, face_sx, prof):
    if prof < 0.35:                                  # de frente: bico vindo para a câmera (meia-lua)
        w, h = 0.036 * S, 0.030 * S
        pts = [(sole[0] + w * math.cos(math.pi * i / 20), sole[1] - h * math.sin(math.pi * i / 20)) for i in range(21)]
        return pts
    pts, toe, heel = _shoe_local(prof)
    pts = _roll(pts, roll, toe, heel)
    return [(sole[0] + face_sx * x, sole[1] - y) for x, y in pts]


def shoe_ankle(sole, roll, face_sx, prof):
    """Onde fica o tornozelo (fim da perna) para a sola estar em 'sole'."""
    if prof < 0.35:
        return (sole[0], sole[1] - 0.012 * S)
    pts, toe, heel = _shoe_local(prof)
    (x, y), = _roll([(0.0, 0.014 * S)], roll, toe, heel)
    return (sole[0] + face_sx * x, sole[1] - y)
