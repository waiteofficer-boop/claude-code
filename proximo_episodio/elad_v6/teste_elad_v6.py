"""TESTE do Elad v6 (pedido do Waite): ~5,6 s, sem crédito novo. Fala o gancho já gravado ("Esse cachorro pagou um curativo... por TREZE ANOS"),
aponta pra cima, se encolhe (antecipação) e leva o TAKE no "TREZE ANOS", depois sorri, pisca e respira. Cenário do correio (cena 0), câmera entrando."""
import jk_base as B
import plano_gen as PGN
import elad_v6
import atua as AT

PGN.RECORTE = True                     # só a sombra suave (sem borda)
G = PGN.G
T0, T1 = 0.0, 5.6
XE, ZE = 0.25, 1.4
FEET = {'R': (540.0 - 60.0, G), 'L': (540.0 + 50.0, G)}
INI = B.elad_base(th=20.0, hth=16.0, arm_fk={'R': (20.0, 40.0), 'L': (6.0, 14.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, expr='happy', htilt=-3.0)
KEYS = AT.filled([
    (0.00, dict(INI)),
    (0.30, dict(arm_fk={'R': (-60.0, 40.0), 'L': (10.0, 30.0)}, htilt=-6.0, lean=4.0)),                       # já entra gesticulando
    (0.55, dict(arm_fk={'R': (-145.0, 25.0), 'L': (30.0, 70.0)}, hand_shape={'R': 'point', 'L': 'fist'}, htilt=-8.0, look=(0.5, 0.6))),   # "pagou": aponta pra cima
    (1.10, dict(arm_fk={'R': (-140.0, 30.0), 'L': (30.0, 70.0)}, htilt=6.0, look=(0.0, 0.0))),                 # "curativo..."
    (1.85, dict(squash=0.94, head_dy=12.0, arm_fk={'R': (-40.0, 60.0), 'L': (20.0, 60.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),   # antecipação
    (2.00, dict(squash=1.0, head_dy=2.0, arm_fk={'R': (-45.0, -20.0), 'L': (45.0, 20.0)})),                    # breakdown
    (2.12, dict(squash=1.07, head_dy=-8.0, arm_fk={'R': (-52.0, -30.0), 'L': (52.0, 30.0)}, hand_shape={'R': 'open', 'L': 'open'},
                expr='shock', brow_up=0.6, spike=0.6)),                                                         # "TREZE ANOS": TAKE
    (2.30, dict(squash=1.09, arm_fk={'R': (-56.0, -34.0), 'L': (56.0, 34.0)}, spike=0.8)),                     # passa do ponto
    (2.50, dict(squash=1.03, arm_fk={'R': (-50.0, -28.0), 'L': (50.0, 28.0)}, spike=0.4)),                     # assenta
    (3.40, dict(squash=1.0, expr='happy', spike=0.0, brow_up=0.0, arm_fk={'R': (30.0, 100.0), 'L': (30.0, 100.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, htilt=8.0)),   # sorri
    (3.90, dict(htilt=8.0, shrug=0.0, head_dy=4.0, eye_arc='up', teeth='grin')),                                  # ri: ombros tremendo
    (4.15, dict(htilt=-8.0, shrug=14.0, head_dy=-6.0)), (4.40, dict(htilt=8.0, shrug=0.0, head_dy=4.0)),
    (4.65, dict(htilt=-8.0, shrug=14.0, head_dy=-6.0)), (4.90, dict(htilt=6.0, shrug=0.0, head_dy=3.0)),
    (5.15, dict(htilt=-5.0, shrug=10.0, head_dy=-4.0, eye_arc=None, teeth=None, look=(0.3, 0.2))),
    (5.60, dict(htilt=4.0, shrug=0.0, head_dy=0.0, look=(0.0, 0.0))),
])


def cam(tl):
    k = PGN.ease(min(1.0, tl / 2.0))
    k2 = PGN.ease(max(0.0, (tl - 2.0) / 3.6))                     # continua empurrando devagar até o fim
    return dict(pos=[0.30 + 0.10 * (1 - k) - 0.06 * k2, 1.00, ZE + 3.5 + 0.8 * (1 - k) - 0.45 * k2], look=[0.30 - 0.04 * k2, 0.82, ZE])


def over(im, tq, tf, shot, qd):
    if tq >= 2.12: PGN.stamp_text(im, '13 ANOS', 540, 1770, 130, tq - 2.12, rot=-5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('teste_elad_v6', 0, T0, T1, B.fix(cam, 44, -0.16), main='elad',
                actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=KEYS, feet=FEET, seed=1, talk=True)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
