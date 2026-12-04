"""J9 (31,90-34,50): "Ele não precisava de um lar. Ele queria agradecer."
PRINCÍPIOS: APELO + EMOÇÃO (close no Jack olhando para cima, para o carteiro fora de quadro); TIMING (o olhar sobe devagar; o coraçãozinho
aparece no "agradecer"); AÇÃO SECUNDÁRIA (o rabo abana devagar e acelera); ENCENAÇÃO (só a mão do carteiro entra e faz carinho na cabeça)."""
import math
import jk_base as B
import plano_gen as PGN
import atua as AT
import correio as C

T0, T1 = 31.90, 34.50
KH = AT.filled([(0.0, B.base(60.0, arm_fk={'R': (-12.0, 18.0), 'L': (10.0, -16.0)}, expr='happy', eye_arc='up', look=(0.6, 0.8), hip=B.HIP0)),
                (1.40, dict(lean=10.0, head_dy=6.0, hip=B.HIP0 * 0.72, arm_fk={'R': (42.0, 10.0), 'L': (10.0, -16.0)}, hand_shape={'R': 'open', 'L': 'relax'})),   # faz carinho
                (1.70, dict(arm_fk={'R': (46.0, 6.0), 'L': (10.0, -16.0)})), (2.00, dict(arm_fk={'R': (42.0, 10.0), 'L': (10.0, -16.0)})), (2.60, dict())])


def st(tl):
    t = tl + T0
    up = PGN.ease((t - 32.0) / 1.0)
    return dict(X=C.CAO['X'] + 0.02, Z=C.CAO['Z'] + 0.05, th=-80.0, pose='sentado', feliz=1.0 if t > 33.4 else 0.4, orelha=0.6, olhar=(-0.5, 0.2 + 0.8 * up),
                lingua=t > 33.4, boca=0.4 if t > 33.4 else 0.0, rabo=tl * (1.0 + 2.0 * up))


def cam(tl):
    return C.cam_padrao(tl, 2.6, x=1.0, z0=3.3, dz=0.3)


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 33.42: PGN.stamp_text(im, 'GRATIDÃO', 540, 1770, 110, t - 33.42, rot=-4, color=(200, 60, 80), bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j09', 0, T0, T1, B.fix(cam, 52, -0.2), pigs=[B.jack('jack', st)], actors=[C.had(KH, seed=9)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
