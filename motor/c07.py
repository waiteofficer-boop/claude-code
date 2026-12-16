"""PLANO C7 (25,50-29,30 s): "PROVARAM. Veredito: carneiro... ou veado. Só faltou o sal."
PRINCÍPIOS:
- ANTECIPAÇÃO: os dois inclinam para trás 1 desenho antes de levar a carne à boca.
- SQUASH & STRETCH: a bochecha estica e achata a cada mastigada (boca alternando).
- EXAGERO + APELO: o gordo de olho fechado de prazer com brilhos (cara de gourmet); o magro de "sommelier" (piada visual 2).
- AÇÃO SECUNDÁRIA: o magro tira o saleiro e sacode no "só faltou o sal".
- TIMING: o "veredito" do gordo é o dedo erguido, segurado 6 desenhos."""
import carne_base as CB
import plano_gen as PGN
import atua as AT
import provadores as PV

T0, T1 = 25.50, 29.30


def keys(th, s, gordo):
    B = PV.base(th)
    K = [(0.00, dict(B, lean=-6.0, squash=0.97, arm_fk={'R': (20.0, 60.0), 'L': (6.0 * s, -14.0 * s)}, hand_shape={'R': 'fist', 'L': 'relax'})),   # antecipa
         (0.08, dict(lean=4.0, squash=1.02, arm_fk=dict(PV.EAT), mouth='O', look=(0.0, 0.3))),                                                        # PROVARAM
         (0.33, dict(arm_fk=dict(PV.CHEW), mouth='M'))]
    if gordo:
        K += [(0.55, dict(expr='happy', eye_arc='up', teeth='grin', brow_ang=-0.4, fx=['sparkle'], htilt=-6.0)),
              (0.68, dict(arm_fk={'R': (-150.0, 20.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)})),  # veredito
              (1.40, dict(arm_fk={'R': (-148.0, 22.0), 'L': (6.0, -14.0)})),
              (2.10, dict(arm_fk={'R': (-40.0, 90.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'open', 'L': 'relax'})),
              (2.88, dict(arm_fk=dict(PV.CHEW), hand_shape={'R': 'fist', 'L': 'relax'}, expr='happy', eye_arc='up', fx=[]))]
    else:
        K += [(0.55, dict(expr='smug', lid=(0.45, -0.2, 0.15), teeth='smirk', htilt=-10.0, look=(0.3, -0.3))),
              (2.80, dict(arm_fk={'R': (30.0, 100.0), 'L': (-60.0, -95.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, expr='neutral', lid=(0.40, 0.0, 0.2), look=(-0.3, -0.5))),  # pega o saleiro
              (2.95, dict(arm_fk={'R': (30.0, 100.0), 'L': (-75.0, -110.0)}))]
    K.append((3.80, dict()))
    return AT.filled(K)


def chew(tl, e):
    i = int(round(tl * 12))
    if 4 <= i and e.get('mouth') in ('M', None) and e.get('teeth') != 'grin':
        return dict(mouth=('A' if i % 4 < 2 else 'M'), jaw=0.25)
    return {}


def fx(f, tl, shot, info):
    return CB.chuva(shot, f, 20.0, 0.0, n=60, area=(-3.0, 3.0, -2.0, 2.0), seed=61)


def cam(tl):
    k = PGN.ease(tl / 3.8)
    return dict(pos=[0.05, 1.42, PV.ZP + 2.9 - 0.25 * k], look=[0.05, 1.22, PV.ZP])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 25.54:
        PGN.stamp_text(im, 'PROVARAM!', 540, 1250, 110, t - 25.54, rot=-5, bg=(250, 244, 226)) if t < 26.8 else None
    if t >= 26.90:
        PGN.stamp_text(im, 'CARNEIRO?', 300, 1250, 78, t - 26.90, rot=-6, color=(40, 120, 60), bg=(250, 244, 226))
    if t >= 27.72:
        PGN.stamp_text(im, 'OU VEADO?', 780, 1250, 78, t - 27.72, rot=5, color=(150, 90, 30), bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('c07', 0, T0, T1, cam, main='gordo',
                actors=[dict(name='gordo', style='provador_g', XW=PV.XG, ZW=PV.ZP, fk=keys(22.0, 1, True), feet=PV.FEET_G, seed=11, extra=chew),
                        dict(name='magro', style='provador_m', XW=PV.XM, ZW=PV.ZP, fk=keys(-22.0, -1, False), feet=PV.FEET_M, seed=12, extra=chew,
                             post=lambda lim, P, tl: PV.salt(lim, P, tl, 2.85, 3.80))],
                fx=fx, overlay=over)

if __name__ == '__main__':
    SHOT.run()
