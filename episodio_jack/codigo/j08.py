"""J8 (27,60-31,90): "E no fim, voltava correndo pra casa... porque o Jack TINHA dono!"
PRINCÍPIOS: SQUASH & STRETCH (a corrida: o corpo estica no voo e encolhe na batida); ARCOS (o pulo pelo portão em parábola);
TIMING (a virada "TINHA DONO!" bate com a dona abrindo os braços); ENCENAÇÃO (portão no centro, a dona esperando); APELO (abraço no fim)."""
import math
import jk_base as B
import plano_gen as PGN
import atua as AT

T0, T1 = 27.60, 31.90
XD, ZD = 0.15, -1.9
KD = AT.filled([
    (0.00, B.base(-20.0, expr='neutral', look=(-0.6, 0.0), arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)})),
    (1.30, dict(look=(-0.8, 0.2), brow_up=0.3)),
    (2.20, dict(squash=0.96, head_dy=6.0)),
    (2.25, dict(arm_fk={'R': (-22.0, -18.0), 'L': (22.0, 18.0)}, squash=1.0)),                                   # breakdown: os braços abrem girando no ombro
    (2.33, dict(arm_fk={'R': (-42.0, -45.0), 'L': (42.0, 45.0)})),
    (2.42, dict(squash=1.04, expr='happy', eye_arc='up', teeth='grin', arm_fk={'R': (-60.0, -70.0), 'L': (60.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),   # abre os braços: "TINHA DONO!"
    (3.40, dict(lean=-8.0, head_dy=10.0, arm_fk={'R': (40.0, 60.0), 'L': (40.0, 60.0)})),             # abaixa para o abraço
    (4.30, dict()),
])


def st(tl):
    t = tl + T0
    k = min(1.0, max(0.0, (t - 27.7) / 2.4))
    x = 3.0 - (3.0 - (XD + 0.62)) * PGN.ease(k)          # vem correndo da direita (não passa pelos pés dela)
    hy = 0.0; pose = 'corre'
    if k >= 1.0: pose = 'sentado'
    return dict(X=x, Z=ZD + 0.25, th=-80.0 if k < 1 else -60.0, pose=pose, fase=tl * 3.5, feliz=1.0, orelha=0.9, lingua=True, boca=0.6, rabo=tl * 3.5,
                sq=-0.2 * abs(math.sin(tl * 11)) if k < 1 else 0.0, olhar=(0.4, 0.6) if k >= 1 else (0.3, 0.0))


def cam(tl):
    k = PGN.ease(tl / 2.6)
    return dict(pos=[1.4 - 1.0 * k, 1.05, ZD + 4.0 - 0.5 * k], look=[1.4 - 1.0 * k, 0.85, ZD])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if 27.70 <= t < 29.9: PGN.label(im, 'CHARLTON: A CASA DO JACK', 540, 1650, 52, int((t - 27.70) / 0.04))
    if t >= 30.32: PGN.stamp_text(im, 'TINHA DONO!', 540, 1650, 110, t - 30.32, rot=-5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j08', 2, T0, T1, cam, main='dona', pigs=[B.jack('jack', st)],
                actors=[dict(name='dona', style='dona_jack', XW=XD, ZW=ZD, fk=KD, feet={'R': (500.0, PGN.G), 'L': (580.0, PGN.G)}, seed=8)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
