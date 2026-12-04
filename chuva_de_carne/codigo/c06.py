"""PLANO C6 (21,00-25,50 s): "Aí chegaram dois homens. Olharam pra carne... olharam pro céu... e fizeram o quê?"
PRINCÍPIOS:
- ENCENAÇÃO: os dois em silhueta oposta (gordo e baixo x magro e alto), a carne no chão entre eles.
- AÇÃO SECUNDÁRIA: o gordo tira o chapéu-coco para cumprimentar; o magro ajeita a cartola.
- TIMING / RITMO: olham para baixo e para cima no compasso da fala, os dois juntos (piada de dupla).
- ANTECIPAÇÃO: no "fizeram o quê?" viram devagar para a câmera e seguram: a pergunta fica no ar.
- OVERLAP: a cabeça chega 1 desenho depois do corpo em cada virada."""
import carne_base as CB
import plano_gen as PGN
import atua as AT
import provadores as PV

T0, T1 = 21.00, 25.50


def keys(th, s):
    B = PV.base(th)
    return AT.filled([
        (0.00, dict(B)),
        (0.30, dict(arm_fk={'R': (-110.0, 70.0), 'L': (6.0 * s, -14.0 * s)}, hand_shape={'R': 'open', 'L': 'relax'}, expr='happy', eye_arc='up', lean=-3.0)),  # cumprimenta
        (0.80, dict(arm_fk={'R': (-104.0, 66.0), 'L': (6.0 * s, -14.0 * s)})),
        (1.10, dict(arm_fk=dict(PV.REST), hand_shape={'R': 'relax', 'L': 'relax'}, expr='neutral', eye_arc=None, lean=0.0)),
        (1.46, dict(lean=12.0, head_dy=14.0, htilt=8.0 * s, look=(0.1 * s, 1.0), brow_up=0.2)),           # "olharam pra carne"
        (2.10, dict(lean=13.0, head_dy=15.0)),
        (2.60, dict(lean=-8.0, head_dy=-10.0, htilt=-4.0 * s, look=(0.0, -1.0), brow_up=0.4, mouth='O')),     # "olharam pro céu"
        (3.20, dict(lean=-9.0, head_dy=-11.0)),
        (3.66, dict(lean=0.0, head_dy=0.0, th=12.0 * (1 if th > 0 else -1), hth=6.0 * (1 if th > 0 else -1), look=(0.0, 0.0), expr='suspicious',
                    lid=(0.40, 0.3, 0.2), brow_up=0.1, mouth='M', htilt=0.0)),                                  # "e fizeram o quê?" -> câmera
        (4.50, dict()),
    ])


def fx(f, tl, shot, info):
    return CB.chuva(shot, f, 20.0, 0.0, n=60, area=(-3.0, 3.0, -2.0, 2.0), seed=61)


def cam(tl):
    k = PGN.ease(tl / 1.2)
    return dict(pos=[0.05, 1.25, PV.ZP + 4.4 - 0.3 * k], look=[0.05, 0.95 - 0.30 * (1 - k), PV.ZP - 0.3 * (1 - k)])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 21.05:
        PGN.label(im, 'DOIS HOMENS', 540, 230, 70, int((t - 21.05) / 0.05), fill=(40, 30, 25))
    if t >= 24.66:
        PGN.comic(im, '?', 540, 470, 110, t - 24.66)
    return im


SHOT = PGN.Shot('c06', 0, T0, T1, cam, main='gordo',
                actors=[dict(name='gordo', style='provador_g', XW=PV.XG, ZW=PV.ZP, fk=keys(30.0, 1), feet=PV.FEET_G, seed=11),
                        dict(name='magro', style='provador_m', XW=PV.XM, ZW=PV.ZP, fk=keys(-30.0, -1), feet=PV.FEET_M, seed=12)],
                fx=fx, overlay=over)

if __name__ == '__main__':
    SHOT.run()
