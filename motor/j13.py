"""J13 (49,15-55,40): "Cê acha que cachorro sente gratidão? Comenta SIM ou NÃO. Porque esse cachorro pagou um curativo..."
PRINCÍPIOS: ENCENAÇÃO (mesmo lugar e enquadramento do gancho: o Elad e o Jack); ANTECIPAÇÃO (encolhe antes de cada carimbo);
ATUAÇÃO (aponta o Jack na pergunta; mão no queixo; o Jack inclina a cabeça); POSE A POSE / LOOP (termina na pose do primeiro quadro)."""
import jk_base as B
import plano_gen as PGN
import atua as AT
import j01

T0, T1 = 49.15, 55.92
KB = AT.filled([
    (0.00, dict(j01.INICIO)),
    (0.20, dict(arm_fk={'R': (30.0, 110.0), 'L': (35.0, 75.0)}, hand_shape={'R': 'fist', 'L': 'point'}, look=(0.6, 0.7), htilt=6.0, expr='suspicious', lid=(0.42, 0.4, 0.2))),   # aponta o Jack
    (1.20, dict(arm_fk={'R': (30.0, 110.0), 'L': (20.0, 130.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, look=(0.0, 0.0), htilt=-4.0)),     # mão no queixo
    (2.18, dict(squash=0.95, head_dy=10.0)),
    (2.31, dict(squash=1.03, head_dy=-4.0, arm_fk={'R': (30.0, 110.0), 'L': (60.0, 80.0)}, hand_shape={'R': 'fist', 'L': 'open'}, expr='happy', eye_arc='up', lid=None)),   # SIM
    (2.98, dict(squash=0.95, head_dy=8.0, expr='neutral', eye_arc=None)),
    (3.13, dict(squash=1.0, head_dy=0.0, arm_fk={'R': (30.0, 110.0), 'L': (40.0, 40.0)}, expr='sad', htilt=8.0)),                           # NÃO
    (3.65, dict(arm_fk={'R': (45.0, 80.0), 'L': (4.0, 14.0)}, hand_shape={'R': 'fist', 'L': 'lado'}, expr='neutral', htilt=-6.0, head_dy=-4.0)),   # "porque esse cachorro": mostra o rolo
    (4.10, dict(arm_fk={'R': (40.0, 74.0), 'L': (4.0, 14.0)}, htilt=4.0, look=(0.6, 0.6))),
    (4.55, dict(arm_fk={'R': (48.0, 84.0), 'L': (4.0, 14.0)}, htilt=-4.0, look=(0.0, 0.0))),
    (5.00, dict(arm_fk={'R': (42.0, 76.0), 'L': (4.0, 14.0)}, htilt=6.0, look=(0.6, 0.6))),
    (5.80, dict(j01.INICIO)),                                                                                                     # volta para a pose do começo
    (6.77, dict(j01.INICIO)),
])


def jack_state(tl):
    t = tl + T0
    return dict(X=j01.XJ, Z=j01.ZJ, th=-70.0, pose='sentado' if t < 53.6 else 'pata', hy=0.03 * max(0.0, __import__('math').sin(tl * 8)) if 52.9 < t < 55.3 else 0.0, rabo=tl * 3.5, curativo=True, feliz=1.0 if (51.4 < t < 52.2 or t > 53.0) else 0.0,
                lingua=51.4 < t < 53.4, boca=0.4 if 51.4 < t < 53.4 else 0.0, olhar=(-0.5, 0.6) if t < 51.0 else (0.3, 0.0), orelha=0.6)


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if 49.22 <= t < 51.0: PGN.stamp_text(im, 'GRATIDÃO?', 540, 1770, 110, t - 49.22, rot=-4, bg=(250, 244, 226))
    if 51.46 <= t < 52.8: PGN.stamp_text(im, 'SIM', 300, 1770, 120, t - 51.46, rot=-6, color=(40, 140, 60), bg=(250, 244, 226))
    if 52.28 <= t < 52.8: PGN.stamp_text(im, 'NÃO', 780, 1770, 120, t - 52.28, rot=6, color=(196, 40, 40), bg=(250, 244, 226))
    if 52.92 <= t < 54.9: PGN.stamp_text(im, '13 ANOS...', 540, 1770, 110, t - 52.92, rot=-5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j13', 0, T0, T1, B.fix(lambda tl: j01.cam(min(1.6, (T1 - T0) - tl)), 46, -0.1), main='elad', pigs=[B.jack('jack', jack_state)],
                actors=[dict(name='elad', style='elad', XW=j01.XE, ZW=j01.ZE, fk=KB, feet=j01.FEET, seed=13, talk=True, post=lambda lim, P, tl: B.rolo(lim, P, tl, 'R'))], overlay=over)
if __name__ == '__main__':
    SHOT.run()
