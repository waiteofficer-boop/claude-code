"""J1 (0,00-3,40) GANCHO: "Esse cachorro pagou um curativo... por TREZE ANOS."
PRINCÍPIOS: APELO (o Elad mostra o rolo de atadura; o Jack sentado ao lado, de pata enfaixada, abanando o rabo);
ANTECIPAÇÃO (encolhe antes do "TREZE ANOS"); ARCO (os braços abrem girando no ombro, cotovelos para fora, gesto dentro do quadro);
TIMING (o carimbo bate no "TREZE"); AÇÃO SECUNDÁRIA (o Jack inclina a cabeça e olha para o Elad no fim)."""
import jk_base as B
import plano_gen as PGN
import atua as AT

G = PGN.G
T0, T1 = 0.0, 3.40
XE, ZE = 0.02, 1.4
XJ, ZJ = 0.55, 1.65
FEET = {'R': (540.0 - 74.0, G), 'L': (540.0 + 44.0, G)}
INICIO = B.elad_base(th=24.0, hth=20.0, arm_fk={'R': (35.0, 70.0), 'L': (4.0, 14.0)}, hand_shape={'R': 'fist', 'L': 'lado'}, lean=3.0, htilt=-3.0, expr='neutral')
KEYS = AT.filled([
    (0.00, dict(INICIO)),
    (0.25, dict(arm_fk={'R': (58.0, 98.0), 'L': (10.0, 30.0)}, htilt=-8.0, head_dy=-6.0, lean=6.0)),        # já entra gesticulando: estica o rolo pra câmera
    (0.50, dict(arm_fk={'R': (45.0, 80.0), 'L': (4.0, 14.0)}, htilt=-6.0, head_dy=-4.0, lean=3.0)),        # "pagou": mostra o rolo
    (1.10, dict(arm_fk={'R': (40.0, 74.0), 'L': (4.0, 14.0)}, htilt=4.0, look=(0.6, 0.6))),                 # "curativo...": olha o Jack
    (1.85, dict(squash=0.95, head_dy=10.0, look=(0.0, 0.0))),                                                # antecipação
    (2.00, dict(arm_fk={'R': (34.0, 95.0), 'L': (20.0, 40.0)}, squash=1.0, head_dy=2.0)),                    # breakdown (desenho mais rápido)
    (2.12, dict(squash=1.05, head_dy=-6.0, arm_fk={'R': (30.0, 110.0), 'L': (35.0, 85.0)}, sh_up={'R': (0.0, 14.0), 'L': (0.0, 14.0)},
                hand_shape={'R': 'fist', 'L': 'open'}, expr='shock', brow_up=0.5)),                          # "TREZE ANOS"
    (2.30, dict(arm_fk={'R': (30.0, 112.0), 'L': (38.0, 92.0)}, squash=1.07)),                               # passa do ponto
    (2.45, dict(arm_fk={'R': (30.0, 108.0), 'L': (33.0, 82.0)}, squash=1.03)),                               # assenta
    (3.05, dict(arm_fk={'R': (30.0, 66.0), 'L': (6.0, 14.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, expr='happy', eye_arc='up', look=(0.6, 0.7), htilt=8.0)),
    (3.40, dict()),
])


def jack_state(tl):
    t = tl + T0
    d = dict(X=XJ, Z=ZJ, th=-70.0, pose='pata' if t < 2.0 else 'sentado', curativo=True, feliz=1.0 if t > 2.9 else 0.0, lingua=t > 2.2, boca=0.4 if t > 2.2 else 0.0,
             olhar=(-0.5, 0.6) if t > 2.6 else (0.3, 0.0), orelha=0.6)
    return d


def cam(tl):
    k = PGN.ease(min(1.0, max(0.0, tl / 1.6)))                       # gancho com movimento (testador): a câmera já entra andando, 1,6 s
    return dict(pos=[0.22 + 0.10 * (1 - k), 1.05, ZE + 3.3 + 0.9 * (1 - k)], look=[0.22 + 0.06 * (1 - k), 0.80, ZE])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 2.12: PGN.stamp_text(im, '13 ANOS', 540, 1770, 130, t - 2.12, rot=-5, bg=(250, 244, 226))
    return im


def extra(tl, e):
    return dict(smear_k=True) if int(round(tl * 12)) == 24 else {}


SHOT = PGN.Shot('j01', 0, T0, T1, B.fix(cam, 46, -0.1), main='elad', pigs=[B.jack('jack', jack_state)],
                actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=KEYS, feet=FEET, seed=1, talk=True, extra=extra, post=lambda lim, P, tl: B.rolo(lim, P, tl, 'R'))], overlay=over)
if __name__ == '__main__':
    SHOT.run()
