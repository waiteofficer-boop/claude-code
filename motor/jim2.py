"""JIM (Station Jim, Slough 1894-1896) — redesenho da prova 2: construção por MASSAS em 3D, desenhada em traço 2D.
Peito grande e fundo, cintura afinando, quadril menor, pescoço; patas com cotovelo, pulso e patinha com dedos (frente),
coxa grossa, joelho e jarrete dobrado pra trás (trás). A câmera gira em volta do bicho: th=90 perfil olhando pra DIREITA,
th=0 de FRENTE, th=45 3/4, th=180 de COSTAS, th<0 o outro lado. Câmera um pouco de cima (elev).
Padrão fixo em todas as vistas: corpo BRANCO, sela MARROM no dorso, mancha marrom em volta do olho direito do Jim,
orelha esquerda em pé, orelha direita caída. Arreio de couro VERMELHO: cinta da barriga + peitoral + caixinha de madeira
com fenda assentada no dorso.
P: th, pose ('em_pe' | 'sentado' | 'pedindo' | 'deitado' | 'trote' | 'corre'), fase, rabo (fase do abano), filhote (0/1),
   arreio (bool), boca (0..1), lingua, olhar (x,y), blink, feliz, triste, olhao (take: olho enorme), orelha (0..1 a em pé),
   sq (squash), hy (pulo), resp, tremor (0/1: 2 desenhos do filhote tremendo), estufa (0..1 peito estufado)."""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import sif

U = 260.0
CX, GVR = 540.0, 1300.0
LINHA = '#1c1514'; LW = 6.0
BRANCO, BRANCO_SH = '#f6f0e4', '#ddd2c0'
MARROM, MARROM_SH = '#8a5634', '#6a3e22'
NARIZ = '#2a2220'
LINGUA = '#ee6b78'
ARREIO, ARREIO_SH = '#c0302a', '#8e1e1a'
MADEIRA, MADEIRA_SH, MADEIRA_DK = '#b07a44', '#8a5a2e', '#6e4622'
OURO = '#d8b048'
ELEV = 0.20


class Cam:
    def __init__(self, th, hy=0.0):
        self.t = math.radians(th); self.ct, self.st = math.cos(self.t), math.sin(self.t)
        self.ce, self.se = math.cos(ELEV), math.sin(ELEV); self.hy = hy

    def d(self, p):                         # profundidade (positivo = perto da câmera)
        return p[0] * self.ct + p[2] * self.st

    def P(self, p):
        x, y, z = p
        sx = x * self.st - z * self.ct
        dd = self.d(p)
        sy = (y + self.hy) * self.ce - dd * self.se
        return (CX + sx * U, GVR - sy * U)

    def vis(self, n):                       # a normal n aponta pra câmera?
        return n[0] * self.ct * self.ce + n[1] * self.se + n[2] * self.st * self.ce

    def rad(self, a, b, c):                 # raios na tela de um elipsoide (a em x, b em y, c em z)
        return U * math.hypot(a * self.st, c * self.ct), U * math.hypot(b * self.ce, math.hypot(a * self.ct, c * self.st) * self.se)


def add(a, b, k=1.0): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def lerp(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
def norm(v):
    m = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / m for c in v)


def ell(cx, cy, rx, ry, n=32, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(2 * math.pi * i / n) * c - ry * math.sin(2 * math.pi * i / n) * s,
             cy + rx * math.cos(2 * math.pi * i / n) * s + ry * math.sin(2 * math.pi * i / n) * c) for i in range(n)]


def blob(p, col, w=LW):
    return [sif.region(p, col), sif.outline(p + [p[0]], LINHA, w)]


def tubo(pts, w0, w1, col, cap=True, out=True, wl=LW, u_out=0.0):
    """traço de pincel 2D por pontos de tela (Catmull-Rom), largura w0 -> w1 em px"""
    if len(pts) == 2:
        pts = [pts[0], ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2), pts[1]]
    Q = [pts[0]] + list(pts) + [pts[-1]]
    S = []
    n = 8 * (len(pts) - 1)
    for i in range(n + 1):
        u = i / n
        f = min(len(pts) - 1 - 1e-6, u * (len(pts) - 1)); j = int(f); t = f - j
        p0, p1, p2, p3 = Q[j], Q[j + 1], Q[j + 2], Q[j + 3]
        S.append(tuple(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)) + (u,))
    L, R = [], []
    for i, (x, y, u) in enumerate(S):
        a = S[max(0, i - 1)]; b = S[min(len(S) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / m, dx / m
        w = (w0 + (w1 - w0) * u) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    capE = []
    if cap:
        x, y, u = S[-1]; a = S[-2]; dx, dy = x - a[0], y - a[1]; m = math.hypot(dx, dy) or 1.0; w = w1 / 2
        capE = [(x + dx / m * w * 0.9 + (-dy / m) * w * k, y + dy / m * w * 0.9 + (dx / m) * w * k) for k in (0.6, 0.0, -0.6)]
    poly = L + capE + R[::-1]
    o = [sif.region(poly, col)]
    if out:
        i0 = int(u_out * (len(S) - 1))
        o.append(sif.outline(L[i0:] + capE + R[::-1][:len(R) - i0], LINHA, wl))
    return o


def colunas(els, n=70):
    """contorno da UNIÃO de elipses de tela (massas do tronco): varre colunas; volta (topo esq->dir, base dir->esq)"""
    x0 = min(e[0] - e[2] for e in els); x1 = max(e[0] + e[2] for e in els)
    top, bot = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        t, b = None, None
        for cx, cy, rx, ry in els:
            if abs(x - cx) < rx:
                h = ry * math.sqrt(max(0.0, 1 - ((x - cx) / rx) ** 2))
                t = cy - h if t is None else min(t, cy - h); b = cy + h if b is None else max(b, cy + h)
        if t is not None:
            top.append((x, t)); bot.append((x, b))
    return top, bot


def draw(P):
    if P.get('pose') == 'morto':
        return _morto(P)
    return _draw(P)


def _morto(P):
    """se finge de MORTO: de barriga pra cima, cabeça pra baixo, as 4 patas duras pro alto com as almofadinhas rosadas,
    X nos olhos, língua caída pro lado, orelhas caídas no chão, rabo mole. Feito desenhando o Jim em pé (de patas duras)
    virado pro outro lado e girando o desenho inteiro 180° em volta do tronco, assentado no chão."""
    Q = dict(P); Q['pose'] = 'em_pe'; Q['th'] = -P.get('th', 80.0); Q['arreio'] = False; Q['olho_x'] = True; Q['almofadas'] = True
    Q['lingua_morto'] = True; Q['orelhas_caidas'] = True; Q['sem_sela'] = True; Q['rabo'] = 0.25; Q['triste'] = 0.0; Q['feliz'] = 0.0; Q['blink'] = 0.0; Q['sem_coracao'] = True
    Q['boca'] = 0.5; Q['lingua'] = False; Q['estufa'] = 0.0
    lay = _draw(Q)
    k = 1.0 - 0.38 * P.get('filhote', 0.0)
    yc = GVR - (0.21 + 0.13 * k + 0.02) * U * math.cos(ELEV)       # centro do tronco em pé (px)
    yt = GVR - 0.165 * U * k                                        # de costas: o tronco encosta no chão
    dy = yt - (1920.0 - yc)
    sw = 1.5 * math.sin(P.get('fase', 0.0) * 6.0)                   # o corpo balança um tiquinho (respira escondido)
    return [sif.group(lay, desc='jim_morto', angle=200.0 + sw, dx_px=0.0, dy_px=dy)]


def _draw(P):
    th = P.get('th', 90.0)
    C = Cam(th, P.get('hy', 0.0))
    pose = P.get('pose', 'em_pe')
    morto = pose == 'morto'                              # truque: se finge de morto (barriga pra cima, 4 patas duras pro alto)
    if morto: pose = 'deitado'
    fil = P.get('filhote', 0.0)
    fase = P.get('fase', 0.0)
    sq = P.get('sq', 0.0)
    resp = 0.010 * math.sin(2 * math.pi * P.get('resp', 0.0))
    est = P.get('estufa', 0.6 if not fil else 0.0)
    trem = P.get('tremor', 0)
    jit = (0.010 if trem == 1 else -0.010) if trem else 0.0
    tr = P.get('triste', 0.0)
    fe = P.get('feliz', 0.0)
    sent = pose in ('sentado', 'pedindo')
    k = 1.0 - 0.38 * fil                                  # tudo menor no filhote (menos a cabeça)
    k_ = k
    # ---------------- esqueleto (metros; x pra frente, y pra cima, z = lado direito do Jim)
    leg = (0.21 if not fil else 0.11)
    vf = abs(math.cos(math.radians(th))) > 0.6           # de frente/costas: pata mais curta e grossa (leitura de frente, como nas fichas)
    if vf: leg *= 0.85
    if pose in ('trote', 'corre'):
        bob = 0.025 * abs(math.sin(2 * math.pi * fase)) * (2 if pose == 'corre' else 1)
    else:
        bob = 0.0
    h = leg + 0.13 * k + bob
    chest = (0.12 * k, h + 0.03 * k + resp, 0.0); chR = (0.15 * k * (1 + 0.10 * est), 0.155 * k * (1 + 0.12 * est) * (1 + 0.6 * resp), 0.115 * k * (1 + 0.08 * est))
    hip = (-0.17 * k, h + 0.01 * k, 0.0); hpR = (0.12 * k, 0.12 * k, 0.10 * k)
    waist = (-0.03 * k, h + 0.02 * k, 0.0); wsR = (0.10 * k, 0.095 * k * (1.25 if fil else 1.0), 0.085 * k)
    if fil:                                                # barriguinha de filhote: a cintura cai
        waist = (waist[0], waist[1] - 0.025, 0.0)
    if pose == 'deitado':
        h = 0.11 * k + 0.02
        chest = (0.12 * k, h + 0.04, 0.0); hip = (-0.17 * k, h, 0.0); waist = (-0.03 * k, h + 0.01, 0.0)
    if sent:
        up = 0.12 if pose == 'pedindo' else 0.0
        hip = (-0.10 * k, 0.12 * k, 0.0)
        chest = (0.06 * k, (0.29 + up) * k + 0.03 + resp, 0.0) if not fil else (0.04, 0.18 + resp, 0.0)
        chR = (chR[0] * 1.05, chR[1], chR[2] * 1.18)                                   # peito largo tapa a barriga
        waist = lerp(hip, chest, 0.5)
        hpR = (0.13 * k, 0.13 * k, 0.11 * k)
    if sq:
        chR = (chR[0] * (1 + 0.1 * sq), chR[1] * (1 - 0.1 * sq), chR[2])
    chest = add(chest, (jit, 0, 0)); waist = add(waist, (jit * 0.5, 0, 0))
    # pescoço e cabeça
    hr = (0.125 if not fil else 0.115)
    nb = add(chest, (chR[0] * 0.55, chR[1] * 0.70, 0.0))                       # base do pescoço (alto e na frente do peito)
    hl = -0.05 * tr - 0.13 * P.get('cabeca_chao', 0.0)           # cabeça encostando no chão (deitado, cansado)
    if pose == 'deitado':
        hd = add(nb, (0.10 * k, 0.12 + hl, 0.0))
    elif pose == 'pedindo':
        hd = add(nb, (0.03 * k, 0.17 * k + 0.04 + hl, 0.0))
    else:
        hd = add(nb, (0.07 * k + 0.02, 0.09 * k + 0.04 + hl, 0.0))
    hd = add(hd, (jit * 1.5, 0, 0))
    parts = []                                          # (profundidade, [layers])

    def at(depth, lay): parts.append((depth, lay))

    # ---------------- RABO
    wag = math.sin(2 * math.pi * P.get('rabo', 0.0))
    t0 = add(hip, (-hpR[0] * 0.85, hpR[1] * 0.45, 0.0))
    if fil or tr >= 0.5:                                # entre as pernas: desce atrás e curva pra frente por baixo da barriga
        sp = [t0, add(t0, (-0.04, -0.06, 0)), add(t0, (-0.02, -0.12 * (1 if not sent else 0.6), 0.01)), add(t0, (0.05, -0.15 * (1 if not sent else 0.6), 0.02)),
              add(t0, (0.10, -0.13 * (1 if not sent else 0.6), 0.02))]
        tw = (0.022, 0.010)
    elif sent or pose == 'deitado':                     # no chão, varrendo
        sp = [t0, add(t0, (-0.08, -0.06, 0)), (t0[0] - 0.17, 0.02, 0.03 * wag), (t0[0] - 0.24, 0.05, 0.08 * wag)]
        tw = (0.030, 0.012)
    else:                                               # em pé: foice pra cima, abana de lado a lado (z)
        a = 0.35 * fe
        sp = [t0, add(t0, (-0.07, 0.04 + 0.02 * a, 0.03 * wag)), add(t0, (-0.12, 0.10 + 0.03 * a, 0.07 * wag)), add(t0, (-0.13, 0.16 + 0.03 * a, 0.10 * wag)),
              add(t0, (-0.10, 0.19 + 0.02 * a, 0.11 * wag))]
        if C.ct > 0.55:                                  # de frente: o rabo fica atrás do corpo (só a pontinha aparece)
            sp = [add(p, (0.0, -0.09, 0.0)) for p in sp]
        tw = (0.030, 0.010)
    rd = sum(C.d(p) for p in sp) / len(sp)
    at(rd - 0.02 if not (fil or tr >= 0.5) else rd + 0.03, tubo([C.P(p) for p in sp], tw[0] * U * k * 1.25, tw[1] * U, MARROM))

    # ---------------- PATAS
    ph = 2 * math.pi * fase
    amp = {'trote': 0.42, 'corre': 0.75}.get(pose, 0.0)
    W1, W2 = (0.078 if not fil else 0.085), (0.058 if not fil else 0.066)
    if vf: W1, W2 = W1 * 1.25, W2 * 1.30          # filhote: patas grossas e curtas

    def pata_frente(z, a, longe):
        side = 1 if z > 0 else -1
        S = add(chest, (chR[0] * 0.25, -chR[1] * 0.25, z))
        if pose == 'pedindo':                          # pedindo: patas dobradas na frente do peito
            E = add(S, (0.08 * k, -0.02, 0.0)); Wr = add(E, (0.02, 0.07 * k, 0.0)); Pw = add(Wr, (0.04 * k, 0.0, 0.0))
        elif morto:
            S = add(chest, (0.0, chR[1] * 0.55, z)); E = add(S, (0.03, 0.10, 0.0)); Wr = add(S, (0.04, 0.19, 0.0)); Pw = add(S, (0.06, 0.23, 0.0))
        elif pose == 'deitado':
            E = add(S, (0.02, -0.07, 0.0)); Wr = (S[0] + 0.15 * k, 0.03, z); Pw = (S[0] + 0.25 * k, 0.02, z)
        else:
            lift = 0.06 * max(0.0, math.sin(a * 3.0)) if amp else 0.0
            E = add(S, (-0.03 * k, -0.11 * k, 0.0))                                 # cotovelo junto ao peito
            Wr = (S[0] + 0.01 + 0.22 * math.sin(a) * k, 0.07 * k + lift, z)            # pulso
            if sent:
                Wr = (S[0] + 0.02, 0.07 * k, z * 1.15)
            Pw = (Wr[0] + 0.035 * k + (0.03 * lift / 0.06 if lift else 0.0), 0.022 + lift * 0.5, z * (1.25 if sent else 1.0))
        col = BRANCO_SH if longe else BRANCO
        pts = [C.P(S), C.P(E), C.P(Wr), C.P(Pw)]
        kk = k if not fil else 0.85
        sc_ = 0.88 if longe else 1.0
        o = tubo(pts, W1 * U * kk * 1.15 * sc_, W2 * U * kk * sc_, col, cap=False, u_out=0.30)
        o += patinha(Pw, col, side)
        return ((-1.0 if (longe or vf) else C.d(S) + 0.001 * side), o)          # de frente: patas da frente ATRÁS do contorno do peito

    def patinha(p, col, side, tras=False):
        cx, cy = C.P(p)
        k = max(k_, 0.90) if fil else k_                 # filhote: patinha grande e clara (da cor do pelo)
        L_ = (0.075 if tras else 0.062) * k
        rx, ry = C.rad(L_, 0.026 * k, 0.050 * k)
        fwd = (0.020 if tras else 0.014) * U * C.st * k
        e = ell(cx + fwd, cy, max(rx, 0.042 * U * k), max(ry, 0.024 * U * k), 22)
        o = blob(e, col, LW * (0.6 if fil else 0.85))
        if P.get('almofadas'):
            o.append(sif.region(ell(cx + fwd, cy + 0.012 * U * k, max(rx, 0.042 * U * k) * 0.55, max(ry, 0.024 * U * k) * 0.45, 14), '#e89aa0'))
            for j in (-1, 0, 1):
                o.append(sif.region(ell(cx + fwd + j * 0.022 * U * k, cy - 0.010 * U * k, 0.009 * U * k, 0.008 * U * k, 8), '#e89aa0'))
        for j in (-1, 0, 1):                            # 3 dedos: risquinhos na frente da patinha (o do meio maior)
            q = add(p, (L_ * 0.55, 0.0, 0.017 * j * k))
            qx, qy = C.P(q)
            hh = (0.020 if j == 0 else 0.015) * U * k
            if abs(C.st) > 0.75 and j != 0: continue    # de perfil só se vê 1 divisão
            if abs(C.st) > 0.75:
                qx, qy = C.P(add(p, (L_ * 0.35, 0.0, 0.0)))
            o.append(sif.outline([(qx, qy - hh), (qx + 0.004 * U * C.st, qy + 0.010 * U)], LINHA, LW * 0.6))
        return o

    def pata_tras(z, a, longe):
        side = 1 if z > 0 else -1
        Hj = add(hip, (0.02 * k, -0.02 * k, z * 0.9))
        if sent:                                        # sentado: coxa grande pra frente, pé no chão na frente
            K = (hip[0] + 0.13 * k, 0.11 * k, z * 1.45); Hk = (hip[0] + 0.02, 0.04, z * 1.6); Pw = (hip[0] + 0.15 * k, 0.02, z * 1.85)
        elif morto:
            Hj = add(hip, (0.0, hpR[1] * 0.5, z)); K = add(Hj, (-0.02, 0.10, 0.0)); Hk = add(Hj, (0.0, 0.18, 0.0)); Pw = add(Hj, (0.03, 0.22, 0.0))
        elif pose == 'deitado':
            K = (hip[0] + 0.10, 0.08, z * 1.1); Hk = (hip[0] - 0.03, 0.04, z); Pw = (hip[0] + 0.08, 0.02, z)
        else:
            lift = 0.05 * max(0.0, math.sin(a * 3.0)) if amp else 0.0
            K = (Hj[0] + 0.07 * k + 0.10 * math.sin(a) * k, h * 0.52, z)            # joelho pra frente
            Hk = (Hj[0] - 0.07 * k + 0.16 * math.sin(a) * k, 0.12 * k + lift, z)     # jarrete dobrado pra trás
            Pw = (Hk[0] + 0.03 * k, 0.022 + lift * 0.5, z)
        col = BRANCO_SH if longe else BRANCO
        kk = k if not fil else 0.85
        o = tubo([(C.P(K)[0] * 0.75 + C.P(Hj)[0] * 0.25, C.P(K)[1] * 0.75 + C.P(Hj)[1] * 0.25), C.P(K), C.P(Hk), C.P(Pw)], W2 * U * kk * 1.35, W2 * U * kk * 0.95, col, cap=False, u_out=0.28)
        o += patinha(Pw, col, side, tras=True)
        return ((-1.0 if longe else C.d(Hj) + 0.001 * side), o)

    near = 1 if C.st >= 0 else -1                       # qual lado (z) está perto
    for z, ofs in ((0.075 * k, 0.0), (-0.075 * k, 0.5)):
        longe = (z * near < 0) and abs(C.st) > 0.2
        a_f = amp * math.sin(ph + math.pi * ofs); a_b = amp * math.sin(ph + math.pi * (ofs + 1))
        dd, o = pata_frente(z, a_f, longe); at(dd + (0.0 if pose == 'pedindo' else 0.0), o)
        dd, o = pata_tras(z, a_b, longe); at(dd, o)

    # ---------------- TRONCO: peito grande, cintura, quadril (união das massas) + sela marrom
    els = []
    masses = [(chest, chR), (waist, wsR), (hip, hpR)]
    for zz in (0.075 * k, -0.075 * k):
        if sent:
            masses.append(((hip[0] + 0.07 * k, 0.12 * k, zz * 1.45), (0.12 * k, 0.11 * k, 0.075 * k)))      # coxa sentada: ovo dos lados
        elif pose != 'deitado':
            masses.append(((hip[0] + 0.03 * k, hip[1] - 0.09 * k, zz * 1.1), (0.085 * k, 0.11 * k, 0.06 * k)))
    for c, r in masses:
        cx, cy = C.P(c); rx, ry = C.rad(*r); els.append((cx, cy, rx, ry))
    top, bot = colunas(els)
    body = top + bot[::-1]
    lay = [sif.region(body, BRANCO)]
    # sela: faixa de cima do dorso entre o quadril e o meio do peito (em qualquer vista: a parte de cima do tronco)
    xs_h, xs_c = C.P(hip)[0], C.P(chest)[0]
    lo_, hi_ = min(xs_h, xs_c), max(xs_h, xs_c)
    sela_t, sela_b = [], []
    for (x, t), (_, b) in zip(top, bot):
        if abs(C.st) > 0.35:                            # de lado: do quadril até 70% do caminho pro peito
            u = (x - xs_h) / ((xs_c - xs_h) or 1.0)
            if not (-0.35 <= u <= 0.70): continue
            f = 0.45 * math.sin(math.pi * min(1.0, (u + 0.35) / 1.05)) ** 0.7
        else:                                           # de frente/costas: a sela aparece como faixa de cima
            f = 0.45 if C.ct < 0 else 0.10
        sela_t.append((x, t)); sela_b.append((x, t + (b - t) * f))
    if len(sela_t) > 2 and not P.get('sem_sela'):
        lay.append(sif.region(sela_t + sela_b[::-1], MARROM))
    lay.append(sif.region([(x, y + 0.02 * U) for x, y in bot[len(bot) // 3:]] + [(x, y - 0.03 * U) for x, y in bot[len(bot) // 3:]][::-1], (0, 0, 0, 0.10)))
    lay.append(sif.outline(body + [body[0]], LINHA, LW))
    if fil:                                             # costelas magras do filhote
        for j in range(3):
            c0 = add(waist, (0.035 - 0.03 * j, 0.0, near * wsR[2] * 0.9))
            pa, pb = C.P(add(c0, (0.0, 0.035, 0))), C.P(add(c0, (0.012, -0.02, 0)))
            if abs(C.st) > 0.3:
                lay.append(sif.outline([pa, ((pa[0] + pb[0]) / 2 - 3, (pa[1] + pb[1]) / 2), pb], BRANCO_SH, LW * 0.7))
    # ARREIO
    if P.get('arreio', not fil):
        lay += arreio(C, chest, chR, waist, wsR, hip, hpR, k, P)
    at(0.0, lay)

    # ---------------- PESCOÇO
    nk0, nk1 = C.P(add(nb, (-0.02, -0.03, 0))), C.P(add(hd, (-0.03, -0.06, 0)))
    nw = 0.27 * U * k * (1.0 if not fil else 1.15)
    nd_ = C.d(nb) + 0.01 if not vf else -0.001          # de frente: o pescoço fica ATRÁS do tronco (não tapa a cinta nem o contorno do peito)
    at(nd_, tubo([nk0, nk1], nw, nw * 0.80, BRANCO, cap=False, out=False) + _lados(nk0, nk1, nw, nw * 0.8))

    # ---------------- CABEÇA
    global ANC                                          # pontos de contato (pra mão dos personagens encostar): px locais
    ANC = dict(cabeca=C.P((hd[0], hd[1] + 0.85 * hr, hd[2])), costas=C.P((waist[0], waist[1] + 0.9 * wsR[1], 0.0)),
               caixa=C.P((chest[0] - 0.02, chest[1] + chR[1] + 0.06 * k, 0.0)), U=U)
    at(C.d(hd) + 0.02, cabeca(C, hd, hr, k, fil, P))
    if pose == 'pedindo':                               # pedindo: as patas da frente ficam na frente do peito/pescoço
        parts[:] = [(d + (0.5 if isinstance(o, list) and False else 0.0), o) for d, o in parts]
    parts.sort(key=lambda it: it[0])
    out = []
    for _, lay in parts:
        out += lay
    trm = P.get('tremor', 0)
    if trm:                                             # tremendo: risquinhos de tremor, cada desenho de um lado
        bx_, by_ = C.P(chest); hx_, hy_ = C.P(hip)
        for j in range(3):
            sgn = 1 if trm == 1 else -1
            for (ax_, ay_) in ((bx_ + 0.20 * U * sgn * 0.6 + 6 * j * sgn, by_ - 0.10 * U + 14 * j), (hx_ - 0.20 * U * sgn * 0.6 - 6 * j * sgn, hy_ - 0.08 * U + 14 * j)):
                out.append(sif.outline([(ax_, ay_), (ax_ + 6 * sgn, ay_ + 7), (ax_, ay_ + 14)], LINHA, 3.5))
    if fe > 0.5 and not P.get('sem_coracao'):
        hx, hy_ = C.P(add(hd, (0.0, hr + 0.12, 0.0)))
        hrt = [(hx + 14 * 16 * math.sin(t) ** 3 / 16, hy_ - 14 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [2 * math.pi * i / 30 for i in range(30)]]
        out += blob(hrt, '#e8404a', LW * 0.6)
    return out


def _lados(a, b, w0, w1):
    dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / m, dx / m
    return [sif.outline([(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2)], LINHA, LW),
            sif.outline([(a[0] - nx * w0 / 2, a[1] - ny * w0 / 2), (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2)], LINHA, LW)]


def anel(C, c, ax, r1, r2, n=40):
    """anel 3D em volta de c, no plano perpendicular ao eixo ax; devolve só a METADE DE PERTO (pontos de tela)"""
    ax = norm(ax)
    u = norm((ax[1], -ax[0], 0.0)) if abs(ax[2]) < 0.9 else (1.0, 0.0, 0.0)
    w = (ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0])
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        p = add(add(c, u, r1 * math.cos(a)), w, r2 * math.sin(a))
        n_ = norm(add(p, c, -1))
        pts.append((C.vis(n_) > -0.05, C.P(p)))
    segs, cur = [], []
    for v, q in pts:
        if v: cur.append(q)
        elif cur: segs.append(cur); cur = []
    if cur: segs.append(cur)
    if len(segs) > 1 and pts[0][0] and pts[-1][0]:
        segs = [segs[-1] + segs[0]] + segs[1:-1]
    return segs


def arreio(C, chest, chR, waist, wsR, hip, hpR, k, P):
    o = []
    def faixa(seg, w):
        if len(seg) < 2: return []
        return [sif.outline(seg, LINHA, w + 5), sif.outline(seg, ARREIO, w)]
    # cinta da barriga (atrás do cotovelo)
    cb = lerp(chest, waist, 0.55)
    ry = (chR[1] + wsR[1]) / 2 * 1.02; rz = (chR[2] + wsR[2]) / 2 * 1.04
    for seg in anel(C, cb, (1.0, 0.0, 0.0), ry, rz):
        o += faixa(seg, 0.028 * U * k)
    # peitoral: anel inclinado em volta da frente do peito e da base do pescoço
    pc = add(chest, (chR[0] * 0.55, chR[1] * 0.25, 0.0))
    for seg in anel(C, pc, (1.0, 0.55, 0.0), chR[1] * 0.80, chR[2] * 1.02):
        o += faixa(seg, 0.024 * U * k)
    # fivela na cinta da barriga, do lado de perto
    zs = 1 if C.st >= 0 else -1
    fv = add(cb, (0.0, -ry * 0.35, rz * 0.94 * zs))
    if C.vis(norm((0.0, -0.35, 0.94 * zs))) > 0:
        fx, fy = C.P(fv); o += blob(ell(fx, fy, 0.020 * U * k, 0.020 * U * k, 10), OURO, LW * 0.5)
    # CAIXINHA de madeira: assenta no dorso, em cima da cinta
    L, H, Wd = 0.15 * k, 0.085 * k, 0.11 * k
    def topo(x):
        return max([c[1] + r[1] * math.sqrt(max(0.0, 1 - ((x - c[0]) / r[0]) ** 2)) for c, r in ((chest, chR), (waist, wsR), (hip, hpR)) if abs(x - c[0]) < r[0]] or [0.0])
    yb = min(topo(cb[0] - 0.01 + dx) for dx in (-L / 2, 0.0, L / 2))
    b0 = (cb[0] - 0.01, yb - 0.020, 0.0)
    sx0, sy0 = C.P(add(b0, (0.0, 0.004, 0.0))); srx, sry = C.rad(L * 0.62, 0.012, Wd * 0.62)
    o.append(sif.region(ell(sx0, sy0 + 4, srx, max(sry, 5), 20), (0.25, 0.15, 0.08, 0.35)))          # sombra de contato no dorso
    V = {}
    for i, sx in enumerate((-1, 1)):
        for j, sy in enumerate((0, 1)):
            for m, sz in enumerate((-1, 1)):
                V[(sx, sy, sz)] = add(b0, (sx * L / 2, sy * H, sz * Wd / 2))
    faces = [((0, 1, 0), [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)], MADEIRA),
             ((1, 0, 0), [(1, 0, -1), (1, 1, -1), (1, 1, 1), (1, 0, 1)], MADEIRA_SH),
             ((-1, 0, 0), [(-1, 0, -1), (-1, 1, -1), (-1, 1, 1), (-1, 0, 1)], MADEIRA_SH),
             ((0, 0, 1), [(-1, 0, 1), (1, 0, 1), (1, 1, 1), (-1, 1, 1)], MADEIRA),
             ((0, 0, -1), [(-1, 0, -1), (1, 0, -1), (1, 1, -1), (-1, 1, -1)], MADEIRA)]
    for n_, vs, col in faces:
        if C.vis(n_) > 0.02:
            pts = [C.P(V[v]) for v in vs]
            o += blob(pts, col, LW * 0.75)
            if n_ == (0, 1, 0):                         # a FENDA da moeda na tampa
                a_ = C.P(add(b0, (-0.035 * k, H, 0.0))); b_ = C.P(add(b0, (0.035 * k, H, 0.0)))
                o += [sif.outline([a_, b_], '#2a1a10', 0.016 * U * k), sif.outline([a_, b_], '#120a06', 0.008 * U * k)]
            elif n_[2] != 0 or n_[0] != 0:              # veio da madeira e pregos nas faces de lado
                c0 = [sum(C.P(V[v])[q] for v in vs) / 4 for q in (0, 1)]
                o.append(sif.outline([(c0[0] - 0.25 * (pts[1][0] - pts[0][0]), c0[1] + 2), (c0[0] + 0.25 * (pts[1][0] - pts[0][0]), c0[1])], MADEIRA_DK, LW * 0.4))
                for q in (0, 1):
                    px_ = pts[0][0] + (pts[1][0] - pts[0][0]) * (0.18 if q == 0 else 0.82); py_ = (pts[0][1] + pts[2][1]) / 2
                    o.append(sif.region(ell(px_, py_, 0.007 * U, 0.007 * U, 8), '#4a3a2a'))
    return o


def cabeca(C, hd, hr, k, fil, P):
    o = []
    tr = P.get('triste', 0.0); fe = P.get('feliz', 0.0)
    ox, oy = P.get('olhar', (0.0, 0.0))
    ore = P.get('orelha', 0.8)
    big = 1.0 + 0.0 * fil
    # orelhas de trás primeiro (as que ficam atrás da cabeça nesta vista)
    def orelha_pe(side):                              # orelha ESQUERDA (z<0) em pé
        b = add(hd, norm((-0.15, 0.80, 0.55 * side)), hr * 0.92)
        tip = add(b, (-0.03 + 0.02 * ore, 0.12 * (0.6 + 0.4 * ore) * (1.25 if fil else 1.0) * (1 + 0.35 * P.get('orelhas_sobem', 0.0)), 0.03 * side))
        w = add(b, (0.0, 0.0, -0.05 * side)); w2 = add(b, (0.0, -0.01, 0.05 * side))
        f1, f2 = add(b, (0.05, 0.0, 0.0)), add(b, (-0.05, 0.0, 0.0))
        pts = [C.P(f1), C.P(tip), C.P(f2)]
        if abs(pts[0][0] - pts[2][0]) < 0.04 * U:     # de frente/costas a base fica estreita: abre pelo lado
            pts = [C.P(w), C.P(tip), C.P(w2)]
        o_ = blob(pts, MARROM, LW * 0.8)
        mid = [((pts[0][0] + pts[2][0]) / 2, (pts[0][1] + pts[2][1]) / 2), pts[1]]
        o_.append(sif.outline([mid[0], ((mid[0][0] * 2 + mid[1][0]) / 3, (mid[0][1] * 2 + mid[1][1]) / 3)], MARROM_SH, LW * 0.6))
        return (C.d(b), o_)

    def orelha_caida(side):                           # orelha DIREITA (z>0) caída, pendurada do lado da cabeça
        if abs(C.st) < (0.80 if fil else 0.55):       # DE FRENTE/COSTAS: aba em gota pendurada do lado da cabeça, dentro rosado
            hcx, hcy = C.P(hd); hrx, hry = C.rad(hr, hr, hr)
            sg = -side * (1 if C.ct >= 0 else -1)
            Lp = hry * (1.15 if fil else 0.85) * (1 - 0.45 * P.get('orelhas_sobem', 0.0))
            wob = (3 if P.get('tremor') == 1 else -3 if P.get('tremor') == 2 else 0)
            top = (hcx + sg * hrx * 0.72, hcy - hry * 0.62)
            gota = [top, (top[0] + sg * hrx * 0.42, top[1] + Lp * 0.25), (top[0] + sg * hrx * 0.50 + wob, top[1] + Lp * 0.80),
                    (top[0] + sg * hrx * 0.30 + wob, top[1] + Lp * 1.05), (top[0] + sg * hrx * 0.05 + wob, top[1] + Lp * 0.85), (top[0] - sg * hrx * 0.05, top[1] + Lp * 0.30)]
            dentro = [(x * 0.55 + (top[0] + sg * hrx * 0.25) * 0.45, y * 0.70 + (top[1] + Lp * 0.45) * 0.30) for x, y in gota]
            o_ = blob(gota, MARROM, LW * 0.8)
            if C.ct >= 0: o_.append(sif.region(dentro, '#e8a0a0'))
            return (hdd_ + 0.05, o_)
        b = add(hd, norm((-0.62, 0.60, 0.50 * side)), hr * 0.97)
        L = 0.12 * (1.45 if fil else 1.0) * (1 - 0.45 * P.get('orelhas_sobem', 0.0))
        sw = 0.012 * math.sin(ore * 3.0) + (0.012 if P.get('tremor') == 1 else -0.012 if P.get('tremor') == 2 else 0.0)
        q = [add(b, (0.035, 0.0, 0.0)), add(b, (0.040, -L * 0.40, 0.035 * side)), add(b, (0.025 + sw, -L * 0.85, 0.05 * side)), add(b, (0.0 + sw, -L, 0.055 * side)),
             add(b, (-0.025 + sw, -L * 0.90, 0.05 * side)), add(b, (-0.040, -L * 0.40, 0.03 * side)), add(b, (-0.035, 0.0, 0.0))]
        pts = [C.P(p) for p in q]
        o_ = blob(pts, MARROM, LW * 0.8)
        o_.append(sif.outline([C.P(add(b, (0.0, -0.01, 0.01 * side))), C.P(add(b, (0.005, -L * 0.5, 0.04 * side)))], MARROM_SH, LW * 0.6))
        return (C.d(add(b, (0.0, -L * 0.5, 0.05 * side))), o_)

    hdd = C.d(hd); hdd_ = hdd
    ears = [orelha_pe(-1), orelha_caida(1)] if not (fil or P.get('orelhas_caidas')) else [orelha_caida(-1), orelha_caida(1)]
    for d, ol in ears:
        if d < hdd: o += ol
    # crânio (squash/stretch: sq>0 achata no latido)
    cx, cy = C.P(hd)
    hsq = P.get('sq_cab', 0.0)
    rx, ry = C.rad(hr * 1.02 * (1 + 0.18 * hsq), hr * 0.96 * (1 - 0.16 * hsq), hr * 0.98 * (1 + 0.18 * hsq))
    o += [sif.region(ell(cx, cy, rx, ry, 36), BRANCO)]
    # mancha marrom em volta do olho DIREITO (z>0)
    eye_dirs = {1: norm((0.72, 0.30, 0.55)), -1: norm((0.72, 0.30, -0.55))}
    nd = eye_dirs[1]
    if C.vis(nd) > -0.25:
        pc = add(hd, nd, hr * 0.80)
        pcx, pcy = C.P(pc); prx, pry = C.rad(0.075, 0.07, 0.075)
        f = max(0.35, min(1.0, C.vis(nd) + 0.3))
        o.append(sif.region(ell(pcx, pcy, max(prx * f, 0.045 * U), max(pry, 0.05 * U), 22), MARROM))
    # sela marrom na nuca (liga com a orelha em pé)
    o.append(sif.outline(ell(cx, cy, rx, ry, 36) + [ell(cx, cy, rx, ry, 36)[0]], LINHA, LW))
    # focinho (elipsoide pra frente), nariz, boca
    mz = add(hd, (hr * (0.78 if fil else 0.85), -hr * (0.36 if fil else 0.30), 0.0))
    mR = (0.085 * (0.62 if fil else 1.0), 0.058 * (0.85 if fil else 1.0), 0.066 * (0.9 if fil else 1.0))
    mzd = C.d(mz)
    mx, my = C.P(mz); mrx, mry = C.rad(*mR)
    focinho = blob(ell(mx, my, mrx, mry, 28), BRANCO, LW * 0.9)
    tip = add(mz, (mR[0] * 0.92, mR[1] * 0.35, 0.0))
    nx_, ny_ = C.P(tip)
    nariz = blob(ell(nx_, ny_, max(0.030 * U, C.rad(0.03, 0.02, 0.035)[0]), 0.022 * U, 14), NARIZ, LW * 0.6)
    nariz.append(sif.region(ell(nx_ - 0.008 * U, ny_ - 0.008 * U, 0.008 * U, 0.005 * U, 8), '#8a8078'))
    bo = P.get('boca', 0.0)
    boca = []
    c0 = add(mz, (mR[0] * 0.55, -mR[1] * 0.55, 0.0))
    cL, cR = add(mz, (-mR[0] * 0.05, -mR[1] * 0.45, -mR[2] * 0.75)), add(mz, (-mR[0] * 0.05, -mR[1] * 0.45, mR[2] * 0.75))
    if bo > 0.05 or P.get('lingua'):
        bb = max(bo, 0.35)
        q = [C.P(cL), C.P(c0), C.P(cR), C.P(add(c0, (-0.02, -0.06 * bb, 0.0)))]
        if abs(C.st) > 0.7:                             # de perfil: a mandíbula desce e abre a boca inteira
            jaw = 0.10 * bb
            a0 = C.P(add(mz, (-mR[0] * 0.45, -mR[1] * 0.30, 0))); a1 = C.P(add(c0, (0.03, 0.01, 0)))
            a2 = C.P(add(c0, (0.0, -jaw, 0))); a3 = C.P(add(mz, (-mR[0] * 0.35, -mR[1] * 0.40 - jaw * 0.8, 0)))
            q = [a0, a1, a2, a3]
            mand = [a3, a2, C.P(add(c0, (-0.02, -jaw - 0.025, 0))), C.P(add(mz, (-mR[0] * 0.40, -mR[1] * 0.45 - jaw * 0.8 - 0.02, 0)))]
            boca += blob(mand, BRANCO, LW * 0.8)        # o queixo (mandíbula) que desceu
        boca += blob(q, '#5a1a1a', LW * 0.6)
        if bo > 0.6:                                    # dentes de cima
            t0_, t1_ = q[0], q[1]
            boca += blob([t0_, t1_, (t1_[0] - 0.01 * U * C.st, t1_[1] + 0.022 * U), (t0_[0] + 0.01 * U * C.st, t0_[1] + 0.018 * U)], '#fbf8f2', LW * 0.45)
        if P.get('lingua_morto'):
            l0 = C.P(add(c0, (-0.01, 0.0, 0.0)))
            lg = [l0, (l0[0] + 0.02 * U, l0[1] - 0.04 * U), (l0[0] + 0.05 * U, l0[1] - 0.08 * U), (l0[0] + 0.09 * U, l0[1] - 0.07 * U), (l0[0] + 0.06 * U, l0[1] - 0.02 * U)]
            boca += blob(lg, LINGUA, LW * 0.6) + [sif.outline([(l0[0] + 0.02 * U, l0[1] - 0.03 * U), (l0[0] + 0.05 * U, l0[1] - 0.06 * U)], '#c04a58', LW * 0.5)]
        if P.get('lingua'):
            lg = add(c0, (-0.02, -0.07 * bb, 0.0))
            lx, ly = C.P(lg); boca += blob(ell(lx, ly, 0.032 * U, 0.040 * U, 16), LINGUA, LW * 0.6)
    else:
        if abs(C.st) > 0.7:
            boca.append(sif.outline([C.P(add(mz, (-mR[0] * 0.25, -mR[1] * 0.40, 0))), C.P(add(c0, (-0.01, -0.012, 0))), C.P(add(c0, (0.012, 0.004, 0)))], LINHA, LW * 0.6))
        else:
            boca.append(sif.outline([C.P(cL), C.P(add(c0, (0, -0.012 * (1 + fe), 0))), C.P(cR)], LINHA, LW * 0.6))
        boca.append(sif.outline([C.P(tip), C.P(add(c0, (0.0, 0.004, 0)))], LINHA, LW * 0.5))
    face = focinho + boca + nariz
    # olhos
    olhos = []
    bl = max(P.get('blink', 0.0), (0.12 if fil else 0.35) * tr)
    tk = P.get('olhao', 0.0)
    for side in (1, -1):
        nd = eye_dirs[side]
        v = C.vis(nd)
        if v < 0.05: continue
        ec = add(hd, nd, hr * 0.90)
        ex, ey = C.P(ec)
        er = 0.040 * U * (1.45 if fil else 1.0) * (1 + 1.1 * tk)
        if tk > 0:                                      # TAKE: a órbita (cor do pelo) cresce junto, e o olho salta pra fora dela
            orb = MARROM if side == 1 else BRANCO
            olhos += blob(ell(ex, ey - 0.15 * er * tk, er * 1.25, er * 1.35, 24), orb, LW * 0.8)
        erx = er * max(0.35, min(1.0, v * 1.25)); ery = er * 1.12
        base_col = MARROM if side == 1 else BRANCO          # a órbita do olho tem a cor do pelo (no take o olho cresce DENTRO dela)
        if P.get('olho_x'):                             # X nos olhinhos (fingindo de morto)
            r_ = er * 0.95
            olhos += [sif.outline([(ex - r_, ey - r_), (ex + r_, ey + r_)], LINHA, LW * 1.1), sif.outline([(ex - r_, ey + r_), (ex + r_, ey - r_)], LINHA, LW * 1.1)]
            continue
        olhos += blob(ell(ex, ey, erx, ery, 22), '#ffffff', LW * 0.7)
        pr = er * (0.55 if fe < 0.5 else 0.62) * (0.75 if tk else 1.0)
        px_, py_ = ex + (ox * 0.30 * erx + 0.10 * erx * C.st), ey - oy * 0.25 * ery
        olhos.append(sif.region(ell(px_, py_, pr * max(0.45, min(1.0, v * 1.3)), pr * 1.05, 16), '#2a1a12'))
        olhos.append(sif.region(ell(px_ + pr * 0.30, py_ - pr * 0.35, pr * 0.30, pr * 0.30, 10), '#ffffff'))
        if fil:                                         # filhote: olho úmido, 2º brilho embaixo
            olhos.append(sif.region(ell(px_ - pr * 0.35, py_ + pr * 0.40, pr * 0.16, pr * 0.12, 8), (1, 1, 1, 0.85)))
        if bl > 0.15:                                   # pálpebra desce em ARCO (borda curva acompanhando o olho)
            yl = ey - ery + 2 * ery * bl
            top = [(ex + erx * math.cos(a), ey - ery * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]
            borda = [(ex + erx * math.cos(a), yl + ery * 0.35 * min(1.0, bl * 1.5) * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]][::-1]
            borda = [(x, min(y, ey + ery)) for x, y in borda]
            lid = top + borda[::-1][::-1]
            olhos += [sif.region(top[::-1] + borda[::-1], base_col), sif.outline(borda, LINHA, LW * 0.75)]
        sb = 0.035 * tr - 0.03 * fe
        b0, b1 = C.P(add(ec, (-0.01, 0.055 + sb * side * 0, -0.025 * side))), C.P(add(ec, (0.01, 0.060 - sb, 0.025 * side)))
        pass                                            # sem sobrancelha (ficava flutuando fora do crânio)
    if mzd >= hdd - 0.01:
        o += olhos + face
    else:                                               # de costas: o focinho fica ATRÁS do crânio
        o = face + o + olhos
    for d, ol in ears:
        if d >= hdd: o += ol
    return o
