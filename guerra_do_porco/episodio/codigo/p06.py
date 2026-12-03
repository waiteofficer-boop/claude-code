"""PLANO 6 (21,6-32,7 s): a briga cresce.
6a (21,6-27,1) ACAMPAMENTO AMERICANO: Pickett e os soldados. POSE A POSE: os soldados marcham em poses-chave e PARAM JUNTOS (23,6 s);
   ANTECIPAÇÃO + ARCO: o Pickett ergue o punho no "a briga cresceu" (22,04 s); carimbos "461 SOLDADOS" e "14 CANHÕES".
6b (27,1-32,7) PRAIA: navios ingleses. EASE IN/OUT + ARCOS: a câmera passa pelos navios devagar-rápido-devagar e desce até o Hornby;
   SQUASH/STRETCH: o Hornby estufa o peito no "2 mil homens"; carimbos "5 NAVIOS", "70 CANHÕES", "+2.000 HOMENS"."""
import math
import plano_gen as PGN
import atua as AT

G = PGN.G


# ---------------- 6a ----------------
T0A, T1A = 21.6, 27.1
STOP = 23.60


def march(tl, t0, seed, th=18.0):
    """Soldado marcha no lugar (passo a cada 4 desenhos) até STOP; depois, sentido (para junto, assenta em 3 desenhos)."""
    t = tl + t0
    i = int(round(tl * 12))
    base = dict(th=th, hth=th, x=540.0, lean=0.0, squash=1.0, expr='neutral', mouth='M', look=(0.2, 0.0), brow_up=0.0,
                hand_shape={'R': 'fist', 'L': 'fist'}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)})
    fR, fL = (540.0 - 50.0, G), (540.0 + 40.0, G)
    if t < STOP:
        ph = (i + seed) % 8                          # 8 desenhos = 2 passos
        up = [0, 22, 34, 22, 0, 0, 0, 0][ph]
        up2 = [0, 0, 0, 0, 0, 22, 34, 22][ph]
        sw = [-1, -0.5, 0, 0.5, 1, 0.5, 0, -0.5][ph]
        base.update(feet={'R': (fR[0], G - up), 'L': (fL[0], G - up2)}, arm_fk={'R': (22.0 * sw, 18.0), 'L': (22.0 * sw, -18.0)},
                    squash=1.0 + 0.02 * (up + up2) / 34.0, hip_tilt=4.0 * sw, sh_tilt=-4.0 * sw)
    else:
        r = int(round((t - STOP) * 12))
        sq = {0: 0.95, 1: 1.03, 2: 0.99}.get(r, 1.0)      # PARAM JUNTOS e assentam
        base.update(feet={'R': fR, 'L': fL}, arm_fk={'R': (-4.0, 6.0), 'L': (4.0, -6.0)}, squash=sq, hand_shape={'R': 'lado', 'L': 'lado'},
                    look=(0.0, 0.0))
    return base


def sold(name, style, XW, ZW, seed):
    return dict(name=name, style=style, XW=XW, ZW=ZW, feet={'R': (490.0, G), 'L': (580.0, G)}, seed=seed,
                extra=lambda tl, e, s=seed: march(tl, T0A, s))


FEETP = {'R': (540.0 - 66.0, G), 'L': (540.0 + 50.0, G)}
BP = dict(th=22.0, hth=26.0, x=540.0, lean=0.0, squash=1.0, head_dy=0.0, htilt=0.0, hip_tilt=3.0, sh_tilt=-4.0, brow_up=0.0, expr='angry', mouth='M',
          look=(0.0, 0.0), arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'fist'})
KP = [
    (0 / 12, dict(BP)),                                                                                   # mãos na cintura
    (4 / 12, dict(arm_fk={'R': (-20.0, 40.0), 'L': (62.0, -84.0)}, squash=0.95, head_dy=10.0, lean=-3.0)),  # ANTECIPAÇÃO: o punho desce
    (5 / 12, dict(arm_fk={'R': (-60.0, 60.0), 'L': (62.0, -84.0)}, squash=1.0, head_dy=2.0)),                     # breakdown: o cotovelo sobe primeiro (arco)
    (7 / 12, dict(arm_fk={'R': (-150.0, 30.0), 'L': (62.0, -84.0)}, sh_up={'R': (4.0, 24.0), 'L': (0.0, 0.0)}, squash=1.06, head_dy=-6.0,
                  lean=6.0, x=548.0, mouth='BIG', brow_up=-0.3)),                                         # "a briga CRESCEU": punho para o alto (arco)
    (8 / 12, dict(arm_fk={'R': (-158.0, 34.0), 'L': (62.0, -84.0)}, squash=1.08)),                        # passa do ponto
    (9 / 12, dict(arm_fk={'R': (-148.0, 28.0), 'L': (62.0, -84.0)}, squash=1.03, mouth='M')),             # assenta
    (17 / 12, dict(arm_fk={'R': (-146.0, 27.0), 'L': (62.0, -84.0)})),
    (20 / 12, dict(arm_fk={'R': (-82.0, 10.0), 'L': (62.0, -84.0)}, sh_up={'R': (6.0, 10.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'point', 'L': 'fist'},
                   squash=1.02, lean=8.0, look=(0.3, 0.0))),                                              # "os americanos MANDARAM": aponta para frente
    (21 / 12, dict(arm_fk={'R': (-86.0, 12.0), 'L': (62.0, -84.0)})),
    (22 / 12, dict(arm_fk={'R': (-81.0, 9.0), 'L': (62.0, -84.0)})),
    (29 / 12, dict(arm_fk=dict(BP['arm_fk']), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, lean=-4.0,
                   squash=1.05, expr='smug', look=(0.0, -0.1), htilt=-5.0)),                              # "461 soldados": peito estufado
    (54 / 12, dict(lean=-4.5, squash=1.05)),
    (56 / 12, dict(arm_fk={'R': (-60.0, 130.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'point', 'L': 'fist'}, th=40.0, hth=-10.0, lean=2.0,
                   look=(-0.6, 0.0))),                                                                    # "14 canhões": aponta por cima do ombro (arco)
    (57 / 12, dict(arm_fk={'R': (-64.0, 134.0), 'L': (62.0, -84.0)})),
    (58 / 12, dict(arm_fk={'R': (-59.0, 129.0), 'L': (62.0, -84.0)})),
]
FKP = AT.filled(KP)


def camA(tl):
    k = PGN.ease(tl / 2.0)
    return dict(pos=[0.10, 1.40, 2.1 + 5.0 - 0.5 * k], look=[0.10, 0.94, 1.4])


def overA(im, tq, tf, shot, qd):
    t = tq + T0A
    if t >= 21.72:
        PGN.label(im, 'ACAMPAMENTO AMERICANO', 540, 250, 50, int((t - 21.72) / 0.04))
    PGN.stamp_text(im, '461 SOLDADOS', 560, 1180, 96, t - 23.88)
    PGN.stamp_text(im, '14 CANHÕES', 540, 1330, 84, t - 26.22, color=(30, 60, 140), rot=5)
    return im


SHOTA = PGN.Shot('plano6a', 2, T0A, T1A, camA,
                 actors=[sold('s1', 'soldado1', -1.05, 0.7, 0), sold('s2', 'soldado2', -0.45, 0.6, 2), sold('s3', 'soldado1', 0.25, 0.65, 4),
                         sold('s4', 'soldado2', 0.90, 0.7, 6),
                         dict(name='pickett', style='pickett', XW=-0.15, ZW=2.1, fk=FKP, feet=FEETP, seed=7, extra=lambda tl, e: dict(smear_k=True) if int(round(tl * 12)) == 6 else {})],
                 overlay=overA, main='pickett')

# ---------------- 6b ----------------
T0B, T1B = 27.1, 32.7
FEETH = {'R': (540.0 - 60.0, G), 'L': (540.0 + 56.0, G)}
BH = dict(th=-25.0, hth=-25.0, x=540.0, lean=-3.0, squash=1.0, head_dy=0.0, htilt=0.0, hip_tilt=-3.0, sh_tilt=4.0, brow_up=0.0, expr='smug', mouth='M',
          look=(-0.2, 0.0), arm_fk={'R': (-18.0, -25.0), 'L': (18.0, 25.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'fist'})
KH = [
    (0.0, dict(BH)),                                                                                      # mãos para trás, de pé na praia
    (2.6, dict(BH)),
    (2.9, dict(lean=-6.0, htilt=-6.0, look=(-0.1, -0.2))),                                               # "5 navios": queixo para cima
    (4.0, dict(squash=0.95, head_dy=8.0, arm_fk={'R': (-10.0, -15.0), 'L': (10.0, 15.0)})),               # ANTECIPAÇÃO do peito estufado
    (4.17, dict(squash=1.08, head_dy=-8.0, lean=-8.0, arm_fk={'R': (-30.0, 105.0), 'L': (30.0, -105.0)}, sh_up={'R': (0.0, 10.0), 'L': (0.0, 10.0)},
                expr='smug', brow_up=0.2)),                                                               # "2 mil homens": estufa o peito (STRETCH), mãos na cintura
    (4.25, dict(squash=1.10)),
    (4.33, dict(squash=1.05)),
    (5.6, dict(squash=1.05, lean=-7.0)),
]
FKH = AT.filled(KH)
SHIPS = 1.60                                                                                              # a câmera chega no Hornby


def camB(tl):
    if tl < SHIPS:                                    # passa pelos navios: devagar-rápido-devagar (ease in/out), em arco
        k = PGN.ease(tl / SHIPS)
        return dict(pos=[-2.5 + 4.0 * k, 2.2 - 0.3 * k + 0.25 * math.sin(math.pi * k), 9.0], look=[-4.0 + 5.5 * k, 2.3 - 0.4 * k, -14.0])
    k = PGN.ease((tl - SHIPS) / 0.8)
    a = dict(pos=[1.5, 1.9, 9.0], look=[1.5, 1.9, -14.0])
    b = dict(pos=[0.30, 1.40, 2.2 + 4.4], look=[0.30, 0.96, 2.2])
    return dict(pos=[a['pos'][j] + (b['pos'][j] - a['pos'][j]) * k for j in range(3)], look=[a['look'][j] + (b['look'][j] - a['look'][j]) * k for j in range(3)])


def overB(im, tq, tf, shot, qd):
    t = tq + T0B
    if t >= 27.18:
        PGN.label(im, 'OS BRITÂNICOS', 540, 250, 56, int((t - 27.18) / 0.045), fill=(170, 30, 40))
    PGN.stamp_text(im, '5 NAVIOS', 300, 760, 70, t - 28.70)
    PGN.stamp_text(im, '70 CANHÕES', 300, 930, 62, t - 30.08, color=(30, 60, 140), rot=5)
    PGN.stamp_text(im, '+2.000', 300, 1100, 70, t - 31.20, rot=-3)
    PGN.stamp_text(im, 'HOMENS', 300, 1230, 62, t - 31.20, rot=-3, box=False)
    return im


SHOTB = PGN.Shot('plano6b', 1, T0B, T1B, camB, main='hornby', main_t0=SHIPS + 0.8, actors=[dict(name='hornby', style='hornby', XW=0.62, ZW=2.2, fk=FKH, feet=FEETH, seed=8)],
                 overlay=overB)

if __name__ == '__main__':
    import sys
    if 'a' in sys.argv[1:] or len(sys.argv) == 1: SHOTA.run()
    if 'b' in sys.argv[1:] or len(sys.argv) == 1: SHOTB.run()
