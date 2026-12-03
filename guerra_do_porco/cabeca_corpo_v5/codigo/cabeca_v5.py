"""CABEÇA v5 (Waite: "parece bola de futebol americano"). Importar DEPOIS de cabeca_v4. O pescoço do v4 fica como está.

Construção (Loomis, "Drawing the Head and Hands"; Preston Blair, "Cartoon Animation" cap. 1):
  - o CRÂNIO é um círculo de verdade (metade de cima sem nenhuma deformação: sx = sy = 1);
  - a MANDÍBULA pendura embaixo do círculo: bochecha quase reta descendo da linha da orelha e queixo LARGO e redondo
    (superelipse), nunca ponta; de 3/4 e de perfil o lado de trás é cortado (a máscara do rosto) e o queixo vai à frente;
  - largura da cabeça entre 0,85 e 1,0 da altura (crânio + mandíbula, sem cabelo).
Cabelo: sai do couro cabeludo e acompanha o crânio redondo com volume por cima (espessura constante, nada de cúpula
pontuda); 4 massas com direção, cada uma com sombra embaixo e brilho em cima; costeletas na frente da orelha;
atrás cobre a nuca até o pescoço.
"""
import math
import elad_style as ES2
import personagem as PG
import estilos as ES
import cabelo_v3 as CB
import sif

S = PG.S
_rx, _ox = ES2._rx, ES2._ox
YAW = [0.0]

# ---- 1) crânio círculo + mandíbula pendurada. (B = queixo em raios abaixo do centro, J = largura da mandíbula, n = quadrado)
JAW = {'elad': (1.26, 1.00, 2.6), 'cutlar': (1.24, 1.00, 2.6), 'griffin': (1.24, 1.06, 2.7),
       'pickett': (1.24, 0.98, 2.5), 'hornby': (1.26, 1.02, 2.6), 'kaiser': (1.26, 1.08, 3.0)}
for st, (B, J, n) in JAW.items():
    ES2.CAST[st]['head'] = dict(sx=1.0, sy_top=1.0, sy_bot=B, jaw=J, jn=n, jawb=0.0)
ES2._DEF['head'] = dict(sx=1.0, sy_top=1.0, sy_bot=1.26, jaw=1.0, jn=2.6, jawb=0.0)


def _ss(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def xf_v5(pts):
    X = ES2.XF
    if not X:
        return pts
    cx, cy = X['c']
    R = PG.R
    H = ES2.HEAD
    k_sx = X['sx'] / max(1e-6, H.get('sx', 1.0))          # o que sobra é a deformação do take (estica/achata)
    J, n = H.get('jaw', 1.0), H.get('jn', 2.6)
    sy = math.sin(YAW[0]); k = abs(sy)
    bk = _ss(-math.cos(YAW[0]) / 0.8)                       # de costas: a nuca é redonda (a mandíbula some atrás)
    J, n = J + (0.97 - J) * bk, n + (2.2 - n) * bk
    o = []
    for x, y in pts:
        u, v = (x - cx) / R, (y - cy) / R
        if v <= 0:                                         # crânio: círculo
            o.append((cx + u * R * X['sx'] * (1 + X.get('bulge', 0.0) * -v), cy + v * R * X['sy_top']))
            continue
        r = math.hypot(u, v)
        a = math.atan2(v, abs(u))
        side = 1.0 if u >= 0 else -1.0
        back = 1.0 if side * sy < 0 else 0.0               # lado da nuca (de 3/4 / perfil)
        A = 1 + (J * (1 - 0.30 * k ** 2 * back) - 1) * _ss(a / (math.pi / 4))
        ca, sa = math.cos(a), math.sin(a)
        Xs = A * ca ** (2.0 / n)
        Ys = X['sy_bot'] * sa ** (2.0 / n)
        px = side * r * Xs * k_sx * (1 - X.get('pinch', 0.0) * v)
        px += (1 if sy >= 0 else -1) * k ** 3 * 0.10 * r * Ys * _ss(a / (math.pi / 3))   # queixo vai para a frente
        o.append((cx + px * R, cy + r * Ys * R))
    return o


ES2.xf = xf_v5
_hb_prev = ES.hair_back


def hair_back_v5(sty, head_c, hth, htilt, bo, lw, P):
    YAW[0] = PG.face_yaw(hth) if P.get('style') in ES2.CAST else 0.0
    return _hb_prev(sty, head_c, hth, htilt, bo, lw, P)


ES.hair_back = hair_back_v5

# ---- 2) cabelo: linha (testa, têmpora, COSTELETA, por cima da orelha, nuca até o pescoço)
SB = {'elad': -0.14, 'cutlar': -0.30, 'griffin': -0.20, 'pickett': -0.10, 'hornby': -0.34, 'kaiser': -0.10}
for st in CB.SPEC:
    CB.SPEC[st]['nape'] = -0.80
    CB.SPEC[st]['sb'] = SB.get(st, -0.12)
    CB.SPEC[st]['vol'] = 1.10 if st != 'pickett' else 1.14


def hairline(sp, phi):
    a = abs(math.atan2(math.sin(phi), math.cos(phi)))
    sb = sp.get('sb', -0.12)
    keys = [(0.0, sp['hl']), (0.90, sp['hl'] - 0.08), (1.16, sp['temple']), (1.30, sb), (1.42, sb + 0.02),
            (1.54, 0.32), (1.95, 0.28), (2.20, -0.40), (2.45, sp['nape'] + 0.14), (math.pi, sp['nape'] + 0.12)]
    def _k(keys):
        v = keys[-1][1]
        for (p0, v0), (p1, v1) in zip(keys, keys[1:]):
            if p0 <= a <= p1:
                t = (a - p0) / (p1 - p0); t = t * t * (3 - 2 * t)
                return v0 + (v1 - v0) * t
        return v
    v = _k(keys)
    kk = abs(math.sin(YAWH[0])) ** 2
    if kk and a > 1.54:                                    # perfil: atrás da orelha o cabelo acompanha o crânio, sem bloco
        v = v + (_k([(1.54, 0.32), (1.95, 0.30), (2.45, 0.0), (math.pi, -0.32)]) - v) * kk
    tip = 0.0
    for c, dep, w in sp['front'] + sp['back']:
        d = math.atan2(math.sin(phi - c), math.cos(phi - c))
        if 1.10 < abs(c) < 1.95:                          # nada de mecha em cima da costeleta e da orelha
            continue
        sk = sp.get('skew', 1.0) * (1 if c < 0 else -1) * (1 if abs(c) < 1.6 else -1)
        d = abs(d) * (1.45 if d * sk > 0 else 0.75)
        if d < w:
            tip = max(tip, dep * (1 - d / w) ** 1.8)
    return v - tip


CB.hairline = hairline
YAWH = [0.0]
NAPE = [(2.50, 0.16, 0.30), (3.0, 0.18, 0.26), (-2.72, 0.17, 0.28), (-2.22, 0.14, 0.28)]
for st in CB.SPEC:
    if not CB.SPEC[st].get('curls'):
        CB.SPEC[st]['back'] = [b for b in CB.SPEC[st]['back'] if abs(b[0]) < 1.95] + NAPE
NM = 4                                                     # massas de mecha


def hair_cap_v5(head_c, hth, htilt, bo, P):
    st = ES2.CURP.get('style')
    sp = CB.SPEC.get(st)
    CC = ES2.CC
    if CC.get('hairdo') == 'bald' and CC.get('hat_on') and not P.get('noHat') and math.cos(PG.face_yaw(hth)) < -0.1:
        R = PG.R; yaw = PG.face_yaw(hth)                   # careca de capacete, de costas: cabelo curto e grisalho na nuca
        top_, bot_ = [], []
        for i in range(25):
            ph = math.pi - 1.30 + 2.6 * i / 24
            q, vis = PG.hpt(head_c, hth, ph, 0.70, 0.0, rr=1.0 / 0.86)
            q2, _ = PG.hpt(head_c, hth, ph, -0.40 - 0.10 * math.cos((i - 12) / 12 * 1.5) + 0.03 * (i % 2), 0.0, rr=1.0 / 0.86)
            top_.append(PG.rot_about(q, head_c, htilt)); bot_.append(PG.rot_about(q2, head_c, htilt))
        band = bo.wob(top_ + bot_[::-1], 0.6, True)
        o = [_rx(band, ES2.CC.get('nape_col', '#e6e2da')), _rx([(x, y + 0.10 * R) for x, y in band], (0, 0, 0, 0.08), blend=13)]
        for i in range(4, 21, 5):
            o.append(_ox([((top_[i][0] + bot_[i][0]) / 2, (top_[i][1] + bot_[i][1]) / 2), bot_[i]], (0.72, 0.70, 0.66, 1.0), 0.004 * S))
        return o + [_ox(band, ES2.LINE, 0.008 * S, loop=True)]
    if not sp or CC.get('hairdo') == 'bald':
        return CB._cap_prev(head_c, hth, htilt, bo, P)
    R = PG.R
    cx, cy = head_c
    yaw = PG.face_yaw(hth)
    YAWH[0] = yaw
    hat_on = bool(CC.get('hat_on')) and not P.get('noHat')
    spk = P.get('spike', 0.0)
    th0 = (sp['vol'] - 1.0) + 0.18 * spk                   # espessura do cabelo acima do crânio (constante: segue o círculo)
    n = 72
    p0, p1 = -math.pi / 2 - yaw, math.pi / 2 - yaw

    def hp(phi, v, rr):
        s = abs(math.sin(phi + yaw))
        bk = _ss((abs(CB.wrap(phi)) - 1.45) / 0.45)        # atrás: a borda acompanha a nuca inteira
        rr2 = rr + (1.0 / 0.86 - rr) * max(s ** 3, bk)                 # na silhueta a linha do cabelo encosta no crânio (não fica dentro)
        return PG.hpt(head_c, hth, phi, v, 0.0, rr=rr2)

    hl_pts = [hp(p0 + (p1 - p0) * i / n, hairline(sp, p0 + (p1 - p0) * i / n), 1.03)[0] for i in range(n + 1)]
    vL, vR = hairline(sp, p0), hairline(sp, p1)
    tR = math.asin(max(-0.99, min(0.99, vR)))
    tL = math.pi - math.asin(max(-0.99, min(0.99, vL)))
    off = (yaw * 0.9) % (math.pi / NM)                     # as massas giram com a cabeça

    def thick(t):
        e = _ss((t - tR) / 0.45) * _ss((tL - t) / 0.45)
        lobe = abs(math.sin(NM * (t - off) + 0.0))
        w = th0 * e * (0.55 + 0.75 * lobe ** 0.6)
        if math.cos(t) * math.sin(yaw) < 0:                # lado da nuca: de perfil quase sem volume extra
            w *= 1 - 0.65 * abs(math.sin(yaw)) ** 2 * min(1.0, abs(math.cos(t)) * 2)
        if spk:
            w += spk * 0.10 * max(0, math.sin(t * 9 + 1)) * max(0, math.sin(t))
        return w
    arc = []
    for i in range(81):
        t = tR + (tL - tR) * i / 80
        r = R * (1.0 + thick(t))
        arc.append((cx + r * math.cos(t), cy - r * math.sin(t)))
    mass = hl_pts + arc
    clampy = cy - CC.get('hat_clamp', 0.95) * R
    if hat_on:
        mass = [(x, max(y, clampy)) for x, y in mass]
    mass = bo.wob([PG.rot_about(q, head_c, htilt) for q in mass], 0.7, True)
    out = []
    # sombra embaixo das mechas (perto da linha do cabelo) + lado da sombra
    band_in = [hp(p0 + (p1 - p0) * i / n, min(0.98, hairline(sp, p0 + (p1 - p0) * i / n) + 0.16), 1.04)[0] for i in range(n + 1)]
    band = [PG.rot_about(q, head_c, htilt) for q in hl_pts + band_in[::-1]]
    grp = [_rx(mass, ES2.HAIR), _rx(bo.wob(band, 0.5, True), ES2.HAIR_DK, blend=13),
           _rx([(x + 0.30 * R, y + 0.18 * R) for x, y in mass], (0, 0, 0, 0.18), blend=13, invert=True)]
    # cada massa: sombra no vale entre massas (cunha escura) e brilho no alto, do lado da luz (esquerda-alto)
    vals = [off + (j + 0.0) * math.pi / NM for j in range(-1, NM + 2)]
    for t in vals:
        if not (tR + 0.15 < t < tL - 0.15):
            continue
        ro = R * (1.0 + thick(t)) + 0.02 * R
        w = [(cx + ro * math.cos(t - 0.10), cy - ro * math.sin(t - 0.10)), (cx + ro * math.cos(t + 0.10), cy - ro * math.sin(t + 0.10)),
             (cx + 0.70 * R * math.cos(t), cy - 0.70 * R * math.sin(t))]
        grp.append(_rx([PG.rot_about(q, head_c, htilt) for q in w], ES2.HAIR_DK, blend=13, amount=0.9))
    out.append(sif.group(grp, desc='cabelo_massa', blend=0))
    for j in range(-1, NM + 1):                            # separação no vale (linha escura que afina para dentro)
        t = off + j * math.pi / NM
        if not (tR + 0.15 < t < tL - 0.15) or hat_on:
            continue
        ro = R * (1.0 + thick(t))
        pts = [PG.rot_about((cx + rr * math.cos(t + 0.10 * (1 - rr / ro)), cy - rr * math.sin(t + 0.10 * (1 - rr / ro))), head_c, htilt) for rr in (ro, ro - 0.08 * R, ro - 0.16 * R, ro - 0.24 * R)]
        out.append(_ox(pts, ES2.HAIR_DK, 0.010 * S, widths=[1.0, 0.8, 0.5, 0.2]))
    # separação das mechas da franja (da risca / do redemoinho até os vales das pontas) - como no v3
    origin_front, origin_back = (sp['part'], 0.92), sp['whorl']
    locks = sorted(sp['front'] + sp['back'], key=lambda l: l[0])
    for (a0, _, _), (a1, _, _) in zip(locks, locks[1:] + [(locks[0][0] + 2 * math.pi, 0, 0)]):
        vphi = CB.wrap((a0 + a1) / 2)
        if 1.10 < abs(vphi) < 1.95:
            continue
        q_end, vis_end = hp(vphi, hairline(sp, vphi) + 0.02, 1.05)
        if vis_end < 0.12:
            continue
        o_phi, o_vy = origin_back if abs(vphi) > 1.6 else origin_front
        spine = []
        for j in range(7):
            t = j / 6
            q, vis = hp(o_phi + CB.wrap(vphi - o_phi) * t, o_vy + (hairline(sp, vphi) + 0.04 - o_vy) * t ** 0.8, 1.06 + 0.06 * (1 - t))
            spine.append((q, vis))
        pts = [PG.rot_about(q, head_c, htilt) for q, vis in spine if vis > 0.05]
        if hat_on:
            pts = [p for p in pts if p[1] > clampy + 0.04 * R]
        if len(pts) >= 3:
            ws = [0.2 + 0.8 * (i / (len(pts) - 1)) ** 0.7 for i in range(len(pts))]
            out.append(_ox(bo.wob(pts[-4:], 0.4), ES2.HAIR_DK, 0.010 * S, widths=ws[-4:]))
    # brilho: um por massa, no alto da massa, do lado da luz
    if not hat_on:
        for j in range(NM + 1):
            tc = off + (j + 0.5) * math.pi / NM
            if not (tR + 0.25 < tc < tL - 0.20):
                continue
            ro = R * (1.0 + thick(tc))
            pts = [PG.rot_about((cx + (ro - 0.09 * R) * math.cos(tc + d), cy - (ro - 0.09 * R) * math.sin(tc + d)), head_c, htilt) for d in (-0.05, 0.02, 0.09, 0.16)]
            out.append(_ox(pts, ES2.HAIR_LT, 0.011 * S, widths=[0.3, 1.0, 0.9, 0.3]))
    if math.cos(yaw) < -0.3 and not hat_on:                # redemoinho de costas
        (wx, wy), vis = hp(origin_back[0], origin_back[1], 1.10)
        if vis > 0.2:
            sw = [PG.rot_about((wx + 0.05 * R * t * math.cos(t * 2.4), wy + 0.035 * R * t * math.sin(t * 2.4)), head_c, htilt) for t in [0.3 * i for i in range(9)]]
            out.append(_ox(sw, ES2.HAIR_DK, 0.007 * S))
    ys = [p[1] for p in mass]; y0, y1 = min(ys), max(ys)
    out.append(_ox(mass, ES2.LINE, 0.010 * S, loop=True, widths=[0.7 + 0.6 * (p[1] - y0) / max(1e-6, y1 - y0) for p in mass]))
    if sp.get('curls') and math.cos(yaw) < 0.2:
        out += CB.curls_back(head_c, hth, htilt, bo, 'front')
    if st == 'elad' and not hat_on:
        out = CB.elad_curl(head_c, hth, htilt, bo, P) + out
    return out


ES2._hair_cap = hair_cap_v5

# ---- 3) linha dos olhos no MEIO da cabeça inteira (topo do círculo ao queixo): com o queixo mais baixo, o rosto desce junto
DY = 0.11
ES2._DEF.update(eye_vy0=-DY, brow_vy=0.44 - DY, nose_vy=-0.34 - DY, stache_vy=-0.50 - DY, mouth_vy=-0.58 - DY, ear_y=-0.04)
ES2.CAST['elad'].update(eye_vy=-0.06 - DY, brow_vy=0.40 - DY)
if 'teeth_vy' in ES2.CAST.get('kaiser', {}):
    ES2.CAST['kaiser']['teeth_vy'] = -0.95

# ---- 4) pescoço mais curto (Waite: "o pescoço não é desse tamanho"): menos espaço entre o queixo e a gola
GAP5 = 0.08
for st, (B, J, n) in JAW.items():
    ES2.CAST[st]['neck'] = B - 0.68 + GAP5
