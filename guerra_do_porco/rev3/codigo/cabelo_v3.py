"""CABELO v3 (pedido do Waite: "bota um cabelo bonito, o cabelo tá tudo estranho"). Importar DEPOIS de elad_style.

O cabelo é desenhado sobre a ESFERA da cabeça (mesma projeção do rosto, gira junto em qualquer vista):
  - uma MASSA base com volume acima do crânio (não é capacete: a borda de baixo é a linha do cabelo, com pontas);
  - a linha do cabelo nasce na testa, desce na têmpora, passa por trás da orelha e termina na nuca;
  - 3 a 5 MECHAS grandes: pontas na borda, direção de crescimento a partir da risca (frente) ou do REDEMOINHO (costas);
  - sombra por baixo de cada massa (as pontas escurecem), linhas de separação em tom escuro (não preto) e faixa de brilho;
  - cachos do Pickett em espiral; ruivo do Griffin saindo do chapéu-coco em mechas.
"""
import math
import elad_style as ES2
import personagem as PG
import estilos as ES

S = PG.S
CC, CURP = ES2.CC, ES2.CURP
_rx, _ox, _reg0, _out0 = ES2._rx, ES2._ox, ES2._reg0, ES2._out0
_cap_prev = ES2._hair_cap
_back_prev = ES.hair_back


def lk(phi, depth, width):
    return (phi, depth, width)


# phi: 0 = meio do rosto; +pi/2 = lado esquerdo do personagem (direita da tela de frente); pi = nuca
SPEC = {
    'elad': dict(hl=0.46, temple=-0.02, nape=-0.42, vol=1.15, part=0.45, whorl=(2.95, 0.62),
                 front=[lk(-0.85, 0.12, 0.34), lk(-0.42, 0.30, 0.40), lk(0.02, 0.22, 0.34), lk(0.38, 0.34, 0.42), lk(0.86, 0.16, 0.34)],
                 back=[lk(1.75, 0.10, 0.30), lk(2.22, 0.20, 0.40), lk(2.62, 0.14, 0.34), lk(3.05, 0.26, 0.42), lk(-2.70, 0.17, 0.38), lk(-2.28, 0.23, 0.40), lk(-1.80, 0.09, 0.30)]),
    'cutlar': dict(hl=0.36, temple=-0.10, nape=-0.52, vol=1.12, part=-0.20, whorl=(3.05, 0.60),
                   front=[lk(-1.05, 0.12, 0.22), lk(-0.70, 0.08, 0.20), lk(0.75, 0.10, 0.20), lk(1.10, 0.14, 0.22)],
                   back=[lk(1.40, 0.16, 0.20), lk(1.75, 0.20, 0.22), lk(2.10, 0.14, 0.22), lk(2.45, 0.22, 0.24), lk(2.85, 0.16, 0.24), lk(-3.0, 0.24, 0.24),
                         lk(-2.6, 0.16, 0.22), lk(-2.2, 0.22, 0.24), lk(-1.85, 0.14, 0.20), lk(-1.45, 0.18, 0.20)]),
    'griffin': dict(hl=0.42, temple=0.05, nape=-0.46, vol=1.13, part=0.0, whorl=(3.0, 0.62),
                    front=[lk(-1.10, 0.14, 0.26), lk(-0.80, 0.10, 0.22), lk(0.80, 0.10, 0.22), lk(1.10, 0.14, 0.26)],
                    back=[lk(1.55, 0.18, 0.26), lk(1.95, 0.24, 0.28), lk(2.40, 0.20, 0.30), lk(2.85, 0.26, 0.30), lk(-2.95, 0.22, 0.30),
                          lk(-2.45, 0.26, 0.30), lk(-2.0, 0.20, 0.28), lk(-1.6, 0.18, 0.26)]),
    'pickett': dict(hl=0.44, temple=0.00, nape=-0.30, vol=1.17, part=0.0, whorl=(3.0, 0.65), curls=True,
                    front=[lk(-0.55, 0.12, 0.40), lk(-0.15, 0.06, 0.25), lk(0.15, 0.06, 0.25), lk(0.55, 0.12, 0.40)],
                    back=[lk(2.2, 0.10, 0.4), lk(2.8, 0.12, 0.4), lk(-2.8, 0.12, 0.4), lk(-2.2, 0.10, 0.4)]),
    'hornby': dict(hl=0.46, temple=0.02, nape=-0.40, vol=1.10, part=0.55, whorl=(2.9, 0.60),
                   front=[lk(-1.05, 0.10, 0.22), lk(1.05, 0.10, 0.22)],
                   back=[lk(1.7, 0.12, 0.26), lk(2.15, 0.16, 0.28), lk(2.65, 0.14, 0.30), lk(3.1, 0.18, 0.30), lk(-2.65, 0.14, 0.30), lk(-2.15, 0.16, 0.28), lk(-1.7, 0.12, 0.26)]),
}


def hairline(sp, phi):
    a = abs(math.atan2(math.sin(phi), math.cos(phi)))
    # testa -> têmpora -> atrás da orelha -> nuca
    keys = [(0.0, sp['hl']), (0.95, sp['hl'] - 0.08), (1.30, sp['temple']), (1.75, sp['temple'] - 0.06), (2.30, sp['nape'] + 0.05), (math.pi, sp['nape'])]
    v = keys[-1][1]
    for (p0, v0), (p1, v1) in zip(keys, keys[1:]):
        if p0 <= a <= p1:
            t = (a - p0) / (p1 - p0); t = t * t * (3 - 2 * t)
            v = v0 + (v1 - v0) * t
            break
    tip = 0.0
    for c, dep, w in sp['front'] + sp['back']:
        d = math.atan2(math.sin(phi - c), math.cos(phi - c))
        sk = sp.get('skew', 1.0) * (1 if c < 0 else -1) * (1 if abs(c) < 1.6 else -1)
        d = abs(d) * (1.45 if d * sk > 0 else 0.75)          # mecha penteada para um lado: um lado da ponta é curvo, o outro reto
        if d < w:
            tip = max(tip, dep * (1 - d / w) ** 1.8)        # ponta da mecha: afinada
    return v - tip


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def hair_cap_v3(head_c, hth, htilt, bo, P):
    st = CURP.get('style')
    sp = SPEC.get(st)
    if not sp or CC.get('hairdo') == 'bald':
        return _cap_prev(head_c, hth, htilt, bo, P)
    R = PG.R
    cx, cy = head_c
    yaw = PG.face_yaw(hth)
    hat_on = bool(CC.get('hat_on')) and not P.get('noHat')
    spk = P.get('spike', 0.0)
    vol = sp['vol'] + 0.18 * spk
    # 1) linha do cabelo visível (da silhueta esquerda à direita), já com as pontas das mechas
    n = 64
    p0, p1 = -math.pi / 2 - yaw, math.pi / 2 - yaw
    hl_pts = []
    for i in range(n + 1):
        phi = p0 + (p1 - p0) * i / n
        v = hairline(sp, phi)
        q, vis = PG.hpt(head_c, hth, phi, v, 0.0, rr=1.04)
        hl_pts.append(q)
    vL, vR = hairline(sp, p0), hairline(sp, p1)
    # 2) silhueta de cima com volume (sobe acima do crânio)
    arc = []
    tR, tL = math.asin(max(-0.99, min(0.99, vR))), math.pi - math.asin(max(-0.99, min(0.99, vL)))
    for i in range(41):
        t = tR + (tL - tR) * i / 40
        bump = 1.0 + (vol - 1.0) * max(0.0, math.sin(t)) ** 0.7
        if spk:
            bump += spk * 0.10 * max(0, math.sin(t * 9 + 1)) * max(0, math.sin(t))
        arc.append((cx + 0.86 * R * 1.04 * bump * math.cos(t), cy - R * bump * math.sin(t)))
    mass = hl_pts + arc
    if hat_on:
        mass = [(x, max(y, cy - CC.get('hat_clamp', 0.95) * R)) for x, y in mass]
    mass = [PG.rot_about(q, head_c, htilt) for q in mass]
    mass = bo.wob(mass, 0.7, True)
    out = []
    # 3) massa: preenchimento + sombra embaixo das mechas (faixa ao longo da borda, presa dentro da massa)
    band_in = []
    for i in range(n + 1):
        phi = p0 + (p1 - p0) * i / n
        v = hairline(sp, phi)
        q, _ = PG.hpt(head_c, hth, phi, min(0.98, v + 0.20), 0.0, rr=1.05)
        band_in.append(q)
    band = [PG.rot_about(q, head_c, htilt) for q in hl_pts + band_in[::-1]]
    import sif
    grp = [_rx(mass, ES2.HAIR), _rx(bo.wob(band, 0.5, True), ES2.HAIR_DK, blend=13)]
    # lado da sombra: metade direita da tela um pouco mais escura (luz da esquerda-alto)
    shade = [(x + 0.30 * R, y + 0.18 * R) for x, y in mass]
    grp.append(_rx(shade, (0, 0, 0, 0.18), blend=13, invert=True))
    out.append(sif.group([g for g in grp], desc='cabelo_massa', blend=0))
    # 4) separação das mechas: da risca (frente) ou do redemoinho (costas) até os vales entre as pontas
    origin_front = (sp['part'], 0.92)
    origin_back = sp['whorl']
    locks = sorted(sp['front'] + sp['back'], key=lambda l: l[0])
    valleys = []
    for (a0, _, w0), (a1, _, w1) in zip(locks, locks[1:] + [(locks[0][0] + 2 * math.pi, 0, locks[0][2])]):
        valleys.append(wrap((a0 + a1) / 2))
    for vphi in valleys:
        q_end, vis_end = PG.hpt(head_c, hth, vphi, hairline(sp, vphi) + 0.02, 0.0, rr=1.05)
        if vis_end < 0.12:
            continue
        back = abs(wrap(vphi)) > 1.6
        o_phi, o_vy = origin_back if back else origin_front
        spine = []
        for j in range(7):
            t = j / 6
            ph = o_phi + wrap(vphi - o_phi) * t
            vy = o_vy + (hairline(sp, vphi) + 0.04 - o_vy) * (t ** 0.8)
            q, vis = PG.hpt(head_c, hth, ph, vy, 0.0, rr=1.06 + 0.06 * (1 - t))
            spine.append((q, vis))
        pts = [PG.rot_about(q, head_c, htilt) for q, vis in spine if vis > 0.05]
        if hat_on:
            pts = [p for p in pts if p[1] > cy - CC.get('hat_clamp', 0.95) * R + 0.04 * R]
        if len(pts) >= 3:
            ws = [0.2 + 0.8 * (i / (len(pts) - 1)) ** 0.7 for i in range(len(pts))]   # afina na raiz, engrossa na ponta (fenda entre mechas)
            out.append(_ox(bo.wob(pts[-4:], 0.4), ES2.HAIR_DK, 0.010 * S, widths=ws[-4:]))
    # 5) faixa de brilho: pedaços de arco do lado da luz, quebrados nas separações
    if not hat_on:
        for j, (ph, vv) in enumerate(((-0.55, 0.78), (-0.20, 0.84), (0.15, 0.82))):
            pts = []
            for k in range(5):
                q, vis = PG.hpt(head_c, hth, ph + 0.05 * k - 0.30 * yaw * 0, vv - 0.02 * k, 0.0, rr=1.10)
                if vis > 0.15:
                    pts.append(PG.rot_about(q, head_c, htilt))
            if len(pts) >= 3:
                out.append(_ox(pts, ES2.HAIR_LT, 0.012 * S, widths=[0.3, 0.9, 1.0, 0.8, 0.3][:len(pts)]))
    # 6) redemoinho visto de costas
    if math.cos(yaw) < -0.3 and not hat_on:
        (wx, wy), vis = PG.hpt(head_c, hth, origin_back[0], origin_back[1], 0.0, rr=1.10)
        if vis > 0.2:
            sw = [PG.rot_about((wx + 0.05 * R * t * math.cos(t * 2.4), wy + 0.035 * R * t * math.sin(t * 2.4)), head_c, htilt) for t in [0.3 * i for i in range(9)]]
            out.append(_ox(sw, ES2.HAIR_DK, 0.007 * S))
    # contorno preto só na silhueta (linha mais grossa embaixo)
    ys = [p[1] for p in mass]; y0, y1 = min(ys), max(ys)
    out.append(_ox(mass, ES2.LINE, 0.010 * S, loop=True, widths=[0.7 + 0.6 * (p[1] - y0) / max(1e-6, y1 - y0) for p in mass]))
    if sp.get('curls') and math.cos(yaw) < 0.2:        # de costas: os cachos da nuca ficam na frente da cabeça
        out += curls_back(head_c, hth, htilt, bo, 'front')
    # topete-gancho do Elad (marca dele) continua
    if st == 'elad' and not hat_on:
        out = elad_curl(head_c, hth, htilt, bo, P) + out
    return out


def elad_curl(head_c, hth, htilt, bo, P):
    R = PG.R
    cx, cy = head_c
    a = PG.face_yaw(hth)
    sp = P.get('spike', 0.0)
    bx = -0.25 * math.sin(a)
    root = (cx + bx * R, cy - 1.05 * R)
    flick = 1 + 0.6 * sp + P.get('curl_up', 0.0)
    lag = P.get('curl_lag', 0.0)
    curl = [root, (root[0] - 0.05 * R, root[1] - 0.25 * R * flick), (root[0] + 0.15 * R, root[1] - 0.42 * R * flick),
            (root[0] + 0.48 * R, root[1] - 0.46 * R * flick), (root[0] + 0.30 * R, root[1] - 0.34 * R * flick),
            (root[0] + 0.14 * R, root[1] - 0.20 * R * flick), (root[0] + 0.22 * R, root[1] + 0.02 * R)]
    curl = [curl[0]] + [(x + lag * R * 0.55 * (root[1] - y) / (0.46 * R), y) for x, y in curl[1:]]
    curl = bo.wob([PG.rot_about(q, head_c, htilt) for q in curl], 0.6, True)
    return [_rx(curl, ES2.HAIR), _ox(curl, ES2.LINE, 0.009 * S, loop=True)]


def curls_back(head_c, hth, htilt, bo, which='back'):
    """Cachos de verdade (espiral) do Pickett, caindo até o ombro, atrás da cabeça."""
    R = PG.R
    cx, cy = head_c
    yaw = PG.face_yaw(hth)
    out = []
    cols = []
    for sd in (-1, 1):
        yk = abs(math.sin(yaw))
        for j, ph in enumerate((sd * (1.55 + 0.40 * yk), sd * (2.0 + 0.25 * yk), sd * 2.5, sd * 2.9)):   # de perfil os cachos ficam ATRÁS da orelha
            q, vis = PG.hpt(head_c, hth, ph, -0.15, 0.0, rr=1.05)
            cols.append((q, vis, sd, j))
    cols.sort(key=lambda c: c[1])                     # de trás para a frente
    for (qx, qy), vis, sd, j in cols:
        if vis < -0.75 or (which == 'back' and vis > 0.0) or (which == 'front' and vis <= 0.0):
            continue
        for k in range(4):                              # 4 cachos por coluna, descendo até o ombro
            r = (0.17 - 0.012 * k) * R
            c = (qx + sd * 0.03 * R * (k % 2), qy + (0.05 + 0.30 * k) * R)
            c = PG.rot_about(c, head_c, htilt)
            ring = bo.wob(PG.ellipse(c[0], c[1], r, r * 1.08, 22), 0.5, True)
            out += [_reg0(ring, ES2.HAIR), _out0(ring, ES2.LINE, 0.007 * S, loop=True)]
            spi = [(c[0] + r * 0.75 * (1 - t / 7) * math.cos(t * 1.25 * sd + j), c[1] + r * 0.75 * (1 - t / 7) * math.sin(t * 1.25 * sd + j)) for t in range(8)]
            out.append(_out0(spi, ES2.HAIR_DK, 0.006 * S))
            out.append(_out0([(c[0] - r * 0.55, c[1] - r * 0.35), (c[0] - r * 0.25, c[1] - r * 0.65)], ES2.HAIR_LT, 0.006 * S))
    return out


def hair_back_v3(sty, head_c, hth, htilt, bo, lw, P):
    st = P.get('style')
    if SPEC.get(st, {}).get('curls'):
        old = CC.get('hairdo'); CC['hairdo'] = 'curls_v3'
        o = _back_prev(sty, head_c, hth, htilt, bo, lw, P)
        CC['hairdo'] = old
        return curls_back(head_c, hth, htilt, bo) + o
    return _back_prev(sty, head_c, hth, htilt, bo, lw, P)


ES2._hair_cap = hair_cap_v3
ES.hair_back = hair_back_v3
