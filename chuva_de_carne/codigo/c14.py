"""PLANO C14 (53,50-59,10 s): "E aí, cê provaria? Comenta SIM ou ECA. Porque em mil oitocentos e setenta e seis..."
C14a (53,50-54,84): os urubus pousados na cerca olham para a câmera, culpados (piada visual 3b).
C14b (54,84-59,10): Elad pergunta; SIM e ECA batem como carimbos; termina na pose do começo (LOOP).
PRINCÍPIOS:
- APELO + TIMING: os urubus viram a cabeça para a câmera um depois do outro (overlap) e seguram, culpados, com gota de suor.
- ENCENAÇÃO: o Elad aponta um lado para o SIM e o outro para o ECA (os dois braços girando no ombro, cotovelo para fora).
- ANTECIPAÇÃO: encolhe antes de cada carimbo.
- POSE A POSE / LOOP: a última pose é a primeira do plano 1 (gesto aberto) para o vídeo emendar."""
import math
import carne_base as CB
import plano_gen as PGN
import atua as AT
import c01

T0A, T1A = 53.50, 54.84
T0B, T1B = 54.84, 59.10
FX = [(-3.4, 0), (-1.9, 1), (-0.3, 2), (1.3, 3), (2.9, 4)]


def mk(x, j):
    def st(tl):
        i = int(round(tl * 12))
        turned = tl >= 0.15 + 0.10 * j
        return dict(X=x, Z=-4.55, Y=0.87, th=(15.0 if turned else 80.0 * (1 if j % 2 else -1)), voo=0.0, culpado=turned, look=(0.0, 0.0),
                    blink=1.0 if (i + j * 5) % 23 == 0 else 0.0)
    return st


def camA(tl):
    k = PGN.ease(tl / 1.34)
    return dict(pos=[-0.2, 1.2, 1.4 - 0.3 * k], look=[-0.2, 1.15, -4.6])


def overA(im, tq, tf, shot, qd):
    t = tq + T0A
    PGN.stamp_text(im, 'CULPADOS', 540, 1250, 100, t - 53.80, rot=4, bg=(250, 244, 226))
    return im


SHOTA = PGN.Shot('c14a', 0, T0A, T1A, camA, pigs=[CB.urubu_ator('u%d' % j, mk(x, j), ppm=CB.URU_PPM) for x, j in FX], overlay=overA)

KB = AT.filled([
    (0.00, dict(c01.B, th=24.0, hth=20.0, arm_fk={'R': (-20.0, 100.0), 'L': (4.0, 14.0)}, hand_shape={'R': 'open', 'L': 'lado'}, expr='smug', look=(0.0, 0.0))),
    (0.18, dict(squash=0.95, head_dy=10.0)),                                                                              # antecipa o SIM
    (0.26, dict(squash=1.03, head_dy=-4.0, arm_fk={'R': (-110.0, 30.0), 'L': (4.0, 14.0)}, hand_shape={'R': 'point', 'L': 'lado'}, expr='happy', eye_arc='up')),   # SIM
    (0.80, dict(squash=0.95, head_dy=10.0, expr='neutral', eye_arc=None)),                                               # antecipa o ECA
    (0.96, dict(squash=1.0, head_dy=0.0, arm_fk={'R': (-20.0, 40.0), 'L': (110.0, 30.0)}, hand_shape={'R': 'lado', 'L': 'point'},
                faceTint='#c9e6a0', expr='sad', teeth='grit', grit_curve=0.08, htilt=8.0)),                                   # ECA
    (1.40, dict(htilt=6.0)),
    (1.50, dict(faceTint=None, expr='neutral', teeth=None, arm_fk={'R': (-17.0, 100.0), 'L': (4.0, 15.0)}, hand_shape={'R': 'open', 'L': 'lado'},
                lean=4.0, htilt=-3.0)),                                                                                 # "Porque em 1876..." volta à pose do começo
    (4.26, dict(arm_fk={'R': (-20.0, 105.0), 'L': (4.0, 14.0)}, lean=5.0)),
])


def overB(im, tq, tf, shot, qd):
    t = tq + T0B
    if t >= 55.10:
        PGN.stamp_text(im, 'SIM', 300, 1250, 120, t - 55.10, rot=-6, color=(40, 140, 60), bg=(250, 244, 226))
    if t >= 55.80:
        PGN.stamp_text(im, 'ECA', 780, 1250, 120, t - 55.80, rot=6, color=(196, 40, 40), bg=(250, 244, 226))
    return im


def camB(tl):
    return c01.cam(10.0)


SHOTB = PGN.Shot('c14b', 0, T0B, T1B, camB, main='elad',
                 actors=[dict(name='elad', style='elad', XW=c01.XE, ZW=c01.ZE, fk=KB, feet=c01.FEET, seed=14, talk=True)], overlay=overB)

if __name__ == '__main__':
    import sys
    if 'a' in sys.argv[1:] or len(sys.argv) == 1: SHOTA.run()
    if 'b' in sys.argv[1:] or len(sys.argv) == 1: SHOTB.run()
