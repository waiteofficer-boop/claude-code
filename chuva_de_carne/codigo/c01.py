"""PLANO C1 (0,00-4,80 s) GANCHO: "Em mil oitocentos e setenta e seis, choveu CARNE do céu... e alguém PROVOU."
Elad no quintal dos Crouch, close (rosto no terço de cima).
PRINCÍPIOS:
- ANTECIPAÇÃO: no "seis..." o braço desce e vai para trás e o corpo encolhe antes de apontar para o céu.
- ARCO + SMEAR: o braço sobe girando no ombro (o ombro sobe junto) em arco; o desenho mais rápido é o smear.
- FOLLOW-THROUGH: o dedo passa do ponto e assenta; o topete vai junto.
- SQUASH & STRETCH: o bife cai na cabeça dele no "céu" e o corpo achata.
- TIMING: segura 4 desenhos de cara séria com o bife na cabeça (a pausa faz a piada).
- EXAGERO: no "PROVOU" o olho salta (take) e a cara fica verde de nojo.
- APELO: as mãos sobem abertas em V, palmas para a frente."""
import carne_base as CB
import plano_gen as PGN
import atua as AT

G = PGN.G
T0, T1 = 0.0, 4.80
XE, ZE = 0.0, 1.6
FEET = {'R': (540.0 - 74.0, G), 'L': (540.0 + 44.0, G)}
REST = {'R': (-4.0, 12.0), 'L': (4.0, 12.0)}
B = dict(th=30.0, hth=26.0, lean=0.0, hip_tilt=0.0, sh_tilt=0.0, head_dy=0.0, htilt=0.0, squash=1.0, shrug=0.0, brow_up=0.0, curl_lag=0.0,
         arm_fk=dict(REST), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'lado', 'L': 'lado'}, expr='neutral')
KEYS = AT.filled([
    (0.00, dict(B, arm_fk={'R': (-20.0, 105.0), 'L': (4.0, 14.0)}, hand_shape={'R': 'open', 'L': 'lado'}, lean=5.0, htilt=-3.0)),   # "em mil..." gesto aberto
    (0.83, dict(arm_fk={'R': (-17.0, 100.0), 'L': (4.0, 15.0)}, lean=4.0)),
    (1.58, dict(arm_fk={'R': (-38.0, 22.0), 'L': (2.0, 18.0)}, squash=0.95, head_dy=16.0, htilt=2.0, hand_shape={'R': 'fist', 'L': 'lado'}, brow_up=-0.1)),  # ANTECIPAÇÃO
    (2.08, dict(arm_fk={'R': (-40.0, 24.0), 'L': (2.0, 18.0)}, squash=0.94, head_dy=17.0)),                                      # segura
    (2.17, dict(arm_fk={'R': (-118.0, 40.0), 'L': (2.0, 18.0)}, squash=1.02, lean=6.0, hand_shape={'R': 'point', 'L': 'lado'})), # SMEAR
    (2.25, dict(arm_fk={'R': (-166.0, 30.0), 'L': (2.0, 18.0)}, squash=1.05, lean=8.0, head_dy=2.0, htilt=-6.0, brow_up=0.35, look=(0.0, -0.9))),  # "CARNE": aponta o céu
    (2.33, dict(arm_fk={'R': (-173.0, 36.0), 'L': (2.0, 18.0)}, squash=1.07, curl_lag=-0.5)),                                   # passa do ponto
    (2.42, dict(arm_fk={'R': (-163.0, 26.0), 'L': (2.0, 18.0)}, squash=1.02, curl_lag=0.35)),                                   # volta
    (2.50, dict(arm_fk={'R': (-167.0, 29.0), 'L': (2.0, 18.0)}, squash=1.04, curl_lag=0.0)),                                    # assenta
    (3.08, dict(arm_fk={'R': (-165.0, 28.0), 'L': (2.0, 17.0)})),
    (3.17, dict(squash=0.86, head_dy=26.0, arm_fk={'R': (-120.0, 60.0), 'L': (6.0, 20.0)}, blink=1.0, look=(0.0, 0.0), brow_up=-0.2)),  # PLAFT: bife na cabeça
    (3.25, dict(squash=1.03, head_dy=4.0, blink=0.0, arm_fk={'R': (-60.0, 80.0), 'L': (6.0, 20.0)})),
    (3.33, dict(squash=1.0, head_dy=0.0, arm_fk=dict(REST), hand_shape={'R': 'lado', 'L': 'lado'}, lid=(0.42, 0.0, 0.2), htilt=0.0, th=20.0, hth=10.0)),  # cara de nada
    (3.75, dict(lid=(0.42, 0.0, 0.2))),                                                                                         # SEGURA
    (3.92, dict(squash=0.92, head_dy=14.0, arm_fk={'R': (10.0, 120.0), 'L': (-10.0, -120.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, lid=None)),  # antecipação do take
    (4.08, dict(squash=1.12, head_dy=-30.0, arm_fk={'R': (-78.0, -84.0), 'L': (78.0, 84.0)}, sh_up={'R': (0.0, 30.0), 'L': (0.0, 30.0)},
                hand_shape={'R': 'open', 'L': 'open'}, expr='shock', faceTint='#c9e6a0', mouth='BIG')),                          # "PROVOU": take
    (4.25, dict(squash=1.06, head_dy=-16.0, arm_fk={'R': (-74.0, -80.0), 'L': (74.0, 80.0)})),
    (4.80, dict(squash=1.04)),
])


def extra(tl, e):
    i = int(round(tl * 12))
    d = {}
    if i in (26, 49): d['smear_k'] = True
    if i in (49, 50): d.update(pop=1.0, pop_st=0.55, spike=0.8)          # olho salta (o aro fica cor de pele)
    elif i in (51, 52): d.update(pop=0.6, pop_st=0.75, spike=0.6)
    elif i >= 53: d.update(eye_sq=0.2, spike=0.4)
    return d


def fx(f, tl, shot, info):
    a = info['actors'].get('elad'); L = []
    if not a: return L
    top = shot.to_screen(f, a, (a['head'][0] - 0.01 * PGN.PG.S, a['head'][1] - 0.118 * PGN.PG.S))
    r = 30 * a['z'] * 2.2
    if 2.95 <= tl < 3.17:
        L.append(PGN.sif.group(CB.bife(top[0] + 30, top[1] - (3.17 - tl) * 3400, r, tl * 6, 21)))
    elif 3.17 <= tl < 4.10:
        L.append(PGN.sif.group(CB.bife(top[0], top[1] + 6 * a['z'], r, 0.2, 21, sq=0.6 if tl < 3.3 else 0.25)))
    elif tl >= 4.10:                                                   # no take o bife pula e sai voando
        k = tl - 4.10
        L.append(PGN.sif.group(CB.bife(top[0] - 600 * k, top[1] - 900 * k + 2200 * k * k, r, 0.2 + k * 12, 21)))
    return L


def cam(tl):
    k = PGN.ease(tl / 0.8)
    return dict(pos=[0.25 * (1 - k), 1.36, ZE + 2.9 - 0.6 * k], look=[0.05, 1.10, ZE])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 0.05:
        PGN.stamp_text(im, '1876', 540, 1250, 120, t - 0.05, rot=-5, bg=(250, 244, 226))
    if 3.14 <= t < 3.7:
        PGN.comic(im, 'PLAFT!', 240, 360, 90, t - 3.14)
    return im


SHOT = PGN.Shot('c01', 0, T0, T1, cam, main='elad',
                actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=KEYS, feet=FEET, seed=1, talk=True, extra=extra)], fx=fx, overlay=over)

if __name__ == '__main__':
    SHOT.run()
