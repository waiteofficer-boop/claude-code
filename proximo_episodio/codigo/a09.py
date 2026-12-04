"""A9 (36,60-38,94): "Pronto: a testemunha virou réu." (pausa de 0,42 s para o take e o meme)
PRINCÍPIOS: EXAGERO (take de olhão: o olho salta num talo e volta, sem deixar dois pares; o aro fica cor de pele);
ANTECIPAÇÃO (o sorriso some 2 desenhos antes); TIMING (corte seco para ele já atrás da grade do banco dos réus); SQUASH (encolhe na grade)."""
import ab_base as B
import plano_gen as PGN
import atua as AT
import tribunal as TR

T0, T1 = 36.60, 38.94
CUT = 37.76
TK = AT.filled([
    (0.00, B.base(20.0, arm_fk={'R': (30.0, 130.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, expr='happy', eye_arc='up', teeth='grin')),
    (0.12, dict(expr='neutral', eye_arc=None, teeth=None)),                                                     # o sorriso some
    (0.22, dict(squash=0.92, head_dy=12.0)),
    (0.30, dict(squash=1.14, head_dy=-28.0, expr='shock', mouth='BIG', arm_fk={'R': (-78.0, -84.0), 'L': (78.0, 84.0)}, sh_up={'R': (0.0, 30.0), 'L': (0.0, 30.0)},
                hand_shape={'R': 'open', 'L': 'open'})),                                                         # TAKE
    (0.48, dict(squash=1.06, head_dy=-14.0)),
    (1.10, dict(squash=1.06)),
    (CUT - T0, dict(squash=0.90, head_dy=16.0, arm_fk={'R': (40.0, 120.0), 'L': (40.0, 120.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, expr='sad',
                    lid=(0.20, -0.8, 0.0), brow_up=0.3, mouth='M', sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, fx=['sweat'])),   # atrás da grade
    (2.34, dict(squash=0.91)),
])


def extra(tl, e):
    i = int(round(tl * 12)); d = {}
    if i in (3, 4): d['smear_k'] = True
    if i in (4, 5): d.update(pop=1.0, pop_st=0.55, spike=0.8)
    elif i in (6, 7): d.update(pop=0.6, pop_st=0.75, spike=0.6)
    elif 8 <= i < 14: d.update(eye_sq=0.2, spike=0.4)
    return d


def xw(tl):
    return TR.TEST['XW'] if tl + T0 < CUT else TR.REU['XW']


def cam(tl):
    p = TR.TEST if tl + T0 < CUT else TR.REU
    return dict(pos=[p['XW'] + 0.15, 1.45, p['ZW'] + 2.6], look=[p['XW'] + 0.15, 1.30, p['ZW']])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 38.04: PGN.stamp_text(im, 'RÉU', 540, 1250, 140, t - 38.04, rot=-6, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('a09', 1, T0, T1, cam, main='testemunha', cuts=(int(round((CUT - T0) * 24)),),
                actors=[TR.ator('testemunha', 'testemunha', dict(XW=TR.TEST['XW'], ZW=TR.TEST['ZW']), TK, 10, extra=extra)], overlay=over, zfx=TR.moveis)
SHOT.actors[0]['XW'] = xw
if __name__ == '__main__':
    SHOT.run()
