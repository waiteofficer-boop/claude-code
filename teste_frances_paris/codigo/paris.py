"""TESTE DO CANAL DE FRANCÊS: 14,4 s numa gare de Paris (estilo Gare de Lyon), 1080x1920, 24 qps.
Cenário 3D em three.js (v2d/paris_cen.html) com sol de verdade; Elad e o guarda são DESENHADOS DE NOVO EM CADA QUADRO
(24 desenhos por segundo, traço que treme a cada desenho, sem recorte/rig de imagem): a pose de cada quadro sai da tabela
de atuação abaixo + os ciclos de passo/corrida + a boca por sílaba do francês. Sombra do sol projetada no chão (luz.py).
Sem áudio: a boca segue os tempos de palavra que o diretor mandou (o áudio ElevenLabs em francês é juntado no PC)."""
import sys, os, math
sys.path[:0] = ['.', 'kit']
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import plano_gen as PGN
import jk_base as B
import elenco_jim as EL                  # registra o estilo 'guarda' (quepe, rosto comprido)
import atua as AT
import walk_v4 as WV
import personagem as PG
import luz as LZ
import elad_style as ES2

PGN.PAGE = 'paris_cen.html'
G = PGN.G
T1 = 14.4
ease = PGN.ease

# ---------------------------------------------------------------- o guarda de Paris: quepe, bigode de GUIDÃO, peito estufado
PGN.clone_style('guarda', 'gardien', stache_kind='handlebar', stache_sc=1.45, stache='#2a1e14', brow_w=1.9)
for mod in (EL.EC.C5.BELT,):
    mod['gardien'] = ('#141a30', '#d8b048')
EL.EC.C5.SEM_VINCO.add('gardien')
WV.PERS['gardien'] = dict(WV.PERS['cutlar'])

# ---------------------------------------------------------------- falas (tempos do diretor) e boca por sílaba
# visema por letra: E (larga), A (aberta), O (redonda), U (bico), M (fechada M/B/P), B (GRITO)
FALAS = {
    'elad': [('Excusez-moi', 0.40, 1.24, 'EUUEEMUA', 'Excuse me'), ('où', 1.68, 1.80, 'U', 'where'), ('est', 1.82, 1.94, 'E', 'is'),
             ('le', 1.96, 2.12, 'EE', 'the'), ('train', 2.18, 2.42, 'UEE', 'train'), ('pour', 2.50, 2.64, 'MU', 'for'),
             ('Paris ?', 2.68, 2.96, 'MAAE', 'Paris?'), ('Merci !', 9.86, 10.22, 'MEEE', 'Thank you!')],
    'gardien': [('Quai', 5.04, 5.20, 'EE', 'Platform'), ('trois.', 5.24, 5.50, 'UAA', 'three.'), ('Tout', 6.12, 6.24, 'UU', 'Straight'),
                ('droit,', 6.26, 6.50, 'UAA', 'ahead,'), ('puis', 6.92, 7.08, 'MUE', 'then'), ('à', 7.12, 7.20, 'A', 'to the'),
                ('gauche.', 7.22, 7.52, 'OOU', 'left.'), ('Vite !', 11.40, 11.62, 'BBE', 'Quick!'), ('Il', 12.04, 12.16, 'E', 'It'),
                ('part', 12.18, 12.36, 'MAA', 'leaves'), ('dans', 12.38, 12.48, 'A', 'in'), ('deux', 12.50, 12.60, 'U', 'two'),
                ('minutes !', 12.62, 12.94, 'MEUE', 'minutes!')],
}
PEDACOS = [('elad', [0]), ('elad', [1, 2, 3, 4]), ('elad', [5, 6]), ('gardien', [0, 1]), ('gardien', [2, 3]), ('gardien', [4, 5, 6]), ('elad', [7]),
           ('gardien', [7]), ('gardien', [8, 9, 10]), ('gardien', [11, 12])]


def boca(nome, t):
    """(mouth, jaw) do desenho no tempo t"""
    for w, a, b, vis, _ in FALAS[nome]:
        if a - 0.04 <= t < b:
            u = (t - a + 0.04) / (b - a + 0.04)
            v = vis[min(len(vis) - 1, int(u * len(vis)))]
            if v == 'B': return 'BIG', 0.85
            if v == 'M': return 'M', 0.0
            return v, {'A': 0.45, 'O': 0.35, 'E': 0.22, 'U': 0.12}[v]
    return None, 0.0


def falando(nome, t, folga=0.15):
    return any(a - folga <= t < b + folga for _, a, b, _, _ in FALAS[nome])


# ---------------------------------------------------------------- posições no mundo
XG = 0.62                     # o guarda fica parado (um pouco atrás: ele é bem mais alto)
XE_STOP = -0.50               # o Elad chega até aqui
Z0 = 0.0


# ---------------------------------------------------------------- ciclos (passinhos / corrida) desenhados quadro a quadro
def ciclo(st, pers, th):
    def setup():
        old = WV.PERS.get(st); WV.PERS[st] = pers; WV.setup(st)
        if old is not None: WV.PERS[st] = old
        return WV.WK.T_STEP, WV.WK.STEP * PG.S / PGN.PPM
    T, adv = setup()
    def pose(tau):
        setup()
        P, c = WV.pose_at(st, tau, th)
        keep = {k: P[k] for k in ('hip', 'hands', 'feet', 'leg_j', 'hip_abs', 'hands_abs', 'lean', 'sh_tilt', 'hip_tilt', 'twist', 'arm_ang', 'arm_reach', 'elbow_pref', 'knee_pref') if k in P}
        keep['th'] = th
        return keep
    return T, adv, pose


PASSO = dict(adj='passinho ansioso', step=0.25, T=12, bob=1.4, sway=0.012, tilt=4.0, lift=1.3, arm=10, elbow=1.0, lean=6.0, twist=5)
CORRE = dict(adj='correria desengonçada', step=0.90, T=7, bob=3.4, sway=0.020, tilt=6.0, lift=3.6, arm=48, elbow=1.5, lean=14.0, twist=12)
T_W0, N_PASSOS = 0.10, 4
TP, ADV_P, POSE_P = ciclo('elad', PASSO, 62.0)
T_W1 = T_W0 + N_PASSOS * TP / 24.0                # fim dos passinhos
XE0 = XE_STOP - N_PASSOS * ADV_P
T_RUN = 12.38                                      # sai correndo (depois de virar)
TR, ADV_R, POSE_R = ciclo('elad', CORRE, -72.0)


def xe(tl):
    if tl < T_W0: return XE0
    if tl < T_W1: return XE0 + (tl - T_W0) * 24.0 / TP * ADV_P
    if tl < T_RUN: return XE_STOP
    k = (tl - T_RUN) * 24.0 / TR
    return XE_STOP - k * ADV_R * min(1.0, 0.45 + 0.55 * k)    # arranca (acelera nos 2 primeiros passos)


# ---------------------------------------------------------------- TABELA DE ATUAÇÃO: Elad (à esquerda, virado pra direita)
EB = B.elad_base(th=62.0, hth=58.0, hip=B.HIP0, expr='sad', look=(0.6, -0.1), arm_fk={'R': (70.0, 55.0), 'L': (8.0, 20.0)},
                 hand_shape={'R': 'fist', 'L': 'relax'}, brow_up=0.6)
KE = AT.filled([
    (0.00, dict(EB)),
    (2.30, dict(expr='sad', squash=0.97, head_dy=4.0, lean=4.0)),                                       # para (assenta)
    (2.42, dict(squash=1.02, head_dy=-3.0)),
    # 2,4-4,8: na ponta do pé, estica o braço mostrando a passagem pro guarda
    (2.62, dict(squash=1.07, head_dy=-12.0, lean=-4.0, arm_fk={'R': (118.0, 8.0), 'L': (-10.0, 30.0)}, look=(0.7, -0.6), brow_up=0.9, htilt=-6.0, expr='happy')),
    (3.30, dict(squash=1.08, head_dy=-14.0, arm_fk={'R': (122.0, 4.0), 'L': (-12.0, 34.0)}, htilt=-4.0)),
    (4.20, dict(squash=1.07, head_dy=-12.0, arm_fk={'R': (116.0, 10.0), 'L': (-10.0, 30.0)}, htilt=-7.0)),
    (4.70, dict(squash=1.00, head_dy=0.0, lean=0.0, arm_fk={'R': (60.0, 70.0), 'L': (8.0, 20.0)}, look=(0.8, -0.3), brow_up=0.4, htilt=0.0, expr='neutral')),
    # 4,8-7,6: segue o dedo do guarda: longe à direita ("tout droit") e depois varre pra esquerda ("à gauche"), boca aberta
    (5.90, dict(look=(0.7, -0.2), hth=58.0)),
    (6.30, dict(look=(1.0, -0.55), hth=70.0, htilt=-8.0, expr='shock', brow_up=0.7, head_dy=-4.0)),
    (6.80, dict(look=(1.0, -0.60), hth=72.0, htilt=-9.0)),
    (7.15, dict(look=(-0.2, -0.3), hth=20.0, htilt=4.0)),
    (7.55, dict(look=(-1.0, -0.2), hth=-35.0, htilt=8.0, head_dy=2.0)),
    (8.00, dict(look=(-0.9, -0.1), hth=-30.0, htilt=6.0)),
    # 7,6-10,5: alívio (solta o ar, balança a cabeça), reverência no "Merci !"
    (8.40, dict(look=(0.6, -0.2), hth=58.0, htilt=0.0, expr='happy', brow_up=0.3, squash=0.95, head_dy=6.0)),
    (8.70, dict(squash=1.01, head_dy=-2.0)),
    (9.60, dict(squash=1.00, head_dy=0.0)),
    (9.80, dict(lean=-4.0, hip=B.HIP0, head_dy=-4.0, arm_fk={'R': (40.0, 90.0), 'L': (30.0, 95.0)}, hand_shape={'R': 'fist', 'L': 'open'})),   # antecipa
    (10.10, dict(lean=58.0, hip=B.HIP0 * 0.90, head_dy=44.0, htilt=16.0, look=(0.4, 0.9), expr='happy', blink=1.0, arm_fk={'R': (35.0, 110.0), 'L': (-30.0, 20.0)}, hand_shape={'R': 'open', 'L': 'relax'})),  # REVERÊNCIA (mão no peito, olho fechado)
    (10.40, dict(lean=60.0, hip=B.HIP0 * 0.90, head_dy=46.0, blink=1.0)),
    (10.75, dict(lean=-4.0, hip=B.HIP0, head_dy=-4.0, htilt=0.0, blink=0.0, look=(0.6, -0.2), arm_fk={'R': (60.0, 70.0), 'L': (8.0, 20.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),
    (11.00, dict(lean=0.0, head_dy=0.0)),
    # 11,2-12,1: "Vite !": olha o relógio lá em cima e TAKE (olho saltando)
    (11.30, dict(look=(0.4, -1.0), hth=40.0, htilt=-6.0)),
    (11.50, dict(squash=0.90, head_dy=12.0, expr='sad', arm_fk={'R': (30.0, 100.0), 'L': (25.0, 100.0)})),          # encolhe (antecipação)
    (11.62, dict(squash=1.14, head_dy=-16.0, expr='shock', pop=0.95, spike=1.0, brow_up=1.0, arm_fk={'R': (-60.0, -35.0), 'L': (60.0, 35.0)}, hand_shape={'R': 'open', 'L': 'open'})),  # TAKE
    (11.72, dict(squash=0.96, head_dy=4.0, pop=0.6, spike=0.8)),
    (11.85, dict(squash=1.03, head_dy=-4.0, pop=0.35, spike=0.6)),
    (12.10, dict(squash=1.00, head_dy=0.0, pop=0.2, spike=0.4, look=(-0.8, 0.0), hth=-40.0)),
    (12.38, dict(th=-72.0, hth=-72.0, look=(-1.0, 0.0), expr='shock', pop=0.0, spike=0.3)),
    (T1, dict()),
])


def elad_extra(tl, e):
    o = {}
    if T_W0 <= tl < T_W1:                                  # passinhos: perna e quadril do ciclo, braço da passagem balança
        o.update(POSE_P((tl - T_W0) * 24.0 / TP))
        f = int(round(tl * 24))
        o['arm_fk'] = {'R': (70.0 + 14.0 * math.sin(f * 1.1), 55.0 + 18.0 * math.sin(f * 1.1 + 0.8)), 'L': (8.0 + 6 * math.sin(f * 0.8), 20.0)}
        o['hth'] = 58.0
    if tl >= T_RUN:                                         # corre: o ciclo de corrida manda nas pernas e nos braços
        o.update(POSE_R((tl - T_RUN) * 24.0 / TR)); o['arm_fk'] = {}; o['hth'] = -72.0
    m, jaw = boca('elad', tl)
    if m:
        o['mouth'] = m; o['jaw'] = jaw
    elif not falando('elad', tl):
        if 5.9 <= tl < 7.9: o['mouth'] = 'O'; o['jaw'] = 0.30          # boca aberta seguindo o dedo
        elif not (8.3 <= tl < 11.4): o['mouth'] = 'M'; o['jaw'] = 0.0    # (no alívio: boca da expressão = sorriso)
    if 2.62 <= tl < 4.6:                                    # na ponta do pé: tremidinha de equilíbrio (cada desenho diferente)
        f = int(round(tl * 24)); o['htilt'] = e.get('htilt', 0.0) + 1.5 * math.sin(f * 2.3)
    if 7.6 <= tl < 9.6:                                     # balança a cabeça aliviado (sim, sim)
        o['head_dy'] = e.get('head_dy', 0.0) + 5.0 * math.sin((tl - 7.6) * 2 * math.pi * 2.2)
    ph = (tl + 0.7) % 3.1
    if ph < 0.09 and not (11.5 <= tl < 12.0):
        o['blink'] = 1.0
    o['boil'] = 3.0
    return o


# ---------------------------------------------------------------- TABELA DE ATUAÇÃO: guarda (à direita, virado pra esquerda)
GB = B.base(-60.0, twist=0.0, expr='smug', look=(-0.6, 0.1), hip=B.HIP0 * 1.0, arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'})
EAR = {'R': (138.0, 136.0)}          # mão em concha na orelha (achado na varredura)
STA = {'R': (90.0, 142.0)}            # mão no bigode
KG = AT.filled([
    (0.00, dict(GB)),
    (0.70, dict(GB)),
    # 0-2,4: se abaixa pro Elad com a mão em concha na orelha
    (1.10, dict(lean=22.0, head_dy=14.0, htilt=10.0, hip=B.HIP0 * 0.92, arm_fk={'R': EAR['R'], 'L': (6.0, -14.0)}, hand_shape={'R': 'open', 'L': 'relax'}, look=(-0.7, 0.4), expr='neutral', brow_up=0.3)),
    (2.20, dict(lean=24.0, head_dy=16.0, htilt=12.0)),
    # 2,4-4,8: alisa o bigode e balança a cabeça, sabido
    (2.60, dict(lean=4.0, head_dy=0.0, htilt=0.0, hip=B.HIP0, arm_fk={'R': STA['R'], 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'}, expr='smug', look=(-0.7, -0.1), blink=0.45)),
    (4.50, dict(lean=2.0)),
    # 4,8-7,6: antecipa e aponta longe ("tout droit"), depois varre o braço pra esquerda ("à gauche")
    (4.85, dict(lean=-6.0, squash=0.96, head_dy=6.0, blink=0.0, arm_fk={'R': (-40.0, 120.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, expr='neutral')),
    (5.04, dict(lean=0.0, squash=1.03, head_dy=-4.0, arm_fk={'R': (-150.0, 30.0)}, hand_shape={'R': 'point'}, brow_up=0.5)),          # "Quai trois": dedo pra cima
    (5.60, dict(squash=1.0, head_dy=0.0, arm_fk={'R': (-145.0, 35.0)})),
    (5.85, dict(lean=8.0, squash=0.95, head_dy=6.0, twist=10.0, hth=-30.0, arm_fk={'R': (40.0, 100.0)}, hand_shape={'R': 'fist'})),     # antecipa (gira o tronco)
    (6.12, dict(lean=-6.0, squash=1.04, head_dy=-6.0, twist=30.0, hth=10.0, arm_fk={'R': (-118.0, 4.0), 'L': (20.0, 10.0)}, hand_shape={'R': 'point'}, look=(0.9, -0.4))),  # TOUT DROIT (longe)
    (6.24, dict(arm_fk={'R': (-126.0, -4.0), 'L': (22.0, 10.0)})),                                                                     # passa do ponto
    (6.40, dict(arm_fk={'R': (-120.0, 2.0), 'L': (20.0, 10.0)}, squash=1.0, head_dy=0.0)),
    (6.85, dict(arm_fk={'R': (-118.0, 4.0)})),
    (7.10, dict(twist=10.0, hth=-40.0, arm_fk={'R': (-20.0, 20.0)}, look=(-0.3, -0.2))),                                               # varre...
    (7.40, dict(twist=-15.0, hth=-80.0, lean=-4.0, arm_fk={'R': (100.0, 6.0), 'L': (6.0, -14.0)}, look=(-1.0, -0.2))),                    # À GAUCHE
    (7.52, dict(arm_fk={'R': (94.0, 2.0)})),
    # 7,6-10,5: mãos na cintura, peito estufado
    (7.90, dict(twist=0.0, hth=-60.0, lean=-6.0, arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, look=(-0.6, 0.1), expr='smug', squash=1.03)),
    (10.30, dict(lean=-7.0)),
    # 11,2-12,1: "Vite !": aponta o relógio lá em cima
    (11.15, dict(lean=4.0, squash=0.95, head_dy=6.0, arm_fk={'R': (-40.0, 110.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist'}, expr='angry')),
    (11.40, dict(lean=-8.0, squash=1.06, head_dy=-8.0, arm_fk={'R': (-172.0, 4.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'point'}, look=(0.2, -1.0), brow_up=0.8)),
    (11.50, dict(arm_fk={'R': (-178.0, -4.0)})),
    (11.62, dict(arm_fk={'R': (-172.0, 4.0)}, squash=1.02, head_dy=-4.0)),
    (12.00, dict(look=(-0.7, 0.1))),
    # 12,1-14,4: enxota o Elad com a mão
    (12.20, dict(lean=6.0, squash=1.0, head_dy=0.0, arm_fk={'R': (70.0, 60.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'open'}, expr='angry', look=(-1.0, 0.0))),
    (13.60, dict(lean=4.0, arm_fk={'R': (60.0, 70.0)}, expr='smug', look=(-1.0, 0.0))),
    (13.85, dict(lean=-6.0, arm_fk={'R': STA['R'], 'L': (62.0, -84.0)}, hand_shape={'R': 'point'}, squash=1.03, look=(0.0, 0.0), blink=0.45)),   # torce o bigode, satisfeito
    (T1, dict()),
])


def guarda_extra(tl, e):
    o = {}
    f = int(round(tl * 24))
    if 2.6 <= tl < 4.6:                                     # alisa o bigode (a mão desliza de um lado pro outro, cada desenho num lugar) + "hum, hum"
        a1, a2 = STA['R']; s = math.sin((tl - 2.6) * 2 * math.pi * 1.3)
        o['arm_fk'] = {'R': (a1 + 9.0 * s, a2 - 6.0 * s), 'L': (6.0, -14.0)}
        o['head_dy'] = 4.0 * abs(math.sin((tl - 2.6) * 2 * math.pi * 0.9))
        o['htilt'] = 4.0 * math.sin((tl - 2.6) * 2 * math.pi * 0.45)
    if tl >= 13.85:                                         # torce a ponta do bigode (cada desenho num lugar) e balança a cabeça
        a1, a2 = STA['R']; s_ = math.sin((tl - 13.85) * 2 * math.pi * 1.6)
        o['arm_fk'] = {'R': (a1 + 7.0 * s_, a2 - 8.0 * s_), 'L': (62.0, -84.0)}
        o['htilt'] = 5.0 * s_; o['head_dy'] = 3.0 * abs(s_)
    if 12.20 <= tl < 13.6:                                  # enxota: a mão abana pra fora a cada 3 desenhos
        k = (f % 6) / 6.0; s = math.sin(k * 2 * math.pi)
        o['arm_fk'] = {'R': (70.0 + 22.0 * s, 60.0 - 40.0 * s), 'L': (62.0, -84.0)}
        o['htilt'] = 3.0 * s
    m, jaw = boca('gardien', tl)
    if m:
        o['mouth'] = m; o['jaw'] = jaw
    elif not falando('gardien', tl):
        if not (7.8 <= tl < 10.6 or 2.6 <= tl < 4.7): o['mouth'] = 'M'; o['jaw'] = 0.0
    ph = (tl + 1.9) % 3.7
    if ph < 0.09:
        o['blink'] = 1.0
    o['boil'] = 3.0
    return o


# ---------------------------------------------------------------- câmera: viaja e assenta; abre nos dois, vai pro guarda, volta pro Elad, push-in no "Vite !"
def lerp(a, b, k): return [a[i] + (b[i] - a[i]) * k for i in range(len(a))]


CAMS = [  # (t, pos, look, fov)  -> entre um e outro: viagem de 0,3-0,8 s com ease e depois quase parada (deriva lenta)
    (0.00, [-0.62, 1.40, 6.00], [-0.55, 1.20, 0.0], 46.0),     # acompanha os passinhos do Elad...
    (2.20, [-0.10, 1.40, 5.40], [-0.08, 1.22, 0.0], 46.0),     # ...e assenta nos dois
    (4.75, [-0.08, 1.40, 5.30], [-0.06, 1.22, 0.0], 46.0),
    (5.30, [0.25, 1.55, 4.30], [0.22, 1.45, -0.3], 46.0),      # vai pro guarda na resposta (o Elad na borda, seguindo o dedo)
    (9.30, [0.22, 1.55, 4.20], [0.20, 1.45, -0.3], 46.0),
    (9.85, [-0.50, 1.25, 3.70], [-0.45, 1.10, 0.0], 46.0),     # volta pro Elad no "Merci"
    (11.20, [-0.45, 1.25, 3.60], [-0.40, 1.10, 0.0], 46.0),
    (11.42, [0.02, 1.70, 3.40], [0.05, 1.72, -0.3], 46.0),     # PUSH-IN rápido no "Vite !" (dedo no relógio + take do Elad)
    (12.15, [0.00, 1.70, 3.35], [0.03, 1.72, -0.3], 46.0),
    (12.70, [-0.30, 1.40, 5.60], [-0.35, 1.20, 0.0], 46.0),    # abre pra ver o Elad sair correndo pela esquerda
    (T1, [-0.20, 1.40, 5.50], [-0.25, 1.20, 0.0], 46.0),
]
VIAGEM = {5.30: 0.55, 9.85: 0.55, 11.42: 0.22, 12.70: 0.55}   # duração da viagem até cada parada


def cam(tl):
    for (t0, p0, l0, f0), (t1, p1, l1, f1) in zip(CAMS, CAMS[1:]):
        if tl < t1 or t1 == T1:
            dur = VIAGEM.get(t1)
            if dur:                                           # viagem rápida com ease no fim do trecho
                k = ease(min(1.0, max(0.0, (tl - (t1 - dur)) / dur)))
            else:                                             # deriva lenta (quase parada)
                k = min(1.0, max(0.0, (tl - t0) / (t1 - t0)))
            return dict(pos=lerp(p0, p1, k), look=lerp(l0, l1, k), fov=lerp([f0], [f1], k)[0])
    return dict(pos=CAMS[-1][1], look=CAMS[-1][2], fov=CAMS[-1][3])


# ---------------------------------------------------------------- legenda de ensino: francês grande palavra a palavra, inglês menor embaixo
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def fnt(sz): return ImageFont.truetype(FT, sz)
FR_F, EN_F = fnt(84), fnt(48)
COR = {'elad': (255, 255, 255), 'gardien': (160, 210, 255)}


def legenda(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    ped = [(q, [FALAS[q][i] for i in ix]) for q, ix in PEDACOS]
    for j, (quem, ws) in enumerate(ped):
        fim = min(ws[-1][2] + 0.60, ped[j + 1][1][0][1] - 0.06) if j + 1 < len(ped) else ws[-1][2] + 0.6
        if not (ws[0][1] - 0.06 <= t < fim):
            continue
        y = 1590
        larg = [max(d.textlength(w[0], font=FR_F), d.textlength(w[4], font=EN_F)) + 40 for w in ws]
        x = 540 - sum(larg) / 2
        for w, ww in zip(ws, larg):
            if t >= w[1] - 0.05:
                cx = x + ww / 2
                atual = w[1] - 0.05 <= t < w[2] + 0.05
                k = min(1.0, (t - w[1] + 0.05) / 0.10)                 # a palavra entra com um pop
                f1 = fnt(int(84 * (0.72 + 0.28 * k + (0.08 if atual else 0.0))))
                d.text((cx, y), w[0], font=f1, fill=((255, 214, 40) if atual else COR[quem]) + (255,), anchor='ms', stroke_width=8, stroke_fill=(20, 16, 16, 255))
                d.text((cx, y + 62), w[4], font=EN_F, fill=(240, 240, 240, int(240 * k)), anchor='ms', stroke_width=6, stroke_fill=(20, 16, 16, int(255 * k)))
            x += ww
        return [(30, y - 90, 1050, y + 80)]
    return []


# ---------------------------------------------------------------- a passagem na mão do Elad
def passagem(im, shot, qd):
    ai = qd['actors'].get('elad')
    if not ai: return
    hx, hy = shot.to_screen(qd['f'], ai, ai['lim']['R']['hand'])
    z = ai['z']
    d = ImageDraw.Draw(im, 'RGBA')
    f = qd['f']; ang = math.radians(-18 + 10 * math.sin(f * 1.1)) if qd['q'] / 24 < T_W1 else math.radians(-12)
    w, h = 62 * z, 34 * z
    cx, cy = hx + 8 * z * (1 if ai['lim']['R']['hand'][0] >= ai['lim']['R']['el'][0] else -1), hy - 18 * z
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    P = [(cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang)) for x, y in pts]
    d.polygon(P, fill=(246, 236, 206, 255), outline=(28, 20, 18, 255), width=max(2, int(3 * z)))
    m = lambda u, v: (cx + u * w * math.cos(ang) - v * h * math.sin(ang), cy + u * w * math.sin(ang) + v * h * math.cos(ang))
    d.line([m(-0.38, -0.18), m(0.38, -0.18)], fill=(190, 40, 40, 255), width=max(2, int(4 * z)))
    d.line([m(-0.38, 0.12), m(0.20, 0.12)], fill=(60, 50, 50, 200), width=max(1, int(2 * z)))


def over(im, tq, tf, shot, qd):
    passagem(im, shot, qd)
    qd['ov_txt'] = legenda(im, tq)
    return im


ATORES = [
    dict(name='elad', style='elad', XW=xe, ZW=Z0, fk=KE, feet=dict(R=(540.0 - 55.0, G), L=(540.0 + 45.0, G)), seed=1, extra=elad_extra,
         on=lambda tl: xe(tl) > -3.6),
    dict(name='gardien', style='gardien', XW=XG, ZW=Z0 - 0.60, fk=KG, feet=dict(R=(500.0, G), L=(585.0, G)), seed=7, extra=guarda_extra),
]
SHOT = PGN.Shot('paris', 0, 0.0, T1, cam, main=None, actors=ATORES, overlay=over)
SHOT.uns = True
SHOT.luz = dict(LZ.PADRAO, sol=(-0.80, -0.60), quente=(1.10, 1.02, 0.90), fria=(0.76, 0.74, 0.90), somb_a=0.55, somb_shear=1.0)

if __name__ == '__main__':
    print(SHOT.run())
