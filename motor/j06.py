"""J6 (19,05-22,80): "O nome dele era Jack. E quando sarou... ele não foi embora."
PRINCÍPIOS: APELO (a plaquinha JACK na coleira, close); SQUASH & STRETCH (sem a faixa, ele pula de alegria e aterrissa achatado);
FOLLOW-THROUGH (orelhas e rabo chegam depois do corpo); ENCENAÇÃO (no "não foi embora" ele senta colado no pé do carteiro e olha para cima);
ATUAÇÃO (o seu Haddock coça a cabeça, surpreso e feliz)."""
from PIL import ImageDraw
import math
import jk_base as B
import plano_gen as PGN
import atua as AT
import correio as C

T0, T1 = 19.05, 22.80
KH = AT.filled([
    (0.00, B.base(50.0, expr='happy', eye_arc='up', look=(0.6, 0.6))),
    (1.70, dict(arm_fk={'R': (-150.0, 120.0), 'L': (10.0, -16.0)}, hand_shape={'R': 'open', 'L': 'relax'}, expr='neutral', eye_arc=None, brow_up=0.4, look=(0.6, 0.8), htilt=8.0)),   # coça a cabeça
    (1.95, dict(arm_fk={'R': (-145.0, 125.0), 'L': (10.0, -16.0)})),
    (2.20, dict(arm_fk={'R': (-150.0, 118.0), 'L': (10.0, -16.0)})),
    (2.90, dict(arm_fk={'R': (-12.0, 18.0), 'L': (10.0, -16.0)}, expr='happy', eye_arc='up', teeth='grin')),
    (3.75, dict()),
])


def st(tl):
    t = tl + T0
    x = C.CAO['X']; pose = 'sentado'; hy = 0.0; sq = 0.0
    if 20.82 <= t < 21.5:                                         # "sarou": pula (sem a faixa)
        k = (t - 20.82) / 0.68
        hy = 0.35 * math.sin(math.pi * k); pose = 'corre'; sq = -0.3 if k < 0.5 else 0.0
    elif 21.5 <= t < 21.62:
        sq = 0.35                                                 # aterrissa achatado
    if t >= 21.56:
        x = C.CAO['X'] - 0.15                                     # senta colado no pé do carteiro
    return dict(X=x, Z=C.CAO['Z'] + 0.05, th=-80.0, pose=pose, curativo=t < 20.82, feliz=1.0, orelha=0.8 if hy > 0 else 0.5, olhar=(-0.4, 0.9) if t > 21.6 else (0.2, 0.2),
                lingua=True, boca=0.5, rabo=tl * 3.0, hy=hy, sq=sq, fase=tl * 3)


def cam(tl):
    t = tl + T0
    if t < 20.45:                                                 # close na coleira (rev. 3: ele inteiro, acima da legenda)
        return B.fix_close(lambda _: dict(pos=[C.CAO['X'] - 0.25, 0.45, C.CAO['Z'] + 1.25], look=[C.CAO['X'] - 0.2, 0.35, C.CAO['Z']]), 0.15, 0.7, -0.15)(tl)
    return B.fix(lambda _: C.cam_padrao(1.0, 1.0), 40, -0.2)(tl)


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t < 20.45 and t >= 19.54: PGN.stamp_text(im, 'JACK', 540, 1770, 140, t - 19.54, rot=-4, color=(200, 140, 0), bg=(250, 244, 226))
    if t >= 21.70: PGN.stamp_text(im, 'NÃO FOI EMBORA', 540, 1770, 86, t - 21.70, rot=4, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j06', 0, T0, T1, cam, main='haddock', main_t0=1.5, cuts=(34,), pigs=[B.jack('jack', st)],
                actors=[C.had(KH, seed=6, on=lambda tl: tl + T0 >= 20.45)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
