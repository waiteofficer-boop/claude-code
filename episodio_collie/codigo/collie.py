"""O COLLIE da Escócia (1923), no traço do elenco: corpo PRETO, peito/patas/focinho BRANCOS, faixa branca na testa, focinho comprido,
orelha pontuda com a ponta dobrada, rabo longo e peludo com ponta branca. Derivado do Jack (mesmos parâmetros P).
(antes:) terrier de Woolwich: corpo branco com manchas caramelo, orelha dobrada,
focinho preto, olhão. De perfil olhando para a DIREITA quando th>0 (th<0: esquerda); th ~0 de frente (3/4 leve).
  P: th (±), pose ('em_pe' | 'sentado' | 'deitado' | 'trote' | 'corre' | 'pata'), fase (0..1 ciclo das patas),
     rabo (fase do abano), orelha (-1 baixa .. 1 em pé), boca (0..1), lingua (bool), olhar (x, y), blink (0..1),
     velho (0..1: focinho e sobrancelha grisalhos, corpo mais baixo), curativo (bool: faixa na pata da frente),
     triste (0..1), feliz (0..1), sq (squash), hy (pulo, em U), resp (fase da respiração)"""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import sif

U = 260.0
CX, GVR = 540.0, 1300.0
LINHA = '#1c1514'; LW = 6.0
PRETO, PRETO_SH = '#2e2a2a', '#1c1919'
BRANCO, BRANCO_SH = '#f7f2ea', '#d8cfc2'
CARAMELO, CARAMELO_SH = PRETO, PRETO_SH          # (no collie as 'manchas' são o próprio preto)
FOCINHO = '#2a2220'
LINGUA = '#ee6b78'
CINZA = '#b8b8bc'
FAIXA, FAIXA_SH = '#fbfbf6', '#d6d6d0'


def _ell(cx, cy, rx, ry, n=36, a0=0.0, a1=2 * math.pi, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    full = a1 - a0 >= 6.28
    pts = []
    for i in range(n + (0 if full else 1)):
        a = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return pts


def _blob(p, col, w=LW):
    return [sif.region(p, col), sif.outline(p + [p[0]], LINHA, w)]


def draw(P):
    th = P.get('th', 90.0)
    fs = 1 if th >= 0 else -1
    prof = min(1.0, abs(math.sin(math.radians(th))))
    pose = P.get('pose', 'em_pe')
    fase = P.get('fase', 0.0)
    velho = P.get('velho', 0.0)
    sq = P.get('sq', 0.0)
    resp = 0.012 * math.sin(2 * math.pi * P.get('resp', 0.0))
    hy = P.get('hy', 0.0)
    T = lambda X, Y: (CX + X * U * fs, GVR - (Y + hy) * U)
    out = []
    # ---- medidas por pose
    leg_h = 0.32 * (1 - 0.12 * velho)                          # collie: pernas compridas
    by = leg_h + 0.15
    tilt = 0.0
    if pose == 'sentado': tilt = 1.25
    if pose == 'pata': tilt = 1.2
    if pose == 'deitado': by = 0.13; leg_h = 0.0
    if pose in ('sentado', 'pata'): by = 0.24
    if pose in ('trote', 'corre'):
        by += 0.03 * abs(math.sin(2 * math.pi * fase)) * (2.0 if pose == 'corre' else 1.0)
    bx = 0.0
    brx, bry = 0.31 * (1 + 0.10 * sq), 0.17 * (1 - 0.15 * sq) * (1 + resp)
    if pose == 'corre': brx *= 1.10; bry *= 0.92
    # o corpo inclina (sentado: traseiro no chão, peito alto)
    hip = (bx - brx * 0.8, by - 0.05 - (0.20 if tilt else 0.0))
    chest = (bx + brx * 0.75, by + (0.18 if tilt else 0.0))
    if pose == 'deitado': hip = (bx - brx * 0.8, by); chest = (bx + brx * 0.75, by + 0.02)
    # ---- rabo (abana)
    wag = math.sin(2 * math.pi * P.get('rabo', 0.0))
    ta = math.radians(55 + 35 * wag) if P.get('triste', 0) < 0.5 else math.radians(-10 + 10 * wag)
    t0 = (hip[0] - 0.08, hip[1] + 0.06)
    sent = pose in ('sentado', 'pata', 'deitado')
    sw = 0.10 * wag if P.get('triste', 0) < 0.5 else 0.03 * wag            # o rabo abana em arco
    if sent:                                                                # sentado/deitado: rabo no chão, encostado
        pts_ = [t0, (t0[0] - 0.14, max(0.03, t0[1] - 0.10)), (t0[0] - 0.30, 0.04), (t0[0] - 0.40 + sw, 0.07 + abs(sw))]
    elif P.get('triste', 0) >= 0.5:                                         # triste: rabo entre as pernas
        pts_ = [t0, (t0[0] - 0.05, t0[1] - 0.12), (t0[0] + 0.02, t0[1] - 0.24), (t0[0] + 0.06, t0[1] - 0.28)]
    else:                                                                   # em pé/andando: cai em curva e a ponta vira pra cima
        pts_ = [t0, (t0[0] - 0.10 - 0.5 * sw, t0[1] - 0.10), (t0[0] - 0.18 - sw, t0[1] - 0.24), (t0[0] - 0.24 - 1.4 * sw, t0[1] - 0.26 + 0.06)]
    out.append(sif.outline([T(*q) for q in pts_], LINHA, 46))
    out.append(sif.outline([T(*q) for q in pts_], PRETO, 36))
    out.append(sif.outline([T(*q) for q in pts_[2:]], BRANCO, 34))         # ponta branca
    # ---- patas
    def pata(px, py_top, ang, longe, frente):
        L = leg_h
        if L <= 0: return []
        x1 = px + L * math.sin(ang); y1 = py_top - L * math.cos(ang)
        x1 = px + L * 0.95 * math.sin(ang); y1 = max(0.0, py_top - L)
        if py_top - L < 0: y1 = 0.0
        col = BRANCO_SH if longe else BRANCO
        o = [sif.outline([T(px, py_top), T(x1, y1 + 0.03)], LINHA, 48), sif.outline([T(px, py_top), T(x1, y1 + 0.03)], col, 36)]
        foot = _ell(*T(x1 + 0.03, y1 + 0.03), 0.075 * U, 0.04 * U, 16)
        o += _blob(foot, col, LW * 0.8)
        if frente and P.get('curativo') and not longe:
            mid = ((px + x1) / 2, (py_top + y1) / 2)
            band = [T(mid[0] - 0.055, mid[1] + 0.05), T(mid[0] + 0.055, mid[1] + 0.05), T(mid[0] + 0.055, mid[1] - 0.05), T(mid[0] - 0.055, mid[1] - 0.05)]
            o += _blob(band, FAIXA, LW * 0.7)
            for k in (-0.025, 0.0, 0.025):
                o.append(sif.outline([T(mid[0] - 0.055, mid[1] + k), T(mid[0] + 0.055, mid[1] + k + 0.012)], FAIXA_SH, 3))
        return o
    ph = 2 * math.pi * fase
    amp = {'trote': 0.45, 'corre': 0.80}.get(pose, 0.0)
    legs = []
    if pose == 'deitado':
        # patas da frente esticadas no chão, com o curativo
        for longe in (True, False):
            y = 0.03 if longe else 0.02
            arm = [T(chest[0] - 0.02, 0.10), T(chest[0] + 0.40, y)]
            out += [sif.outline(arm, LINHA, 48), sif.outline(arm, BRANCO_SH if longe else BRANCO, 36)]
            out += _blob(_ell(*T(chest[0] + 0.44, y + 0.02), 0.075 * U, 0.04 * U, 16), BRANCO_SH if longe else BRANCO, LW * 0.8)
            if P.get('curativo') and not longe:
                m = (chest[0] + 0.30, y + 0.04)
                band = [T(m[0] - 0.05, m[1] - 0.045), T(m[0] + 0.05, m[1] - 0.045), T(m[0] + 0.05, m[1] + 0.045), T(m[0] - 0.05, m[1] + 0.045)]
                out += _blob(band, FAIXA, LW * 0.7)
    else:
        fr_raise = pose == 'pata'
        for longe, off in ((True, 0.5), (False, 0.0)):
            a_f = amp * math.sin(ph + math.pi * off)
            a_b = amp * math.sin(ph + math.pi * (off + 1))
            legs.append(('b', longe, a_b)); legs.append(('f', longe, a_f))
        for kind, longe, a in legs:
            if kind == 'b':
                if pose in ('sentado', 'pata'):
                    out += _blob(_ell(*T(hip[0] + 0.10, 0.11), 0.14 * U, 0.11 * U, 20), BRANCO_SH if longe else BRANCO)   # coxa sentada
                    out += _blob(_ell(*T(hip[0] + 0.22, 0.03), 0.08 * U, 0.04 * U, 14), BRANCO_SH if longe else BRANCO, LW * 0.8)
                else:
                    out += pata(hip[0] + 0.02, hip[1], a, longe, False)
            else:
                if fr_raise and not longe:                     # a pata erguida pedindo o curativo
                    p0 = (chest[0] + 0.02, chest[1] - 0.05); p1 = (chest[0] + 0.20, chest[1] - 0.02)
                    out += [sif.outline([T(*p0), T(*p1)], LINHA, 48), sif.outline([T(*p0), T(*p1)], BRANCO, 36)]
                    out += _blob(_ell(*T(p1[0] + 0.03, p1[1]), 0.05 * U, 0.035 * U, 16), BRANCO, LW * 0.8)
                else:
                    out += pata(chest[0] - 0.02, chest[1] - 0.06, a, longe, True)
    # ---- corpo
    body = []
    n = 40
    for i in range(n):
        a = 2 * math.pi * i / n
        x = bx + brx * math.cos(a); y = by + bry * math.sin(a)
        if tilt: y += tilt * 0.35 * (x - bx)                 # sentado: o corpo inclina para cima na frente
        body.append(T(x, y))
    out += [sif.region(body, PRETO)]
    out.append(sif.region([(x, y + 0.03 * U) for x, y in body[22:38]], PRETO_SH))
    rx_, ry_ = chest[0] + 0.02, chest[1] - 0.02                        # peito branco felpudo (juba do collie)
    ruff = [T(rx_ + 0.18 * math.cos(a) * (1 + 0.10 * (k % 2)), ry_ + 0.21 * math.sin(a) * (1 + 0.14 * (k % 2))) for k, a in enumerate([2 * math.pi * i / 26 for i in range(26)])]
    out.append(sif.region(ruff, BRANCO))
    out.append(sif.outline(body + [body[0]], LINHA, LW))
    # ---- cabeça
    neck = (chest[0] + 0.05, chest[1] + (0.04 if tilt else 0.10))
    if pose == 'deitado': neck = (chest[0] + 0.10, chest[1] + 0.08)
    hl = 0.0
    if P.get('triste', 0) > 0: hl -= 0.06 * P['triste']
    hc = (neck[0] + 0.08, neck[1] + 0.13 + hl)
    if pose == 'deitado': hc = (chest[0] + 0.02, 0.24 + hl)
    hr = 0.20
    ox, oy = P.get('olhar', (0.0, 0.0))
    # orelha de trás
    ore = max(-0.5, min(1.0, P.get('orelha', 0.7) - 0.8 * P.get('triste', 0.0)))
    def orelha(dx, longe):
        base = (hc[0] + dx, hc[1] + 0.09)
        tip = (base[0] - 0.03 + 0.02 * ore - (0.08 if ore < 0 else 0.0), base[1] + 0.10 + 0.10 * max(ore, -0.2))
        flop = (tip[0] + 0.07, tip[1] - 0.04 - 0.03 * (1 - ore))           # ponta dobrada pra frente
        p = [T(base[0] - 0.06, base[1]), T(*tip), T(*flop), T(base[0] + 0.05, base[1] + 0.01)]
        return _blob(p, CARAMELO_SH if longe else CARAMELO, LW * 0.8)
    out += orelha(0.02, True)
    if ore < 0.0: out += orelha(-0.05, False)                  # orelha caída: fica atrás da cabeça
    if pose != 'deitado':
        nk = _ell(*T((chest[0] + hc[0]) / 2, (chest[1] + hc[1]) / 2 - 0.02), 0.13 * U, 0.15 * U, 24)     # pescoço: liga a cabeça ao corpo
        out += [sif.region(nk, BRANCO), sif.outline(nk[3:17], LINHA, LW)]        # pescoço branco (colar do collie)
    head = _ell(*T(*hc), hr * U * 1.05, hr * U * 0.95, 30)
    out += [sif.region(head, PRETO)]
    blaze = [T(hc[0] + 0.12 + 0.10 * math.cos(a), hc[1] + 0.02 + 0.06 * math.sin(a) - 0.04 * math.cos(a)) for a in [2 * math.pi * i / 20 for i in range(20)]]   # faixa branca: testa -> focinho
    out.append(sif.region(blaze, BRANCO))                                   # faixa branca na testa
    out.append(sif.outline(head + [head[0]], LINHA, LW))
    # focinho
    mz = (hc[0] + 0.23, hc[1] - 0.06)
    muz = _ell(*T(*mz), 0.17 * U, 0.08 * U, 24)                            # focinho comprido
    out += _blob(muz, CINZA if velho > 0.5 else BRANCO, LW * 0.9)
    out += _blob(_ell(*T(mz[0] + 0.14, mz[1] + 0.02), 0.04 * U, 0.03 * U, 14), FOCINHO, LW * 0.6)
    bo = P.get('boca', 0.0)
    if bo > 0 or P.get('lingua'):
        m = [T(mz[0] - 0.04, mz[1] - 0.03), T(mz[0] + 0.07, mz[1] - 0.03), T(mz[0] + 0.03, mz[1] - 0.03 - 0.07 * max(bo, 0.4))]
        out += _blob(m, '#5a1a1a', LW * 0.6)
        if P.get('lingua'):
            lg = _ell(*T(mz[0] + 0.02, mz[1] - 0.09 - 0.03 * bo), 0.035 * U, 0.05 * U, 14)
            out += _blob(lg, LINGUA, LW * 0.6)
    else:
        out.append(sif.outline([T(mz[0] - 0.02, mz[1] - 0.035), T(mz[0] + 0.03, mz[1] - 0.05), T(mz[0] + 0.07, mz[1] - 0.03)], LINHA, LW * 0.6))
    # olho (olhão)
    ec = (hc[0] + 0.06, hc[1] + 0.04)
    er = 0.075 * U
    e = _ell(*T(*ec), er, er * 1.1, 20)
    out += _blob(e, '#ffffff', LW * 0.7)
    pc = T(ec[0] + 0.012 + 0.015 * ox, ec[1] - 0.004 + 0.015 * oy)
    pr = er * (0.62 if P.get('feliz', 0) < 0.5 else 0.70)
    out.append(sif.region(_ell(pc[0], pc[1], pr * 0.8, pr * 0.9, 16), '#2a1a12'))
    out.append(sif.region(_ell(pc[0] + er * 0.2 * fs, pc[1] - er * 0.25, er * 0.18, er * 0.18, 10), '#ffffff'))
    tr = P.get('triste', 0.0)
    bl = max(P.get('blink', 0.0), 0.35 * tr)
    if bl > 0:
        top = [T(ec[0] + 0.055 * math.cos(a), ec[1] + 0.06 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]]
        yl = ec[1] + 0.06 - 0.12 * bl
        lid = top + [T(ec[0] - 0.055, yl), T(ec[0] + 0.055, yl)][::-1]
        out += [sif.region(lid, BRANCO), sif.outline([T(ec[0] - 0.055, yl), T(ec[0] + 0.055, yl)], LINHA, LW * 0.7)]
    # sobrancelha (expressiva) — grisalha no velho
    sb = 0.04 * tr - 0.04 * P.get('feliz', 0.0)
    out.append(sif.outline([T(ec[0] - 0.05, ec[1] + 0.085 - sb), T(ec[0] + 0.05, ec[1] + 0.09 + sb)], CINZA if velho > 0.5 else '#5a4e46', LW * 0.8))
    if ore >= 0.0: out += orelha(-0.05, False)
    if velho > 0.5:                                       # pelos grisalhos no queixo
        for k in range(3):
            out.append(sif.outline([T(mz[0] - 0.02 + 0.03 * k, mz[1] - 0.07), T(mz[0] - 0.03 + 0.03 * k, mz[1] - 0.11)], CINZA, 3))
    if P.get('feliz', 0) > 0.5:                           # coraçãozinho
        hx, hy_ = T(hc[0] + 0.05, hc[1] + 0.34)
        hrt = [(hx + 14 * 16 * math.sin(t) ** 3 / 16, hy_ - 14 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [2 * math.pi * i / 30 for i in range(30)]]
        out += _blob(hrt, '#e8404a', LW * 0.6)
    if pose == 'deitado' and tr > 0.3:                    # tremendo de frio/dor: risquinhos
        for k in range(3):
            x0 = bx - 0.25 + 0.2 * k
            out.append(sif.outline([T(x0, by + 0.20), T(x0 + 0.02, by + 0.25), T(x0 - 0.01, by + 0.29)], LINHA, 3))
    return out
