"""O JIM da estação de Slough (1894-1896): vira-lata pequeno de pelo CURTO, branco com manchas marrons, uma orelha caída e outra em pé,
arreio de couro VERMELHO com caixinha de madeira e fenda de moeda no dorso. P extra: filhote (0..1), arreio (bool), boca, etc.
(base:) O COLLIE da Escócia (1923), no traço do elenco: corpo PRETO, peito/patas/focinho BRANCOS, faixa branca na testa, focinho comprido,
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
PRETO, PRETO_SH = '#f4ece0', '#d8ccba'          # (no Jim o corpo é BRANCO; o nome ficou do collie)
BRANCO, BRANCO_SH = '#f7f2ea', '#d8cfc2'
MARROM, MARROM_SH = '#8a5634', '#6a3e22'
ARREIO, ARREIO_SH = '#c0302a', '#8e1e1a'
MADEIRA, MADEIRA_SH = '#b07a44', '#8a5a2e'
CARAMELO, CARAMELO_SH = MARROM, MARROM_SH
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


def _tubo(T, pts, wf, col, jag=0.0, u0=0.0, u1=1.0, n=26):
    """traço de pincel ao longo de uma curva (Catmull-Rom): largura wf(u) em unidades, franja de pelo de um lado, ponta redonda"""
    if len(pts) == 2:
        pts = [pts[0], ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2), pts[1]]
    P_ = [pts[0]] + list(pts) + [pts[-1]]
    S = []
    segs = len(pts) - 1
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        f = min(segs - 1e-6, u * segs); j = int(f); t = f - j
        p0, p1, p2, p3 = P_[j], P_[j + 1], P_[j + 2], P_[j + 3]
        q = [0.5 * ((2 * p1[d]) + (-p0[d] + p2[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t * t + (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * t ** 3) for d in (0, 1)]
        S.append((q[0], q[1], u))
    L, R = [], []
    for i, (x, y, u) in enumerate(S):
        a = S[max(0, i - 1)]; b = S[min(len(S) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / m, dx / m
        w = max(0.004, wf(u))
        wr = w * (1 + (jag if (i % 3 == 1 and 0 < i < len(S) - 2) else 0.0))
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * wr, y - ny * wr))
    x, y, u = S[-1]; a = S[-2]; dx, dy = x - a[0], y - a[1]; m = math.hypot(dx, dy) or 1.0
    w = max(0.004, wf(u)); cap = [(x + dx / m * w * 0.9, y + dy / m * w * 0.9)]
    poly = [T(*p) for p in L + cap + R[::-1]]
    return [sif.region(poly, col), sif.outline(poly + [poly[0]], LINHA, LW * 0.85)]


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
    fil = P.get('filhote', 0.0)
    leg_h = 0.25 * (1 - 0.12 * velho) * (1 - 0.30 * fil)          # vira-lata pequeno; filhote ainda menor
    by = leg_h + 0.15
    tilt = 0.0
    sent = pose in ('sentado', 'pata')
    if sent: tilt = 1.0
    if pose == 'deitado': by = 0.13; leg_h = 0.0
    if pose in ('trote', 'corre'):
        by += 0.03 * abs(math.sin(2 * math.pi * fase)) * (2.0 if pose == 'corre' else 1.0)
    bx = 0.0
    brx, bry = 0.27 * (1 - 0.28 * fil) * (1 + 0.10 * sq), 0.15 * (1 - 0.35 * fil) * (1 - 0.15 * sq) * (1 + resp)
    if pose == 'corre': brx *= 1.10; bry *= 0.92
    hip = (bx - brx * 0.8, by - 0.05)
    chest = (bx + brx * 0.75, by)
    if sent: hip = (-0.17 * (1 - 0.3 * fil), 0.15 * (1 - 0.3 * fil)); chest = (0.07 * (1 - 0.3 * fil), (0.38 + resp) * (1 - 0.3 * fil))          # sentado de verdade: tronco em pé, traseiro no chão
    if pose == 'deitado': hip = (bx - brx * 0.8, by); chest = (bx + brx * 0.75, by + 0.02)
    tr = P.get('triste', 0.0)
    fe = P.get('feliz', 0.0)
    # ---- rabo: escova peluda que afina, cai do quadril e a ponta branca vira pra cima
    wag = math.sin(2 * math.pi * P.get('rabo', 0.0))
    t0 = (hip[0] - 0.05, hip[1] + (0.04 if not sent else 0.0))
    if pose == 'deitado' or sent:                                    # deitado/sentado: varre o chão atrás e a ponta levanta
        sw = 0.05 * wag
        sp = [t0, (t0[0] - 0.12, max(0.05, t0[1] - 0.08)), (t0[0] - 0.26, 0.05), (t0[0] - 0.37, 0.07 + 0.5 * abs(sw)), (t0[0] - 0.43 + sw, 0.13 + sw)]
    elif tr >= 0.5:                                                  # triste: rabo entre as pernas
        sp = [t0, (t0[0] - 0.04, t0[1] - 0.10), (t0[0] + 0.01, t0[1] - 0.20), (t0[0] + 0.06, t0[1] - 0.26)]
    else:                                                            # em pé/andando: cai em curva baixa, ponta em gancho pra cima
        up = 0.6 * fe                                                # feliz: rabo mais alto
        ang = 0.30 * wag - 0.25 * up
        base_sp = [(0, 0), (-0.07, 0.05), (-0.11, 0.13), (-0.10, 0.21), (-0.06, 0.25)]          # rabo em foice, em pé
        c, s = math.cos(ang), math.sin(ang)
        sp = [(t0[0] + x * c - y * s, t0[1] + x * s + y * c) for x, y in base_sp]
        sp[-1] = (sp[-1][0] - 0.03 * wag, sp[-1][1] + 0.02 * wag)    # a ponta atrasa um pouco (overlap)
    rabo_ = _tubo(T, sp, lambda u: (0.030 - 0.020 * u) * (1 - 0.3 * fil), MARROM, jag=0.0)
    # ---- patas: osso com junta, afinando até a pata; trás com jarrete
    ph = 2 * math.pi * fase
    kf = 1.0 - 0.35 * fil                                            # filhote: patinhas finas
    amp = {'trote': 0.45, 'corre': 0.80}.get(pose, 0.0)
    def frente(px, py, a, longe):
        col = BRANCO_SH if longe else BRANCO
        lift = 0.05 * max(0.0, math.sin(a * 3.0)) if amp else 0.0
        fx = px + 0.30 * math.sin(a); fy = lift
        kn = (px + 0.15 * math.sin(a) + 0.01, (py + fy) * 0.45)
        o = _tubo(T, [(px, py), kn, (fx, fy + 0.035)], lambda u: (0.044 - 0.016 * u) * kf, col, jag=0.0)
        o += _blob(_ell(*T(fx + 0.035, fy + 0.025), 0.058 * U * kf, 0.030 * U * kf, 16), col, LW * 0.8)
        return o
    def tras(px, py, a, longe):
        col = BRANCO_SH if longe else BRANCO
        lift = 0.05 * max(0.0, math.sin(a * 3.0)) if amp else 0.0
        fx = px + 0.28 * math.sin(a) + 0.01; fy = lift
        coxa = _ell(*T(px + 0.02, py - 0.04), 0.095 * U * kf, 0.12 * U * kf, 22, rot=-0.3 * fs)
        o = [sif.region(coxa, MARROM_SH if longe else MARROM), sif.outline(coxa + [coxa[0]], LINHA, LW)]
        hock = (fx - 0.06, fy + 0.13)
        o += _tubo(T, [(px + 0.06, py - 0.14), hock, (fx, fy + 0.035)], lambda u: (0.040 - 0.012 * u) * kf, col, jag=0.0)
        o += _blob(_ell(*T(fx + 0.035, fy + 0.025), 0.058 * U * kf, 0.030 * U * kf, 16), col, LW * 0.8)
        return o
    if pose == 'deitado':
        for longe in (True, False):
            y = 0.03 if longe else 0.02
            arm = [(chest[0] - 0.02, 0.10), (chest[0] + 0.20, y + 0.04), (chest[0] + 0.38, y + 0.03)]
            out += _tubo(T, arm, lambda u: 0.045 - 0.01 * u, BRANCO_SH if longe else BRANCO, jag=0.0)
            out += _blob(_ell(*T(chest[0] + 0.42, y + 0.03), 0.065 * U, 0.032 * U, 16), BRANCO_SH if longe else BRANCO, LW * 0.8)
            if P.get('curativo') and not longe:
                m = (chest[0] + 0.28, y + 0.04)
                band = [T(m[0] - 0.05, m[1] - 0.045), T(m[0] + 0.05, m[1] - 0.045), T(m[0] + 0.05, m[1] + 0.045), T(m[0] - 0.05, m[1] + 0.045)]
                out += _blob(band, FAIXA, LW * 0.7)
    elif sent:
        # pata de trás longe + coxa sentada (a de perto vem depois do corpo)
        out += _blob(_ell(*T(hip[0] + 0.24, 0.025), 0.07 * U, 0.032 * U, 14), BRANCO_SH, LW * 0.8)
        out += frente(chest[0] + 0.02, chest[1] - 0.08, 0.0, True)
    else:
        out += tras(hip[0] + 0.02, hip[1], amp * math.sin(ph + math.pi * 1.5), True)
        out += frente(chest[0] - 0.02, chest[1] - 0.06, amp * math.sin(ph + math.pi * 0.5), True)
    out += rabo_                                                       # rabo por cima das patas de longe, atrás do corpo
    # ---- corpo: feijão preto com franja de pelo na barriga
    body = []
    n = 44
    cxb, cyb = (hip[0] + chest[0]) / 2, (hip[1] + chest[1]) / 2
    rot = math.atan2(chest[1] - hip[1], chest[0] - hip[0])
    half = math.hypot(chest[0] - hip[0], chest[1] - hip[1]) / 2
    erx, ery = (half + 0.13, bry) if not sent else (half + 0.12, 0.155)
    if pose == 'deitado': erx, ery = brx, bry
    cr, sr = math.cos(rot), math.sin(rot)
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1.0                                                          # pelo curto: contorno liso
        x, y = erx * math.cos(a) * k, ery * math.sin(a) * k
        body.append(T(cxb + x * cr - y * sr, cyb + x * sr + y * cr))
    out += [sif.region(body, PRETO)]
    sela = []                                                         # mancha marrom no dorso (sela), dentro do contorno
    for i in range(30):
        a = 2 * math.pi * i / 30
        x, y = -0.10 * erx + 0.55 * erx * math.cos(a), 0.42 * ery + 0.52 * ery * math.sin(a) * (1 + 0.12 * math.sin(3 * a))
        y = min(y, ery * 0.96 * math.sqrt(max(0.0, 1 - (x / erx) ** 2)))
        sela.append(T(cxb + x * cr - y * sr, cyb + x * sr + y * cr))
    out.append(sif.region(sela, MARROM))
    out.append(sif.outline(body + [body[0]], LINHA, LW))
    if sent:                                                          # coxa de perto + pata de trás branca à frente
        hz = _ell(*T(hip[0] + 0.05, hip[1] - 0.01), 0.15 * U, 0.13 * U, 24, rot=0.25 * fs)
        out += [sif.region(hz, MARROM), sif.outline(hz + [hz[0]], LINHA, LW)]
        out += _blob(_ell(*T(hip[0] + 0.20, 0.03), 0.075 * U, 0.035 * U, 14), BRANCO, LW * 0.8)
    if pose not in ('deitado',) and not sent:
        out += tras(hip[0] + 0.06, hip[1], amp * math.sin(ph + math.pi * 0.5), False)
    if pose != 'deitado':
        if pose == 'pata':                                          # a pata erguida pedindo o curativo
            p0 = (chest[0] + 0.02, chest[1] - 0.08); p1 = (chest[0] + 0.20, chest[1] - 0.05)
            out += _tubo(T, [p0, p1], lambda u: 0.045, BRANCO, jag=0.0)
            out += _blob(_ell(*T(p1[0] + 0.03, p1[1]), 0.05 * U, 0.035 * U, 16), BRANCO, LW * 0.8)
        else:
            out += frente(chest[0] + (0.04 if sent else 0.02), chest[1] - (0.08 if sent else 0.06), 0.0 if sent else amp * math.sin(ph + math.pi * 1.5), False)
    # ---- ARREIO de couro vermelho: cinta do peito, cinta da barriga e a caixinha de madeira com fenda no dorso
    if P.get('arreio', True) and pose != 'deitado' or (pose == 'deitado' and P.get('arreio', True)):
        def bw(u, v):                                                 # ponto do corpo (u ao longo, v pra cima) -> mundo
            x, y = u * erx, v * ery
            return (cxb + x * cr - y * sr, cyb + x * sr + y * cr)
        def cinta(u0, larg):
            pts = [bw(u0 - larg, -0.98), bw(u0 + larg, -0.98), bw(u0 + larg + 0.02, 1.0), bw(u0 - larg + 0.02, 1.0)]
            return [sif.region([T(*q) for q in pts], ARREIO), sif.outline([T(*pts[0]), T(*pts[3])], LINHA, LW * 0.6),
                    sif.outline([T(*pts[1]), T(*pts[2])], LINHA, LW * 0.6)]
        out += cinta(0.28, 0.07)                                      # cinta da barriga (atrás das patas da frente)
        # peitoral: faixa do peito que dá a volta na frente
        pc0 = [bw(0.62, 0.95), bw(0.98, 0.25), bw(0.92, -0.35), bw(0.84, -0.30), bw(0.88, 0.22), bw(0.55, 0.85)]
        out += [sif.region([T(*q) for q in pc0], ARREIO), sif.outline([T(*q) for q in pc0 + [pc0[0]]], LINHA, LW * 0.6)]
        fiv = bw(0.28, -0.55)                                         # fivela
        out += _blob(_ell(*T(*fiv), 0.022 * U, 0.022 * U, 10), '#d8b048', LW * 0.5)
        # a caixinha de madeira em cima do dorso, presa na cinta
        bx0 = bw(0.10, 0.92)
        L2, H2 = 0.17 * (1 - 0.2 * fil), 0.11 * (1 - 0.2 * fil)
        cx_, cy_ = bx0[0], bx0[1] + H2 * 0.45
        def rp(x, y):
            return T(cx_ + x * cr - y * sr, cy_ + x * sr + y * cr)
        box = [rp(-L2 / 2, -H2 / 2), rp(L2 / 2, -H2 / 2), rp(L2 / 2, H2 / 2), rp(-L2 / 2, H2 / 2)]
        out += _blob(box, MADEIRA, LW * 0.8)
        tampa = [rp(-L2 / 2, H2 / 2), rp(L2 / 2, H2 / 2), rp(L2 / 2 - 0.02, H2 / 2 + 0.03), rp(-L2 / 2 + 0.02, H2 / 2 + 0.03)]
        out += _blob(tampa, MADEIRA_SH, LW * 0.7)
        out.append(sif.outline([rp(-0.04, H2 / 2 + 0.017), rp(0.04, H2 / 2 + 0.017)], '#2a1a10', LW * 0.9))      # a FENDA da moeda
        for xx in (-L2 / 2 + 0.025, L2 / 2 - 0.025):                                                        # pregos
            out.append(sif.region(_ell(*rp(xx, 0.0), 0.008 * U, 0.008 * U, 8), '#4a3a2a'))
        out.append(sif.outline([rp(-L2 / 2 + 0.02, -0.01), rp(L2 / 2 - 0.02, -0.012)], MADEIRA_SH, LW * 0.45))   # veio da madeira
    # ---- cabeça
    neck = (chest[0] + 0.05, chest[1] + (0.04 if tilt else 0.10))
    if pose == 'deitado': neck = (chest[0] + 0.10, chest[1] + 0.08)
    if sent: neck = (chest[0] + 0.04, chest[1] + 0.06)
    hl = 0.0
    if P.get('triste', 0) > 0: hl -= 0.06 * P['triste']
    hc = (neck[0] + 0.08, neck[1] + 0.13 + hl)
    if pose == 'deitado': hc = (chest[0] + 0.02, 0.24 + hl)
    hr = 0.18 * (1 + 0.10 * fil)
    ox, oy = P.get('olhar', (0.0, 0.0))
    # orelha de trás
    ore = max(-0.5, min(1.0, P.get('orelha', 0.7) - 0.8 * P.get('triste', 0.0)))
    def orelha(dx, longe):
        if not longe:                                             # a orelha de PERTO é a CAÍDA: dobra e pende do lado da cabeça
            b0 = (hc[0] + dx - 0.02, hc[1] + 0.12)
            sw_ = 0.02 * ore
            p = [T(b0[0] - 0.06, b0[1]), T(b0[0] - 0.01, b0[1] + 0.04), T(b0[0] + 0.05, b0[1] + 0.02), T(b0[0] + 0.045 + sw_, b0[1] - 0.08),
                 T(b0[0] + 0.02 + sw_, b0[1] - 0.15), T(b0[0] - 0.02 + sw_, b0[1] - 0.16), T(b0[0] - 0.05 + sw_, b0[1] - 0.10)]
            return _blob(p, MARROM, LW * 0.8) + [sif.outline([T(b0[0] - 0.03, b0[1] - 0.01), T(b0[0] + 0.03, b0[1] + 0.01)], MARROM_SH, LW * 0.6)]
        base = (hc[0] + dx, hc[1] + 0.09)
        tip = (base[0] - 0.03 + 0.02 * ore - (0.08 if ore < 0 else 0.0), base[1] + 0.10 + 0.10 * max(ore, -0.2))
        flop = (tip[0] + 0.03, tip[1] - 0.02)                                # orelha EM PÉ: ponta só levemente dobrada
        p = [T(base[0] - 0.06, base[1]), T(*tip), T(*flop), T(base[0] + 0.05, base[1] + 0.01)]
        return _blob(p, CARAMELO_SH if longe else CARAMELO, LW * 0.8)
    out += orelha(0.02, True)

    if pose != 'deitado':
        nk = _ell(*T((chest[0] + hc[0]) / 2, (chest[1] + hc[1]) / 2 - 0.02), 0.13 * U, 0.15 * U, 24)     # pescoço: liga a cabeça ao corpo
        out += [sif.region(nk, BRANCO), sif.outline(nk[3:17], LINHA, LW)]        # pescoço branco
    head = _ell(*T(*hc), hr * U * 1.05, hr * U * 0.95, 30)
    out += [sif.region(head, PRETO)]
    olho_m = [T(hc[0] + 0.05 + 0.10 * math.cos(a) * (1 + 0.15 * math.sin(2 * a)), hc[1] + 0.06 + 0.09 * math.sin(a)) for a in [2 * math.pi * i / 22 for i in range(22)]]
    out.append(sif.region(olho_m, MARROM))                                  # mancha marrom em volta do olho
    out.append(sif.outline(head + [head[0]], LINHA, LW))
    # focinho
    mz = (hc[0] + 0.18, hc[1] - 0.07)
    muz = _ell(*T(*mz), 0.12 * U, 0.075 * U, 24)                           # focinho curto de vira-lata
    out += _blob(muz, CINZA if velho > 0.5 else BRANCO, LW * 0.9)
    out += _blob(_ell(*T(mz[0] + 0.10, mz[1] + 0.025), 0.04 * U, 0.03 * U, 14), FOCINHO, LW * 0.6)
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
    bl = max(P.get('blink', 0.0), 0.35 * tr)
    if bl > 0:
        top = [T(ec[0] + 0.055 * math.cos(a), ec[1] + 0.06 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]]
        yl = ec[1] + 0.06 - 0.12 * bl
        lid = top + [T(ec[0] - 0.055, yl), T(ec[0] + 0.055, yl)][::-1]
        out += [sif.region(lid, MARROM), sif.outline([T(ec[0] - 0.055, yl), T(ec[0] + 0.055, yl)], LINHA, LW * 0.7)]
    # sobrancelha (expressiva) — grisalha no velho
    sb = 0.04 * tr - 0.04 * P.get('feliz', 0.0)
    out.append(sif.outline([T(ec[0] - 0.05, ec[1] + 0.085 - sb), T(ec[0] + 0.05, ec[1] + 0.09 + sb)], CINZA if velho > 0.5 else '#5a4e46', LW * 0.8))
    out += orelha(-0.05, False)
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
