"""PLANO C12 (44,60-48,40 s): "Ou seja: choveu vômito de urubu. E os dois homens... provaram."
PRINCÍPIOS:
- TIMING (piada de reação atrasada): eles continuam mastigando felizes 2 s; só no "provaram" a ficha cai.
- ANTECIPAÇÃO: param de mastigar, congelam 3 desenhos e viram só os olhos um para o outro.
- EXAGERO: take de olhão (o olho salta sem deixar dois pares; o aro fica cor de pele) + rosto verde.
- SQUASH & STRETCH: o corpo estica no susto e achata no "ECA".
- APELO: as mãos sobem para a boca ao mesmo tempo (dupla espelhada)."""
import carne_base as CB
import plano_gen as PGN
import atua as AT
import provadores as PV
import c07

T0, T1 = 44.60, 48.40


def keys(th, s, gordo):
    B = PV.base(th)
    happy = dict(expr='happy', eye_arc='up', teeth='grin') if gordo else dict(expr='smug', lid=(0.45, -0.2, 0.15), teeth='smirk')
    return AT.filled([
        (0.00, dict(B, arm_fk=dict(PV.CHEW), hand_shape={'R': 'fist', 'L': 'relax'}, **happy)),
        (1.95, dict()),
        (2.00, dict(expr='neutral', eye_arc=None, teeth=None, lid=None, mouth='M', squash=0.98)),                    # "E os dois homens": congela
        (2.30, dict(look=(0.9 * s, 0.0), htilt=0.0)),                                                                 # só os olhos viram um para o outro
        (2.70, dict(th=th * 0.4, hth=th * 0.2, look=(0.5 * s, 0.0), faceTint='#c9e6a0', expr='sad', brow_up=0.3)),    # fica verde
        (2.76, dict(squash=1.14, head_dy=-24.0, expr='shock', mouth='BIG', arm_fk={'R': (55.0, 120.0), 'L': (-55.0 * s, -120.0 * s)},
                    hand_shape={'R': 'open', 'L': 'open'}, look=(0.0, 0.0))),                                         # "PROVARAM": take
        (2.92, dict(squash=1.06, head_dy=-12.0)),
        (3.10, dict(squash=0.92, head_dy=10.0, expr='sad', mouth='M', arm_fk={'R': (40.0, 140.0), 'L': (-40.0 * s, -140.0 * s)},
                    teeth='grit', grit_curve=0.08)),                                                                   # ECA: mãos na boca
        (3.80, dict(squash=0.94)),
    ])


def extra(tl, e):
    i = int(round(tl * 12))
    d = c07.chew(tl, e) if i < 24 else {}
    if i in (33, 34): d.update(pop=0.9, pop_st=0.55)
    elif i in (35, 36): d.update(pop=0.5, pop_st=0.75)
    return d


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if 44.70 <= t < 46.5:
        PGN.stamp_text(im, 'VÔMITO DE URUBU', 540, 1250, 84, t - 45.26, rot=-4, color=(110, 140, 40), bg=(250, 244, 226))
    if t >= 47.70:
        PGN.comic(im, 'ECA!', 540, 360, 120, t - 47.70, col=(180, 230, 120))
    return im


SHOT = PGN.Shot('c12', 0, T0, T1, c07.cam, main='gordo',
                actors=[dict(name='gordo', style='provador_g', XW=PV.XG, ZW=PV.ZP, fk=keys(22.0, 1, True), feet=PV.FEET_G, seed=11, extra=extra),
                        dict(name='magro', style='provador_m', XW=PV.XM, ZW=PV.ZP, fk=keys(-22.0, -1, False), feet=PV.FEET_M, seed=12, extra=extra)],
                fx=c07.fx, overlay=over)

if __name__ == '__main__':
    SHOT.run()
