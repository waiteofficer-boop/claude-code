"""J5 (13,05-19,05): "No dia seguinte, na MESMA hora, no MESMO lugar... o cachorro tava lá. Esperando o curativo de novo."
PRINCÍPIOS: TIMING (relógio: a mesma hora; o carimbo "MESMO LUGAR" bate na palavra); ENCENAÇÃO (mesmo enquadramento do dia anterior:
a repetição é a piada); APELO + EMOÇÃO (o Jack sentado, de pata erguida, esperando: piada fofa); EXAGERO (o seu Haddock leva um susto
bom, mão no peito, e ri); OVERLAP (o rabo abana depois do corpo)."""
from PIL import ImageDraw
import math
import jk_base as B
import plano_gen as PGN
import atua as AT
import correio as C

T0, T1 = 13.05, 19.05
KH = AT.filled([
    (0.00, B.base(60.0, look=(0.0, 0.0), arm_fk={'R': (-12.0, 18.0), 'L': (10.0, -16.0)})),
    (1.60, dict(look=(0.6, 0.6))),                                                                    # olha para o cantinho
    (3.10, dict(arm_fk={'R': (-4.0, 40.0), 'L': (10.0, -16.0)})),
    (3.27, dict(squash=0.95, head_dy=8.0, brow_up=0.4, arm_fk={'R': (4.0, 60.0), 'L': (10.0, -16.0)})),                                              # antecipação
    (3.33, dict(arm_fk={'R': (10.0, 70.0), 'L': (10.0, -16.0)}, squash=1.0)),                          # breakdown: a mão sobe girando no ombro
    (3.40, dict(squash=1.06, head_dy=-10.0, expr='shock', mouth='O', brow_up=0.7, arm_fk={'R': (30.0, 120.0), 'L': (10.0, -16.0)}, hand_shape={'R': 'open', 'L': 'relax'})),   # "tava lá": mão no peito
    (3.60, dict(squash=1.02, head_dy=-4.0)),
    (4.35, dict(expr='happy', eye_arc='up', teeth='grin', mouth=None, htilt=10.0, arm_fk={'R': (25.0, 110.0), 'L': (10.0, -16.0)})),   # "esperando o curativo de novo": ri
    (4.60, dict(htilt=-8.0, shrug=14.0, head_dy=-6.0)),
    (4.85, dict(htilt=8.0, shrug=0.0, head_dy=4.0)),
    (5.10, dict(htilt=-8.0, shrug=14.0, head_dy=-6.0)),
    (5.35, dict(htilt=8.0, shrug=0.0, head_dy=4.0)),
    (5.60, dict(htilt=-6.0, shrug=12.0, head_dy=-4.0)),
    (6.00, dict(htilt=4.0, shrug=0.0, head_dy=0.0)),
])


def st(tl):
    t = tl + T0
    return dict(X=C.CAO['X'], Z=C.CAO['Z'], th=-80.0, pose='pata', curativo=True, feliz=1.0 if t > 16.3 else 0.3, orelha=0.7, olhar=(-0.5, 0.5),
                lingua=t > 16.3, boca=0.4 if t > 16.3 else 0.0, rabo=tl * 2.5, hy=0.03 * max(0.0, math.sin(tl * 9)) if t > 17.4 else 0.0)


def cam(tl):
    c = C.cam_padrao(tl, 6.0, dz=1.3)
    return c


def over(im, tq, tf, shot, qd):
    t = tq + T0
    d = ImageDraw.Draw(im)
    if t < 15.0:                                          # relógio: a mesma hora
        cx, cy, r = 540, 330, 110
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 244, 226), outline=(40, 30, 25), width=10)
        d.line((cx, cy, cx, cy - 0.75 * r), fill=(40, 30, 25), width=12); d.line((cx, cy, cx + 0.5 * r, cy + 0.2 * r), fill=(196, 40, 40), width=10)
        PGN.label(im, 'NO DIA SEGUINTE', 540, 500, 54)
    if t >= 14.12: PGN.stamp_text(im, 'MESMA HORA', 380, 1590, 74, t - 14.12, rot=-6, bg=(250, 244, 226)) if t < 16.3 else None
    if t >= 15.22: PGN.stamp_text(im, 'MESMO LUGAR', 680, 1740, 74, t - 15.22, rot=5, bg=(250, 244, 226)) if t < 16.3 else None
    return im


SHOT = PGN.Shot('j05', 0, T0, T1, cam, main='haddock', pigs=[B.jack('jack', st)], actors=[C.had(KH, seed=5)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
