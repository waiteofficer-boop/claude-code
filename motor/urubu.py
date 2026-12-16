"""O URUBU da Chuva de Carne (Kentucky, 1876): urubu-de-cabeça-vermelha (turkey vulture), no traço do elenco
(contorno grosso, 2 tons, olhão). Corpo escuro em ovo, gola de penas, cabeça careca vermelha, bico de marfim curvo,
asa com as penas de voo prateadas por baixo e os "dedos" na ponta.

  th = 0 de frente, 90 = perfil olhando para a DIREITA, -90 = para a esquerda, 180 = de costas.
  P: th, voo (0 = pousado, 1 = voando), asa (-1..1 batida), enjoo (0..1), vomito (0..1), culpado (bool), olhao (0..1),
     blink (0..1), look (x, y), asa_boca (bool: a ponta da asa tapa o bico), sq (squash), x, y (deslocamento na tela), esc (escala)
"""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import sif

U = 300.0
CX, GVR = 540.0, 1300.0
LINHA = '#1c1514'
LW = 6.0
PENA, PENA_SH, PENA_LT = '#3a2c2a', '#241a19', '#5a4642'
PRATA, PRATA_SH = '#b9b4ae', '#8f8a84'
CABECA, CABECA_SH = '#d8443a', '#b02e28'
VERDE = '#93c25a'
BICO, BICO_SH = '#f1e6cf', '#cbbd9e'
PERNA = '#e2b0a0'
VOMITO, VOMITO_SH = '#c9a35e', '#9c7a3c'
CARNE = '#c8485a'


def _ell(cx, cy, rx, ry, n=40, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(2 * math.pi * i / n) * c - ry * math.sin(2 * math.pi * i / n) * s,
             cy + rx * math.cos(2 * math.pi * i / n) * s + ry * math.sin(2 * math.pi * i / n) * c) for i in range(n)]


def _reg(p, c):
    return sif.region(p, c)


def _out(p, w=LW, c=LINHA, loop=False):
    return sif.outline(p, c, w, loop=loop)


def _blob(p, c, w=LW):
    return [_reg(p, c), _out(p, w, loop=True)]


def draw(P):
    th = math.radians(P.get('th', 90.0))
    sn, cs = math.sin(th), math.cos(th)
    fs = 1 if sn >= 0 else -1                     # para onde o bico aponta na tela
    prof = abs(sn)
    esc = P.get('esc', 1.0)
    u = U * esc
    ox, oy = CX + P.get('x', 0.0), GVR + P.get('y', 0.0)
    voo = P.get('voo', 0.0)
    sq = P.get('sq', 0.0)
    sy_, sx_ = 1.0 - 0.22 * sq, 1.0 + 0.16 * sq
    T = lambda X, Y: (ox + X * u * sx_, oy - Y * u * sy_)       # X: direita da tela, Y: para cima
    back = cs < -0.3
    out = []

    # ---------------------------------------------------------------- medidas do corpo (perfil = corcunda, horizontal)
    bx = 0.0
    by = 0.46 if voo < 0.5 else 0.95
    brx = 0.34 * prof + 0.30 * (1 - prof)          # meia largura na tela
    bry = 0.28 * prof + 0.33 * (1 - prof)
    tilt = -0.35 * fs * prof * (1 - voo)          # de perfil o corpo inclina: peito alto, rabo baixo
    neck = (bx + fs * 0.26 * prof, by + 0.22 + 0.08 * (1 - prof))
    hc = (neck[0] + fs * 0.10 * prof, neck[1] + 0.16)
    if P.get('enjoo', 0) > 0:                     # enjoado: cabeça afunda no ombro e treme
        hc = (hc[0] - fs * 0.03 * P['enjoo'], hc[1] - 0.05 * P['enjoo'])

    # ---------------------------------------------------------------- asa (do fundo)
    flap = P.get('asa', 0.0)

    def asa_aberta(sd, longe):
        # da base do ombro até a ponta, com 5 "dedos" e o bordo de fuga prateado
        sh = (bx + sd * 0.10 * (1 - prof) - fs * 0.02 * prof, by + 0.10)
        span = 1.10 * (0.55 + 0.45 * (1 - prof if sd else 1))
        ang = math.radians(18 + 40 * flap)        # V (diedro) que sobe e desce
        dx = sd * math.cos(ang) * span if prof < 0.7 else (sd * 0.25 * span)
        dy = math.sin(ang) * span * (0.8 if prof < 0.7 else 1.2)
        tip = (sh[0] + dx, sh[1] + dy)
        if prof >= 0.7:                           # de perfil: as duas asas para cima/baixo, a do fundo menor
            tip = (sh[0] - fs * 0.35 * span, sh[1] + (0.95 if sd > 0 else 0.75) * span * math.sin(math.radians(20 + 55 * flap)))
        nx, ny = -(tip[1] - sh[1]), (tip[0] - sh[0]); nl = math.hypot(nx, ny) or 1; nx, ny = nx / nl, ny / nl
        if ny > 0: nx, ny = -nx, -ny              # normal para baixo = bordo de fuga
        Lw = math.hypot(tip[0] - sh[0], tip[1] - sh[1])
        def Q(f, d):                               # f = 0 na ponta, 1 no ombro; d = para o bordo de fuga
            return (tip[0] + (sh[0] - tip[0]) * f + nx * d, tip[1] + (sh[1] - tip[1]) * f + ny * d)
        lead = [Q(1.0, -0.02), Q(0.70, -0.05), Q(0.35, -0.04), Q(0.0, 0.0)]
        trail = [Q(0.0, 0.0)]
        for i in range(5):                         # 5 "dedos" na ponta (primárias abertas)
            f0 = 0.02 + i * 0.075
            trail += [Q(f0 - 0.03, 0.07 + 0.05 * i), Q(f0 + 0.02, 0.05 + 0.05 * i)]
        trail += [Q(0.45, 0.30), Q(0.75, 0.30), Q(1.0, 0.18)]
        poly = [T(*p) for p in lead + trail[1:]]
        silver = [T(*p) for p in [Q(0.40, 0.20), Q(0.75, 0.20), Q(1.0, 0.12), Q(1.0, 0.18), Q(0.75, 0.30), Q(0.45, 0.30)]]
        o = [_reg(poly, PENA_SH if longe else PENA)]
        o.append(_reg(silver, PRATA_SH if longe else PRATA))
        o.append(_out(poly + [poly[0]], LW))
        return o

    def asa_fechada(longe):
        # asa dobrada sobre o lado do corpo: comprida, ponta passa do rabo
        if prof < 0.35 and not back:
            return []
        a0 = (bx + fs * 0.12 * prof, by + 0.12)
        tip = (bx - fs * 0.48 * prof, by - 0.20)
        mid = (bx - fs * 0.10 * prof, by - 0.10)
        poly = [a0, (a0[0] - fs * 0.10, a0[1] + 0.06), (mid[0] - fs * 0.20, mid[1] + 0.10), tip,
                (mid[0] - fs * 0.05, mid[1] - 0.12), (a0[0] + fs * 0.06, a0[1] - 0.10)]
        if back:
            poly = [(bx - 0.22, by + 0.14), (bx + 0.22, by + 0.14), (bx + 0.20, by - 0.30), (bx, by - 0.44), (bx - 0.20, by - 0.30)]
        pp = [T(*p) for p in poly]
        o = [_reg(pp, PENA_SH if longe else PENA_LT)]
        feather = [T(*p) for p in poly[2:5]]
        o.append(_reg(feather + [T(*mid)], PRATA_SH))
        for j in range(3):                         # penas marcadas
            f = 0.35 + 0.2 * j
            q0 = (a0[0] + (tip[0] - a0[0]) * f, a0[1] + (tip[1] - a0[1]) * f)
            o.append(_out([T(q0[0], q0[1] + 0.06), T(q0[0] - fs * 0.10, q0[1] - 0.04)], LW * 0.5, PENA_SH))
        o.append(_out(pp + [pp[0]], LW))
        return o

    if voo > 0.5:
        out += asa_aberta(-1 if fs > 0 else 1, True)

    # ---------------------------------------------------------------- rabo
    tl = [T(bx - fs * 0.24 * prof, by - 0.06), T(bx - fs * 0.52 * prof - 0.0, by - 0.20 - 0.10 * (1 - prof)),
          T(bx - fs * 0.46 * prof, by - 0.28 - 0.10 * (1 - prof)), T(bx - fs * 0.20 * prof, by - 0.16)]
    if prof < 0.4:
        tl = [T(bx - 0.10, by - 0.15), T(bx - 0.14, by - 0.46), T(bx, by - 0.50), T(bx + 0.14, by - 0.46), T(bx + 0.10, by - 0.15)]
    out += _blob(tl, PENA_SH)

    # ---------------------------------------------------------------- pernas e pés (pousado)
    if voo < 0.5:
        for sd, longe in ((-1, True), (1, False)):
            x0 = bx + sd * 0.09 * (1 - prof) + sd * 0.03 * prof
            hip = T(x0, by - 0.18)
            ft = T(x0 + fs * 0.02 * prof, 0.0)
            out.append(_out([hip, ft], 15 * esc, LINHA))
            out.append(_out([hip, ft], 9 * esc, PERNA if not longe else '#c8988a'))
            for a in (-0.7, 0.0, 0.7):             # 3 dedos para a frente
                d = (math.sin(a) * (1 - prof) + fs * math.cos(a) * prof * 0.9, 0)
                tp = (ft[0] + d[0] * 0.08 * u + (fs * 0.02 * u if prof > 0.5 else 0), ft[1] + 2)
                out.append(_out([ft, tp], 9 * esc, LINHA))
                out.append(_out([ft, tp], 5 * esc, PERNA))
    else:                                           # voando: pés recolhidos atrás
        p0 = T(bx - fs * 0.20 * prof, by - 0.18)
        out.append(_out([p0, (p0[0] - fs * 0.06 * u, p0[1] + 0.02 * u)], 10 * esc, PERNA))

    # ---------------------------------------------------------------- corpo
    body = _ell(*T(bx, by), brx * u * sx_, bry * u * sy_, 44, tilt)
    out += [_reg(body, PENA)]
    out.append(_reg([(x - 0.06 * u * fs * prof - 0.03 * u * (1 - prof), y + 0.05 * u) for x, y in body], PENA_SH))
    out.append(_reg(_ell(*T(bx + fs * 0.06 * prof, by + 0.06), brx * u * 0.70, bry * u * 0.55, 30, tilt), PENA))
    out.append(_out(body + [body[0]], LW))
    if voo > 0.5:
        out += asa_aberta(1 if fs > 0 else -1, False)
    else:
        out += asa_fechada(False)

    # ---------------------------------------------------------------- gola de penas (escamas em volta do pescoço)
    gc = T(neck[0], neck[1] - 0.02)
    gr = 0.17 * u
    gola = []
    n = 14
    for i in range(n + 1):
        a = math.pi * (0.05 + 0.90 * i / n)
        r = gr * (1.0 + 0.16 * (i % 2))
        gola.append((gc[0] + r * math.cos(a) * (1.25 if prof < 0.5 else 1.0), gc[1] + r * 0.70 * math.sin(a) - 0.02 * u))
    gola = [(gc[0] - gr * 1.2, gc[1] - 0.04 * u)] + gola + [(gc[0] + gr * 1.2, gc[1] - 0.04 * u)]
    out += _blob(gola, PENA_LT)

    # ---------------------------------------------------------------- cabeça careca vermelha + bico
    enj = P.get('enjoo', 0.0)
    if back:
        hh = _ell(*T(*hc), 0.165 * u, 0.15 * u, 30)
        out += _blob(hh, CABECA)
        return out
    hr = 0.165 * u
    hx, hy = T(*hc)
    head = _ell(hx, hy, hr * (1 + 0.12 * enj), hr * 0.92, 32)
    out.append(_reg(head, CABECA))
    out.append(_reg([(x - 0.02 * u * fs, y + 0.02 * u) for x, y in head[len(head) // 2:]], CABECA_SH))
    if enj > 0:
        out.append(sif.region(head, VERDE, amount=min(1.0, 0.85 * enj)))
    out.append(_out(head + [head[0]], LW, loop=False))
    # bico: gancho de marfim (de frente: curto, centrado)
    bl = 0.21 * prof + 0.07 * (1 - prof)
    b0 = (hx + fs * hr * 0.78 * prof, hy + 0.025 * u)
    if P.get('asa_boca'):
        pass
    beak = [(b0[0], b0[1] - 0.045 * u), (b0[0] + fs * bl * 0.75 * u, b0[1] - 0.040 * u), (b0[0] + fs * bl * u, b0[1] + 0.005 * u),
            (b0[0] + fs * bl * 0.92 * u, b0[1] + 0.055 * u), (b0[0] + fs * bl * 0.80 * u, b0[1] + 0.025 * u), (b0[0], b0[1] + 0.035 * u)]
    if prof < 0.4:
        beak = [(hx - 0.045 * u, hy + 0.04 * u), (hx + 0.045 * u, hy + 0.04 * u), (hx + 0.02 * u, hy + 0.14 * u), (hx, hy + 0.17 * u), (hx - 0.02 * u, hy + 0.14 * u)]
    puff = 1.0 + 0.35 * enj                        # bochecha estufada de enjoo: o bico incha
    if enj > 0 and prof >= 0.4:
        beak = [(x, b0[1] + (y - b0[1]) * puff) for x, y in beak]
    vom = P.get('vomito', 0.0)
    if vom > 0 and prof >= 0.4:                    # boca aberta: o bico de baixo desce
        beak[4] = (beak[4][0], beak[4][1] + 0.06 * u * vom); beak[5] = (beak[5][0], beak[5][1] + 0.05 * u * vom)
    out += _blob(beak, BICO)
    if prof >= 0.4:
        out.append(_reg(_ell(b0[0] + fs * bl * 0.38 * u, b0[1] - 0.015 * u, 0.014 * u, 0.008 * u, 12), '#5a2a22'))     # narina
    # olho (de perfil 1, de frente 2): olhão branco com pupila; enjoo = espiral e pálpebra pesada
    look = P.get('look', (0.0, 0.0))
    olh = 1.0 + 0.6 * P.get('olhao', 0.0)
    eyes = [(hx + fs * hr * 0.15 * prof, hy - 0.045 * u)] if prof >= 0.5 else [(hx - 0.068 * u + fs * 0.03 * u * prof, hy - 0.04 * u), (hx + 0.068 * u + fs * 0.03 * u * prof, hy - 0.04 * u)]
    er = 0.072 * u * olh * (1.0 if prof >= 0.5 else 0.85)
    for ex, ey in eyes:
        e = _ell(ex, ey, er, er * 1.08, 24)
        out += _blob(e, '#ffffff', LW * 0.8)
        if P.get('culpado'):                       # olhando para a câmera, de lado, culpado
            px, py = ex - fs * er * 0.10 + er * 0.30 * look[0], ey + er * 0.05
        else:
            px, py = ex + fs * er * 0.30 * prof + er * 0.35 * look[0], ey + er * 0.35 * look[1]
        if enj > 0.5:                               # espiral de tontura
            sp = [(ex + er * 0.7 * (t / 12.0) * math.cos(t), ey + er * 0.7 * (t / 12.0) * math.sin(t)) for t in [i * 0.5 for i in range(25)]]
            out.append(_out(sp, LW * 0.5, '#3a7a2a'))
        else:
            out.append(_reg(_ell(px, py, er * 0.42, er * 0.46, 16), LINHA))
            out.append(_reg(_ell(px + er * 0.12, py - er * 0.16, er * 0.12, er * 0.12, 10), '#ffffff'))
        bl_ = max(P.get('blink', 0.0), 0.45 * enj, 0.30 if P.get('culpado') else 0.0)
        if bl_ > 0:                                  # pálpebra vermelha descendo
            top = [(ex + er * 1.05 * math.cos(a), ey - er * 1.1 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]
            yl = ey - er * 1.1 + 2.2 * er * bl_
            lid = top + [(ex - er * 1.05, yl), (ex + er * 1.05, yl)][::-1]
            out += [_reg(lid, CABECA_SH), _out([(ex - er * 1.05, yl), (ex + er * 1.05, yl)], LW * 0.7)]
    if P.get('culpado'):                           # sobrancelha de "fui eu?" + gota de suor
        for ex, ey in eyes:
            out.append(_out([(ex - er * 0.9, ey - er * 1.25), (ex + er * 0.8, ey - er * 1.55)], LW * 0.9))
        sx, sy = hx - fs * hr * 0.9, hy - hr * 0.6
        drop = [(sx, sy - 0.04 * u)] + [(sx + 0.022 * u * math.cos(a), sy + 0.022 * u * math.sin(a)) for a in [math.pi * i / 8 for i in range(9)]]
        out += _blob(drop, '#bfe6ff', LW * 0.6)
    if enj > 0.2:                                  # linhas de enjoo saindo da cabeça
        for j in range(3):
            a = math.radians(200 + 40 * j) if fs > 0 else math.radians(-20 - 40 * j)
            p0 = (hx + hr * 1.25 * math.cos(a), hy + hr * 1.25 * math.sin(a))
            wave = [(p0[0] + 0.012 * u * math.sin(i * 1.6), p0[1] - i * 0.012 * u) for i in range(6)]
            out.append(_out(wave, LW * 0.5, '#3a7a2a'))
    # ---------------------------------------------------------------- vômito em jato (cartum: arco de pasta com pedaços)
    if vom > 0:
        tip = beak[3] if prof >= 0.4 else beak[3]
        L = 0.62 * u * vom
        arc = [(tip[0] + fs * L * 0.35 * (t ** 0.8), tip[1] + L * (t ** 1.6)) for t in [i / 10 for i in range(11)]]
        w = [0.040 * u * (0.7 + 1.6 * t) for t in [i / 10 for i in range(11)]]
        left = [(x - ww, y) for (x, y), ww in zip(arc, w)]; right = [(x + ww, y) for (x, y), ww in zip(arc, w)]
        jet = left + right[::-1]
        out += _blob(jet, VOMITO, LW * 0.8)
        for i, t in enumerate((0.35, 0.6, 0.85)):
            x, y = arc[int(t * 10)]
            out += _blob(_ell(x + (i - 1) * 0.03 * u, y, 0.035 * u, 0.026 * u, 12), CARNE, LW * 0.5)
    # ---------------------------------------------------------------- asa tapando o bico (enjoado, "segura!")
    if P.get('asa_boca'):
        wx, wy = beak[2][0] + fs * 0.01 * u, beak[2][1] + 0.01 * u
        hand = [(wx - fs * 0.16 * u, wy + 0.22 * u), (wx - fs * 0.05 * u, wy - 0.06 * u)]
        fingers = []
        for j in range(4):
            a = math.radians(-60 + 25 * j)
            fingers.append((wx + fs * 0.05 * u * math.cos(a), wy + 0.05 * u * math.sin(a)))
        poly = [(wx - fs * 0.20 * u, wy + 0.30 * u), (wx - fs * 0.10 * u, wy + 0.02 * u)] + fingers + [(wx - fs * 0.02 * u, wy + 0.10 * u), (wx - fs * 0.12 * u, wy + 0.32 * u)]
        out += _blob(poly, PENA_LT)
        for j in range(3):
            q = fingers[j]
            out.append(_out([q, (q[0] - fs * 0.04 * u, q[1] + 0.03 * u)], LW * 0.5, PRATA_SH))
    return out
