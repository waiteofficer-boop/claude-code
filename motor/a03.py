"""A3 (9,20-12,30): "Um dia de manhã, ele foi ver se tavam maduras... e levou um susto."
PRINCÍPIOS: ANTECIPAÇÃO (abaixa feliz, mãos na abóbora, gira a abóbora devagar); TIMING (2 desenhos parado antes do susto);
EXAGERO + SQUASH & STRETCH (pula para trás esticado, olho salta e volta); FOLLOW-THROUGH (o chapéu sobe e cai depois do corpo)."""
import ab_base as B
import plano_gen as PGN
import atua as AT

G = PGN.G
T0, T1 = 9.20, 12.30
XB, ZB = -0.55, -0.55
FEET = {'R': (540.0 - 50.0, G), 'L': (540.0 + 50.0, G)}
KEYS = AT.filled([
    (0.00, B.base(40.0, expr='happy', eye_arc='up', teeth='grin', look=(0.4, 0.6))),
    (0.70, dict(lean=-5.0, head_dy=18.0, squash=0.97, arm_fk={'R': (60.0, 50.0), 'L': (60.0, 50.0)}, hand_shape={'R': 'open', 'L': 'open'})),   # abaixa, mãos na abóbora
    (1.60, dict(lean=-6.0, head_dy=19.0, arm_fk={'R': (64.0, 40.0), 'L': (56.0, 60.0)})),                                                         # gira a abóbora
    (2.10, dict(eye_arc=None, teeth=None, expr='neutral', look=(0.6, 0.8))),                                                                      # para (vê)
    (2.20, dict(squash=0.96, head_dy=26.0)),                                                                                                      # antecipação
    (2.34, dict(squash=1.03, head_dy=-34.0, lean=3.0, arm_fk={'R': (-80.0, -60.0), 'L': (80.0, 60.0)}, sh_up={'R': (0.0, 28.0), 'L': (0.0, 28.0)},
                expr='shock', mouth='BIG', look=(0.6, 0.6))),                                                                                      # SUSTO
    (2.50, dict(squash=1.02, head_dy=-16.0, lean=2.0)),
    (3.10, dict(squash=1.04)),
])


def extra(tl, e):
    i = int(round(tl * 12)); d = {}
    if i == 28: d['smear_k'] = True
    if i in (28, 29): d.update(pop=1.0, pop_st=0.55, spike=0.8, cap_dy=-95.0)          # o chapéu pula JUNTO e libera o olho
    elif i in (30, 31): d.update(pop=0.6, pop_st=0.75, spike=0.6, cap_dy=-60.0)
    elif i in (32, 33): d.update(cap_dy=-22.0)
    elif i >= 32: d.update(eye_sq=0.2, spike=0.4)
    return d


def st(tl):
    rot = min(1.0, max(0.0, (tl - 0.7) / 1.4))
    return dict(X=XB + 0.72, Z=ZB + 0.10, Y=0.0, cresce=1.0, txt=1.0 if rot >= 1.0 else 0.0, estica=0.8, sq=0.05 * (rot < 1.0) * ((int(tl * 12) % 2) * 2 - 1))


def cam(tl):
    k = PGN.ease(tl / 3.1)
    return dict(pos=[XB + 0.35, 1.30, ZB + 4.3 - 0.4 * k], look=[XB + 0.35, 0.92, ZB])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if 11.54 <= t < 12.2: PGN.comic(im, '!!!', 540, 380, 110, t - 11.54)
    return im


SHOT = PGN.Shot('a03', 0, T0, T1, cam, main='bernard', pigs=[B.abo('abobora', st)],
                actors=[dict(name='bernard', style='bernard', XW=XB, ZW=ZB, fk=KEYS, feet=FEET, seed=3, extra=extra)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
