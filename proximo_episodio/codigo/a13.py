"""A13 (52,54-58,80): "Abóbora é jornal? Comenta SIM ou NÃO. Porque em mil oitocentos e setenta e cinco..."
PRINCÍPIOS: ENCENAÇÃO (o Elad segura a abóbora-jornal de óculos, no mesmo lugar do gancho); ANTECIPAÇÃO (encolhe antes de cada carimbo);
ARCO (os braços sobem girando no ombro para o SIM e para o NÃO); POSE A POSE / LOOP (termina na pose do primeiro quadro do A1)."""
import ab_base as B
import plano_gen as PGN
import atua as AT
import a01

T0, T1 = 52.54, 58.80
KB = AT.filled([
    (0.00, B.elad_base(arm_fk=dict(a01.HOLD), hand_shape={'R': 'open', 'L': 'open'}, look=(0.0, 0.0), expr='suspicious', lid=(0.42, 0.5, 0.2))),   # "Abóbora é jornal?"
    (1.40, dict(squash=0.95, head_dy=10.0)),
    (1.54, dict(squash=1.03, head_dy=-4.0, arm_fk={'R': (-110.0, 30.0), 'L': (38.0, 62.0)}, hand_shape={'R': 'point', 'L': 'open'}, expr='happy', eye_arc='up', lid=None)),   # SIM
    (2.00, dict(squash=0.95, head_dy=10.0, expr='neutral', eye_arc=None)),
    (2.12, dict(squash=1.0, head_dy=0.0, arm_fk={'R': (38.0, 62.0), 'L': (110.0, 30.0)}, hand_shape={'R': 'open', 'L': 'point'}, expr='angry', teeth='grit')),   # NÃO
    (2.70, dict(teeth=None, expr='neutral', arm_fk={'R': (-17.0, 100.0), 'L': (4.0, 15.0)}, hand_shape={'R': 'open', 'L': 'lado'}, lean=4.0, htilt=-3.0)),     # volta para a pose do começo
    (6.26, dict(arm_fk={'R': (-20.0, 105.0), 'L': (4.0, 14.0)}, lean=5.0)),
])


def extra(tl, e):
    return dict(smear_k=True) if int(round(tl * 12)) in (18, 24, 25) else {}


def st(tl):
    t = tl + T0
    if t < 55.10:
        return dict(X=a01.XE, Z=a01.ZE + 0.35, Y=0.80, cresce=1.0, txt=1.0, estica=0.6, oculos=True)
    k = t - 55.10                                                  # solta a abóbora (cai fora do quadro) para emendar no começo
    return dict(X=a01.XE + 0.4 * k, Z=a01.ZE + 0.35, Y=max(-3.0, 0.80 - 6.0 * k * k), cresce=1.0, txt=1.0, estica=0.6, oculos=True)


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 52.56: PGN.stamp_text(im, 'ABÓBORA É JORNAL?', 540, 300, 80, t - 52.56, rot=-3, bg=(250, 244, 226)) if t < 55.4 else None
    if 54.32 <= t < 56.3: PGN.stamp_text(im, 'SIM', 300, 1250, 120, t - 54.32, rot=-6, color=(40, 140, 60), bg=(250, 244, 226))
    if 54.94 <= t < 56.3: PGN.stamp_text(im, 'NÃO', 780, 1250, 120, t - 54.94, rot=6, color=(196, 40, 40), bg=(250, 244, 226))
    if 54.32 <= t < 56.3: pass
    if 56.66 <= t < 58.3: PGN.stamp_text(im, '1875...', 540, 1250, 120, t - 56.66, rot=-5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('a13', 0, T0, T1, lambda tl: a01.cam(10.0), main='elad', pigs=[B.abo('abobora', st)],
                actors=[dict(name='elad', style='elad', XW=a01.XE, ZW=a01.ZE, fk=KB, feet=a01.FEET, seed=13, talk=True, extra=extra)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
