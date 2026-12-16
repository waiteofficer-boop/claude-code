"""PLANO 11 (57,0-61,6 s): o Elad pergunta e chama o comentário; termina na 1ª pose do plano 1 (LOOP).
Princípios: ANTECIPAÇÃO (recua antes de apontar, 58,6 s), ENCENAÇÃO + APELO (aponta para a câmera no "Comenta", 58,9 s),
ARCOS (o dedo vai em arco: EUA à esquerda 59,2 s, Inglaterra à direita 59,84 s), FOLLOW-THROUGH (topete), EASE IN/OUT (volta à pose do início)."""
import math
import plano_gen as PGN
import plano1 as P1
import plano2 as P2
import atua as AT

T0, T1 = 57.0, 61.6
B = dict(P1.B); B['xf'] = dict(sy_top=1.0, sy_bot=1.0, sx=1.0)
FEET = {'R': (540.0 - 74.0, PGN.G), 'L': (540.0 + 44.0, PGN.G)}
KEYS = [
    (0 / 12, dict(B, lean=4.0, head_dy=6.0, htilt=-4.0, brow_up=0.15, look=(0.1, 0.0),
                  arm_fk={'R': (-20.0, 130.0), 'L': (4.0, 12.0)}, hand_shape={'R': 'fist', 'L': 'lado'})),       # mão no queixo, pensando
    (6 / 12, dict(lean=9.0, head_dy=12.0, htilt=-7.0, brow_up=0.30, x=548.0)),                                      # "com quem cê DARIA": inclina para a câmera
    (16 / 12, dict(lean=9.5, head_dy=13.0)),
    (19 / 12, dict(lean=-3.0, x=536.0, squash=0.95, head_dy=14.0, arm_fk={'R': (-40.0, 40.0), 'L': (4.0, 12.0)}, hand_shape={'R': 'fist', 'L': 'lado'},
                   brow_up=-0.1)),                                                                                  # ANTECIPAÇÃO: recua
    (21 / 12, dict(lean=7.0, x=546.0, squash=1.05, head_dy=-4.0, arm_fk={'R': (70.0, 25.0), 'L': (4.0, 12.0)}, sh_up={'R': (8.0, 10.0), 'L': (0.0, 0.0)},
                   hand_shape={'R': 'point', 'L': 'lado'}, expr='smug', brow_up=0.25)),                               # "COMENTA": aponta para você
    (22 / 12, dict(arm_fk={'R': (74.0, 22.0), 'L': (4.0, 12.0)}, lean=8.0)),                                           # passa do ponto
    (23 / 12, dict(arm_fk={'R': (69.0, 26.0), 'L': (4.0, 12.0)}, lean=7.0)),                                           # assenta
    (25 / 12, dict(arm_fk={'R': (-60.0, 150.0), 'L': (4.0, 12.0)}, th=26.0, look=(-0.6, -0.2), hth=10.0)),               # "EUA": o dedo vai em arco para a esquerda (para cima)
    (26 / 12, dict(arm_fk={'R': (-64.0, 152.0), 'L': (4.0, 12.0)})),
    (27 / 12, dict(arm_fk={'R': (-60.0, 150.0), 'L': (4.0, 12.0)})),
    (32 / 12, dict(arm_fk={'R': (-60.0, 150.0), 'L': (100.0, 14.0)}, hand_shape={'R': 'point', 'L': 'point'}, look=(0.6, -0.2), hth=36.0)),   # "INGLATERRA": a outra mão aponta à direita
    (33 / 12, dict(arm_fk={'R': (-60.0, 150.0), 'L': (104.0, 12.0)})),
    (34 / 12, dict(arm_fk={'R': (-60.0, 150.0), 'L': (100.0, 14.0)})),
    (43 / 12, dict(arm_fk={'R': (-20.0, 60.0), 'L': (30.0, 20.0)}, hand_shape={'R': 'open', 'L': 'open'}, look=(0.1, 0.0), hth=26.0, expr='neutral',
                   lean=2.0, x=542.0, brow_up=0.1)),                                                                  # "porque... lembra": desce os braços
    (49 / 12, dict(B, x=540.0, lean=0.0, head_dy=0.0, htilt=0.0, brow_up=0.0, look=(0.0, 0.0))),                       # = 1ª pose do plano 1 (LOOP)
    (56 / 12, dict(B)),
]
FK = AT.filled(KEYS)


def cam(tl):
    a = dict(pos=[0.0, 1.30, 2.0 + 2.75], look=[0.0, 0.96, 2.0])                  # plano médio fechado (cabeça e mãos inteiras)
    b = dict(pos=[0.25, 1.36, 2.0 + 3.40], look=[0.10, 1.015, 2.0])               # = câmera do 1º quadro do plano 1 (LOOP)
    k = PGN.ease((tl - 3.6) / 0.95)
    return dict(pos=[a['pos'][j] + (b['pos'][j] - a['pos'][j]) * k for j in range(3)], look=[a['look'][j] + (b['look'][j] - a['look'][j]) * k for j in range(3)])


def extra(tl, e):
    if int(round(tl * 12)) == 20: return dict(smear_k=True)
    return {}


def overlay(im, tq, tf, shot, qd):
    t = tq + T0
    for kind, t_in, x in (('us', 59.20, 230), ('uk', 59.84, 850)):
        if t_in <= t < 60.9:
            k = t - t_in
            F = P2.flag(kind, t, 220)
            if kind == 'uk': F = F.transpose(P2.Image.FLIP_LEFT_RIGHT)
            sc = 1.0 + 0.5 * max(0.0, 1 - k / 0.12) - 0.08 * math.sin(min(1, k / 0.25) * math.pi)
            if t > 60.6: sc *= max(0.01, 1 - (t - 60.6) / 0.3)
            F = F.resize((max(1, int(F.width * sc)), max(1, int(F.height * sc))))
            im.paste(F, (int(x - F.width / 2), int(1010 - F.height / 2)), F)
    if 58.90 <= t < 60.9:
        PGN.label(im, 'COMENTA:', 540, 250, 60, int((t - 58.90) / 0.05), fill=(170, 30, 40))
    if 59.20 <= t < 60.9:
        PGN.stamp_text(im, 'EUA', 230, 1290, 84, t - 59.20, rot=-6, bg=(250, 244, 226))
    if 59.84 <= t < 60.9:
        PGN.stamp_text(im, 'INGLATERRA', 790, 1290, 60, t - 59.84, color=(30, 60, 140), rot=5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('plano11', 0, T0, T1, cam, main='elad',
                actors=[dict(name='elad', style='elad', XW=0.0, ZW=2.0, fk=FK, feet=FEET, seed=1, talk=True, extra=extra)], overlay=overlay)

if __name__ == '__main__':
    SHOT.run()
