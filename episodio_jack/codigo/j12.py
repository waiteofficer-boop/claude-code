"""J12 (45,46-49,15): "Já velhinho, de vez em quando ele faltava um dia. Só de vez em quando."
PRINCÍPIOS: EMOÇÃO + TIMING (o carteiro, também mais velho e grisalho, espera olhando o cantinho vazio; segura 1 s com respiração);
ANTECIPAÇÃO (ele suspira e encolhe); APELO (o Jack velhinho entra devagar, mancando de leve, e senta no lugar de sempre);
ATUAÇÃO (o carteiro sorri, se abaixa e faz carinho); ARCO (o braço desce girando no ombro até a cabeça do cachorro)."""
import math
import jk_base as B
import plano_gen as PGN
import atua as AT
import correio as C

T0, T1 = 45.46, 49.15
KH = AT.filled([
    (0.00, B.base(60.0, look=(0.6, 0.6), arm_fk={'R': (-12.0, 18.0), 'L': (10.0, -16.0)}, expr='neutral', lean=4.0, hip=B.HIP0)),
    (0.90, dict(expr='sad', brow_up=0.3, lid=(0.30, -0.4, 0.0), squash=0.97, head_dy=8.0, shrug=-6.0)),     # "faltava um dia": suspira, encolhe
    (1.90, dict(squash=0.98)),
    (2.72, dict(expr='happy', eye_arc='up', teeth='grin', lid=None, brow_up=0.4, squash=1.02, head_dy=0.0, shrug=0.0, look=(0.6, 0.6))),   # ele chegou!
    (3.10, dict(lean=10.0, head_dy=6.0, hip=B.HIP0 * 0.72, arm_fk={'R': (42.0, 10.0), 'L': (10.0, -16.0)}, hand_shape={'R': 'open', 'L': 'relax'})),       # carinho
    (3.40, dict(arm_fk={'R': (46.0, 6.0), 'L': (10.0, -16.0)})), (3.69, dict()),
])


def st(tl):
    t = tl + T0
    if t < 48.0:
        return dict(X=4.0, Z=C.CAO['Z'], th=-80.0)          # fora de quadro: o cantinho vazio
    k = min(1.0, (t - 48.0) / 0.55)
    x = C.CAO['X'] + 0.9 * (1 - PGN.ease(k)) + 0.02
    return dict(X=x, Z=C.CAO['Z'] + 0.05, th=-80.0, pose='trote' if k < 1 else 'sentado', fase=tl * 1.6, velho=1.0, feliz=0.6 if k >= 1 else 0.0,
                orelha=0.2, olhar=(-0.4, 0.8), rabo=tl * 1.2, hy=0.01 * math.sin(tl * 10) if k < 1 else 0.0)


def cam(tl):
    return C.cam_padrao(tl, 3.6, z0=4.8, dz=1.4)


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t < 47.6: PGN.label(im, 'ANOS DEPOIS...', 540, 1650, 52, int((t - 45.5) / 0.04))
    if t >= 48.18: PGN.stamp_text(im, 'SÓ DE VEZ EM QUANDO', 540, 1650, 74, t - 48.18, rot=-4, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j12', 0, T0, T1, cam, main='haddock', pigs=[B.jack('jack', st)],
                actors=[C.had(KH, seed=13, cast=lambda tl: dict(hair='#a8a8ae', hair_dk='#7a7a80', hair_lt='#cacace', stache='#b0b0b6'))], overlay=over)
if __name__ == '__main__':
    SHOT.run()
