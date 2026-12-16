"""Andar NORMAL clássico (Williams / Blair), 24 fps, passo de 12 quadros (ciclo de 24).

Quadro 1 contato · 4 descida (mais baixo) · 7 passagem · 10 subida (mais alto) · 13 contato do outro pé.
Tudo é calculado no plano lateral (x = para a frente, y = para cima), em unidades de S (altura do molde),
e depois projetado para a vista pedida (90 = perfil, 0 = frente, 45 = 3/4).

Regras garantidas por construção:
  - o corpo avança o MESMO tanto a cada quadro (só a altura sobe e desce);
  - o pé de apoio fica travado no mundo: gira no calcanhar no contato, fica plano, depois dobra na bola do pé;
  - tronco reto (1°), cabeça em cima do quadril; na passagem o quadril fica em cima do tornozelo de apoio;
  - a perna nunca estica além de 99,7% (joelho sempre com dobra).
"""
import math

# ----------------------------------------------------------------- medidas (em S)
THIGH, SHIN = 0.17, 0.17
LEG = THIGH + SHIN
STEP = 0.37                 # comprimento do passo (calcanhar a calcanhar): 39% da altura, com a perna quase reta
A_FRONT = 0.144             # calcanhar da frente à frente do quadril no contato
T_STEP = 12                 # quadros por passo
T_OFF = 0.045               # a ponta do pé de trás sai do chão logo depois do contato do outro pé
HIP_KEYS = [(0.0, 0.328), (1 / 6, 0.342), (2 / 6, 0.354), (3 / 6, 0.3605), (4 / 6, 0.364), (5 / 6, 0.357)]   # 6 chaves iguais: perna quase reta (Rick); o mais baixo é o contato
LEAN = 1.0                  # graus: tronco reto
ARM_SWING = 20.0
ARM_REST = 0.0               # graus: braço parado um pouco atrás (mão do lado da coxa, não na frente da virilha)
L_UP, L_FORE = 0.12, 0.12
HIP_LAT, SWAY = 0.053, 0.010
FOOT_LIFT = 0.052           # altura do tornozelo na passagem (joelho alto = maior)
TWIST = 5.0                 # graus: ombro contra o quadril
ELBOW = 1.0                 # quanto o cotovelo dobra no balanço
HIP_TILT_W = 0.0            # graus: o quadril cai do lado da perna livre (vista de frente/costas)
WORLD = False               # True: soma o avanço (root) — o personagem anda pelo mundo e o pé de apoio fica parado na tela
FOOT_STAY = True            # o balanço lateral do quadril não arrasta os pés

# sapato: sola reta, bico redondo, calcanhar atrás. Comprimento = 24% da perna; tornozelo a 1/3 do calcanhar.
FOOT_L = 0.24 * LEG
ANK = (FOOT_L / 3.0, 0.022)
BALL = 0.70 * FOOT_L
SHOE = [(0.000, 0.000), (BALL, 0.000), (FOOT_L - 0.016, 0.000), (FOOT_L - 0.004, 0.004), (FOOT_L, 0.012), (FOOT_L - 0.004, 0.021),
        (FOOT_L - 0.016, 0.026), (BALL - 0.008, 0.030), (ANK[0] + 0.010, 0.034), (ANK[0] - 0.012, 0.034), (0.004, 0.028), (-0.003, 0.014)]
I_BALL = 1                  # índice do vértice da bola do pé na sola


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def keysm(k, t):
    if t <= k[0][0]:
        return k[0][1]
    for (a, va), (b, vb) in zip(k, k[1:]):
        if a <= t <= b:
            return lerp(va, vb, smooth((t - a) / (b - a)))
    return k[-1][1]


def hip_height(p):
    """Spline periódica (Catmull-Rom) pelas 4 chaves: onda suave, sem degrau."""
    ks = HIP_KEYS
    n = len(ks)
    u = (p % 1.0) * n
    i = int(u)
    t = u - i
    v = [ks[(i + j - 1) % n][1] for j in range(4)]
    return 0.5 * ((2 * v[1]) + (-v[0] + v[2]) * t + (2 * v[0] - 5 * v[1] + 4 * v[2] - v[3]) * t * t + (-v[0] + 3 * v[1] - 3 * v[2] + v[3]) * t ** 3)


def rot(p, c, deg):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


# ----------------------------------------------------------------- estados do sapato (no mundo, plano lateral)
def shoe_heel(plant, toe_up):
    """Calcanhar no chão em 'plant', bico levantado toe_up graus (gira no calcanhar)."""
    pts = [rot(q, (0, 0), toe_up) for q in SHOE]
    ank = rot(ANK, (0, 0), toe_up)
    return [(plant + x, y) for x, y in pts], (plant + ank[0], ank[1]), (plant, 0.0)


def shoe_ball(plant, heel_up):
    """Bola e ponta no chão; a parte de trás dobra na bola do pé e o calcanhar sobe heel_up graus."""
    piv = (BALL, 0.0)
    # a ponta (da bola do pé para a frente) fica plana no chão; o resto gira na bola
    pts = [q if q[0] >= BALL - 1e-9 else rot(q, piv, -heel_up) for q in SHOE]
    ank = rot(ANK, piv, -heel_up)
    return [(plant + x, y) for x, y in pts], (plant + ank[0], ank[1]), (plant + BALL, 0.0)


def shoe_air(ankle, pitch):
    """No ar: sapato rígido girando no tornozelo (pitch > 0 = bico para cima)."""
    pts = [rot(q, ANK, pitch) for q in SHOE]
    return [(ankle[0] - ANK[0] + x, ankle[1] - ANK[1] + y) for x, y in pts], ankle, None


def ik_knee(hip, ank):
    """Joelho para a FRENTE; devolve (joelho, ângulo de dobra em graus, esticamento 0–1)."""
    dx, dy = ank[0] - hip[0], ank[1] - hip[1]
    d = math.hypot(dx, dy)
    dd = min(d, LEG * 0.9995)
    a = math.acos(max(-1, min(1, (THIGH ** 2 + dd ** 2 - SHIN ** 2) / (2 * THIGH * dd))))
    base = math.atan2(dy, dx)
    cands = [(hip[0] + THIGH * math.cos(base + s * a), hip[1] + THIGH * math.sin(base + s * a)) for s in (1, -1)]
    kn = max(cands, key=lambda c: c[0])
    return kn, math.degrees(2 * math.acos(max(-1, min(1, dd / LEG)))), d / LEG


def cycle(tau):
    """tau = passos decorridos (contínuo). Devolve o estado no plano lateral, em S, com x relativo ao quadril."""
    k = int(math.floor(tau))
    p = tau - k
    root = tau * STEP
    hy = hip_height(p)
    A = 'R' if k % 2 == 0 else 'L'                 # perna de apoio deste passo
    B = 'L' if A == 'R' else 'R'
    xA = k * STEP + A_FRONT
    xB0 = (k - 1) * STEP + A_FRONT
    xB1 = (k + 1) * STEP + A_FRONT
    LIM = 0.999 * LEG                               # joelho de apoio nunca trava: mínimo ~5° de dobra

    def reach(ank, hyy):
        return math.hypot(ank[0] - root, ank[1] - hyy)

    def stance_A(hyy):
        if p < 0.2:
            return shoe_heel(xA, 18.0 * (1 - smooth(p / 0.2))) + ('calcanhar',)
        phi = keysm([(0.62, 0.0), (1.0, 32.0)], p) if p > 0.62 else 0.0
        if phi <= 0.01:
            st = shoe_heel(xA, 0.0)
            if reach(st[1], hyy) <= LIM:
                return st + ('plano',)
        while phi < 80:
            st = shoe_ball(xA, phi)
            if reach(st[1], hyy) <= LIM:
                break
            phi += 0.5
        return st + ('bola',)

    def ground_B(hyy, pp=None, rt=None):
        pp = p if pp is None else pp
        rt = root if rt is None else rt
        phi = lerp(32.0, 50.0, smooth(pp / T_OFF))
        while phi < 88:
            st = shoe_ball(xB0, phi)
            if math.hypot(st[1][0] - rt, st[1][1] - hyy) <= LIM:
                break
            phi += 0.5
        return st + ('bola',), phi

    # o quadril só desce se algum pé no chão não alcançar (os pés nunca soltam do chão)
    for _ in range(60):
        sA = stance_A(hy)
        ok = reach(sA[1], hy) <= LIM + 1e-6
        if p < T_OFF:
            sB, _ = ground_B(hy)
            ok = ok and reach(sB[1], hy) <= LIM + 1e-6
        if ok:
            break
        hy -= 0.001
    if p >= T_OFF:
        q = (p - T_OFF) / (1 - T_OFF)
        # ponto de saída = tornozelo no fim do apoio na ponta; chegada = tornozelo no toque do calcanhar
        st0, phi0 = ground_B(hip_height(T_OFF), T_OFF, (k + T_OFF) * STEP)     # estado real na saída da ponta
        a0 = st0[1]
        a1 = shoe_heel(xB1, 18.0)[1]
        # caminho por 3 pontos (saída, passagem, chegada): na passagem o tornozelo fica um pouco atrás do quadril
        qm = (0.5 - T_OFF) / (1 - T_OFF)
        mid = (0.5 * STEP - 0.030 + 0.0, FOOT_LIFT)          # x no mundo relativo ao início do passo é somado abaixo
        mx = k * STEP + 0.5 * STEP - 0.030               # quadril na passagem = (k + 0.5) * STEP
        my = FOOT_LIFT

        def lag3(v0, vm, v1):
            return (v0 * (q - qm) * (q - 1) / ((0 - qm) * (0 - 1)) + vm * (q - 0) * (q - 1) / ((qm - 0) * (qm - 1))
                    + v1 * (q - 0) * (q - qm) / ((1 - 0) * (1 - qm)))
        ax = lag3(a0[0], mx, a1[0])
        ay = lag3(a0[1], my, a1[1])
        pitch = keysm([(0.0, -phi0), (0.38, -26.0), (0.72, -5.0), (1.0, 18.0)], q)
        sB = shoe_air((ax, ay), pitch) + ('ar',)
    hip = (root, hy)
    legs = {}
    for key, s_ in ((A, sA), (B, sB)):
        poly, ank, contact, fase = s_
        kn, bend, ext = ik_knee(hip, ank)
        legs[key] = dict(poly=[(x - root, y) for x, y in poly], ankle=(ank[0] - root, ank[1]), knee=(kn[0] - root, kn[1]),
                         contact=contact, fase=fase, bend=bend, ext=ext)
    # braços em oposição às pernas; o cotovelo dobra mais na ida para a frente; antebraço atrasa 1,5 quadro
    arms = {}
    for key in 'RL':
        sg = -1 if key == 'R' else 1
        al = sg * ARM_SWING * math.cos(math.pi * tau) - ARM_REST
        al_lag = sg * ARM_SWING * math.cos(math.pi * (tau - 1.5 / T_STEP)) - ARM_REST
        beta = (8.0 + 30.0 * (0.5 + 0.5 * (al_lag + ARM_REST) / max(1e-6, ARM_SWING))) * ELBOW
        a1_, a2_ = math.radians(al), math.radians(al_lag + beta)
        el = (L_UP * math.sin(a1_), -L_UP * math.cos(a1_))
        hand = (el[0] + L_FORE * math.sin(a2_), el[1] - L_FORE * math.cos(a2_))
        arms[key] = dict(el=el, hand=hand, ang=al)
    return dict(tau=tau, k=k, p=p, root=root, hip_y=hy, A=A, B=B, legs=legs, arms=arms)


def pose(tau, th, cx, G, S):
    """Pose pronta para personagem.draw na vista th (graus). O personagem anda no lugar (a câmera acompanha)."""
    c = cycle(tau)
    t = math.radians(th)
    st, ct = math.sin(t), math.cos(t)
    sway = (-1 if c['A'] == 'R' else 1) * SWAY * math.sin(math.pi * c['p'])     # o quadril vai para cima do pé de apoio
    x0 = cx + sway * ct * S

    kd = 0.10 + 0.16 * abs(ct)                       # de frente o passo vem para a câmera: mais profundidade no chão

    rt = c['root'] if WORLD else 0.0

    def pr(fwd, up, lat, xb=None):
        fwd = fwd + rt
        dep = fwd * ct - lat * st
        return ((x0 if xb is None else xb) + (fwd * st + lat * ct) * S, G - up * S + kd * dep * S), dep
    xf_ = cx if FOOT_STAY else x0

    leg_j = {}
    for key in 'RL':
        lat = -HIP_LAT if key == 'R' else HIP_LAT
        L = c['legs'][key]
        kn, _ = pr(L['knee'][0], L['knee'][1], lat, (x0 + xf_) / 2)
        an, dep = pr(L['ankle'][0], L['ankle'][1], lat, xf_)
        if abs(st) >= 0.35:
            shoe = [pr(x, y, lat, xf_)[0] for x, y in L['poly']]
            if st < 0:
                shoe = shoe[::-1]
        else:                                       # de frente: bico vindo para a câmera
            sc = 1.0 + 2.2 * dep
            low = min(y for _, y in L['poly'])
            base, _ = pr(L['ankle'][0], low, lat, xf_)
            w, h = 0.036 * S * sc, (0.030 + 0.5 * (L['ankle'][1] - ANK[1])) * S * sc
            shoe = [(base[0] + w * math.cos(math.pi * i / 20), base[1] - h * math.sin(math.pi * i / 20)) for i in range(21)]
        sole = (an[0], max(y for _, y in shoe))
        leg_j[key] = dict(kn=kn, ankle=an, shoe=shoe, sole=sole)
    arm_rel = {}
    for key in 'RL':
        a = c['arms'][key]
        out = 0.012 * (1 if key == 'L' else -1) * ct          # de frente o braço abre um pouco para fora
        arm_rel[key] = dict(el=((a['el'][0] * st + out * 0.5) * S, (-a['el'][1] + kd * a['el'][0] * ct) * S),
                            hand=((a['hand'][0] * st + out) * S, (-a['hand'][1] + kd * a['hand'][0] * ct) * S))
    tw = TWIST * (1 if c['A'] == 'R' else -1) * math.cos(math.pi * c['p'])          # ombro contra o quadril
    x0w = x0 + (rt * st * S)
    hip_tilt = HIP_TILT_W * (1 if c['A'] == 'R' else -1) * math.sin(math.pi * c['p'])
    P = dict(th=th % 360, hth=th % 360, G=G, x=x0w, hip=c['hip_y'] - rt * kd * ct, lean=LEAN, twist=tw, hip_tilt=hip_tilt, sh_tilt=-0.7 * hip_tilt,
             feet={k: leg_j[k]['sole'] for k in 'RL'}, hands={k: (x0, G) for k in 'RL'}, leg_j=leg_j, arm_rel=arm_rel,
             squash=1.0 + keysm([(0, 0.0), (0.25, -0.008), (0.5, 0.0), (0.75, 0.004), (1.0, 0.0)], c['p']),
             expr='neutral', look=(0, 0), boil=1.5)
    return P, c


# ----------------------------------------------------------------- andar DE FRENTE e 3/4, com perspectiva (v1)
SWAY_F = 0.009              # balanço lateral do corpo para cima do pé de apoio (em S; ~3% da largura dos ombros para cada lado... medido na folha)
HIP_TILT = 4.0              # graus: o lado da perna livre cai
SH_TILT = 3.0               # graus: o ombro inclina ao contrário


def dir_mundo(th):
    """Direções no chão (x para a direita da tela, y para longe da câmera): para onde ele anda e o lado esquerdo dele."""
    t = math.radians(th)
    return (math.sin(t), -math.cos(t)), (math.cos(t), math.sin(t))


def pose_persp(tau, th, cx, G, S, D, Hc, off=0.0):
    """Mesmo ciclo do perfil (passo de 12 quadros), projetado com perspectiva de verdade.
    D = distância da câmera à raiz (em S), Hc = altura da câmera acima do chão dele (em S).
    A raiz (ponto no chão embaixo do quadril) cai em (cx, G) na escala 1; quem chama aplica a escala f/D.
    Um ponto a 'dep' para a câmera fica D/(D-dep) vezes maior: o pé que avança DESCE e cresce, o de trás sobe e encolhe."""
    c = cycle(tau)
    t = math.radians(th)
    st, ct = math.sin(t), math.cos(t)
    p = c['p']
    lado = -1 if c['A'] == 'R' else 1                    # lado do pé de apoio (R = direita dele = -lat)
    sw = lado * SWAY_F * math.sin(math.pi * p ** 0.8)    # o corpo vai para cima do pé de apoio (máximo entre a descida e a passagem): S suave
    hip_f = 0.350 - 0.012 * math.cos(2 * math.pi * (p - 0.25))        # de frente: mais baixo na descida, mais alto na subida (2,5% da altura)
    hip_y = c['hip_y'] + (hip_f - c['hip_y']) * abs(ct)
    x0 = cx + sw * ct * S

    def pr(fwd, up, lat):
        dep = fwd * ct - lat * st
        k = D / max(0.5, D - dep)
        return (cx + ((off + fwd * st + lat * ct) * k - off) * S, G - Hc * S + (Hc - up) * k * S), dep, k      # off = raiz fora do eixo da câmera

    leg_j = {}
    for key in 'RL':
        lat = (-HIP_LAT if key == 'R' else HIP_LAT) * (1.0 - 0.58 * abs(ct))   # de frente os pés pisam perto da linha do meio (vão de ~40% do quadril), sem cruzar
        L = c['legs'][key]
        sdl = -1 if key == 'R' else 1
        ar = L['fase'] == 'ar'
        qa = max(0.0, min(1.0, (p - T_OFF) / (1 - T_OFF))) if ar else 0.0
        low0 = min(y for _, y in L['poly'])
        alvo = 0.041 * math.sin(math.pi * qa) ** 0.7 if ar else 0.0          # arco do pé livre: o ponto mais baixo do sapato fica a 12% da perna do chão na passagem
        sobe = max(0.0, alvo - low0) if ar else 0.0                          # (nunca raspa: sobe logo depois que a ponta descola e desce para o contato)
        kn = pr(L['knee'][0], L['knee'][1] + sobe * 0.35, lat + sw * 0.55)[0]
        kn = (kn[0] + sdl * ct * (0.004 + 0.00030 * L['bend'] + 0.25 * sobe) * S, kn[1])   # joelho dobrando para a câmera: aparece como uma leve quina para fora
        an, dep, k = pr(L['ankle'][0], L['ankle'][1] + sobe, lat)
        k_shoe = k * (1.0 - 0.10 * math.sin(math.pi * qa)) if ar else k        # o pé livre fica um pouco menor na passagem
        if abs(st) >= 0.35:
            shoe = [pr(x, y + sobe, lat)[0] for x, y in L['poly']]
            if st < 0:
                shoe = shoe[::-1]
        else:                                           # de frente: bico vindo para a câmera
            low = min(y for _, y in L['poly'])
            toe, heel = L['poly'][4], L['poly'][0]
            pitch = math.atan2(toe[1] - heel[1], toe[0] - heel[0])      # > 0 bico para cima (mostra a sola), < 0 calcanhar para cima
            base = pr(L['ankle'][0] + 0.035, low + sobe, lat)[0]
            w = 0.036 * S * k_shoe
            h = (0.030 + 0.95 * FOOT_L * abs(math.sin(pitch))) * S * k_shoe      # bico levantado mostra a sola; calcanhar levantado mostra o peito do pé
            shoe = [(base[0] + w * math.cos(math.pi * i / 20), base[1] - h * math.sin(math.pi * i / 20)) for i in range(21)]
            an = (an[0], min(an[1], base[1] - 0.6 * h))
        sole = (an[0], max(y for _, y in shoe))
        leg_j[key] = dict(kn=kn, ankle=an, shoe=shoe, sole=sole, k=k, livre=ar, qa=qa, folga=(low0 + sobe) if ar else 0.0)
    arm_rel = {}
    hs = c['hip_y'] + 0.22                              # altura do ombro (em S)
    for key in 'RL':
        a = c['arms'][key]
        sd = 1 if key == 'L' else -1
        fw = a['hand'][0]
        k_h = D / max(0.5, D - fw * ct)
        k_e = D / max(0.5, D - a['el'][0] * ct)
        dentro = -sd * 0.10 * abs(fw) * ct              # a mão vai LEVEMENTE para o centro quando sai do lado do corpo (igual dos dois lados)
        ex = a['el'][0] * st + sd * 0.030 * ct + dentro * 0.4          # o braço desce por FORA da silhueta do tronco (3-6% da largura)
        hx_ = fw * st + sd * 0.044 * ct + dentro
        ey = (Hc - (hs + a['el'][1])) * k_e - (Hc - hs)
        hy = (Hc - (hs + a['hand'][1])) * k_h - (Hc - hs) + 0.10 * fw * ct                # em escorço a mão da frente DESCE e a de trás sobe
        arm_rel[key] = dict(el=(ex * S, ey * S), hand=(hx_ * S, hy * S))
    tw = 5.0 * (1 if c['A'] == 'R' else -1) * math.cos(math.pi * p)          # ombro contra o quadril
    livre = -lado                                                            # lado da perna livre
    P = dict(th=th % 360, hth=th % 360, G=G, x=x0, hip=hip_y, lean=LEAN * abs(st), twist=tw,
             hip_tilt=livre * HIP_TILT * math.sin(math.pi * p) * abs(ct), sh_tilt=-livre * SH_TILT * math.sin(math.pi * p) * abs(ct),
             feet={k_: leg_j[k_]['sole'] for k_ in 'RL'}, hands={k_: (x0, G) for k_ in 'RL'}, leg_j=leg_j, arm_rel=arm_rel,
             squash=1.0 + keysm([(0, 0.0), (0.25, -0.008), (0.5, 0.0), (0.75, 0.004), (1.0, 0.0)], p),
             expr='neutral', look=(0, 0), boil=1.5)
    return P, c
