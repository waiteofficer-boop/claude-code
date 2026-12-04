"""A8 (30,62-36,60): "Até que uma testemunha, querendo ajudar, falou toda inocente: 'Ué... mas fui EU que risquei as abóboras!'"
PRINCÍPIOS: ANTECIPAÇÃO (ele levanta a mão aos pulinhos, querendo ajudar); APELO (sorriso prestativo, brilhos);
TIMING (o "Ué" é uma pausa de cabeça inclinada); ENCENAÇÃO + OVERLAP (no "abóboras" corta para o plano aberto: juiz, advogado e seu Bernard
viram a cabeça DEVAGAR para ele, um depois do outro — piada visual 3)."""
import ab_base as B
import plano_gen as PGN
import atua as AT
import tribunal as TR

T0, T1 = 30.62, 36.60
CUT = 35.62
TK = AT.filled([
    (0.00, B.base(30.0, look=(0.3, 0.0))),
    (1.10, dict(squash=0.94, head_dy=10.0)),                                                                    # antecipa
    (1.24, dict(squash=1.06, head_dy=-8.0, arm_fk={'R': (-165.0, 25.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'open', 'L': 'relax'},
                expr='happy', eye_arc='up', teeth='grin', fx=['sparkle'])),                                     # "querendo ajudar": mão levantada
    (1.50, dict(squash=1.0, head_dy=0.0, arm_fk={'R': (-158.0, 30.0), 'L': (6.0, -14.0)})),
    (1.80, dict(squash=1.04, arm_fk={'R': (-168.0, 22.0), 'L': (6.0, -14.0)})),                                  # pulinho
    (2.10, dict(squash=1.0, arm_fk={'R': (-160.0, 28.0), 'L': (6.0, -14.0)})),
    (3.10, dict(arm_fk={'R': (-20.0, 40.0), 'L': (6.0, -14.0)}, htilt=14.0, expr='neutral', eye_arc=None, teeth=None, fx=[], look=(0.4, -0.4))),  # "Ué..."
    (3.62, dict(htilt=0.0, arm_fk={'R': (30.0, 130.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, expr='happy', eye_arc='up', teeth='grin', lean=-6.0)),  # "fui EU": polegar no peito
    (5.98, dict()),
])


def extra(tl, e):
    return dict(smear_k=True) if int(round(tl * 12)) in (14, 15) else {}


def turn(th0, th1, seed_dt):
    return AT.filled([(0.0, B.base(th0)), (CUT - T0 + 0.10 + seed_dt, dict()), (CUT - T0 + 0.55 + seed_dt, dict(th=th1, hth=th1, look=(-0.8, 0.0), expr='suspicious', lid=(0.40, 0.4, 0.2))),
                      (5.98, dict())])


def cam(tl):
    t = tl + T0
    if t < CUT:
        k = PGN.ease(tl / 2.0)
        return dict(pos=[TR.TEST['XW'] + 0.2, 1.45, TR.TEST['ZW'] + 2.9 - 0.4 * k], look=[TR.TEST['XW'] + 0.2, 1.30, TR.TEST['ZW']])
    return dict(pos=[0.05, 1.65, 6.6], look=[0.05, 1.25, -1.0])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 30.66 and t < CUT: PGN.label(im, 'A TESTEMUNHA', 540, 230, 60, int((t - 30.66) / 0.04))
    if 34.68 <= t < CUT: PGN.stamp_text(im, 'FUI EU!', 540, 1250, 120, t - 34.68, rot=-5, color=(200, 140, 0), bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('a08', 1, T0, T1, cam, main='testemunha', main_t0=0.0, cuts=(int(round((CUT - T0) * 24)),),
                actors=[TR.ator('testemunha', 'testemunha', TR.TEST, TK, 10, talk=False, extra=extra, on=lambda tl: tl + T0 < CUT),
                        TR.ator('juiz', 'juiz', TR.JUIZ, turn(0.0, -40.0, 0.0), 7),
                        TR.ator('bernard', 'bernard', TR.BERN, turn(25.0, -60.0, 0.10), 8),
                        TR.ator('advogado', 'advogado', TR.ADV, turn(-25.0, -70.0, 0.20), 9)], overlay=over, zfx=TR.moveis)
if __name__ == '__main__':
    SHOT.run()
