"""PLANO 5 (15,9-21,6 s): o porco era do Charles Griffin (britânico) e ele ficou FURIOSO.
Princípios: FOLLOW-THROUGH (bate o pé e para; o chapéu continua subindo e só depois assenta, 20,64 s),
EXAGERO (fica vermelho e solta vapor, 20,70 s), ANTECIPAÇÃO (encolhe antes da pisada, 20,26 s), AÇÃO SECUNDÁRIA (bandeira britânica pula, 19,48 s)."""
import math
import numpy as np
from PIL import Image, ImageDraw
import plano_gen as PGN
import atua as AT

T0, T1 = 15.9, 21.6
XG, ZG = -0.30, 2.0
PX, PZ = 0.62, 2.05
FEET = {'R': (540.0 - 66.0, PGN.G), 'L': (540.0 + 52.0, PGN.G)}
FOOT_UP = {'R': (540.0 - 70.0, PGN.G - 62.0), 'L': (540.0 + 52.0, PGN.G)}
HIPS = {'R': (-62.0, 84.0), 'L': (62.0, -84.0)}
B = dict(th=30.0, hth=34.0, x=540.0, lean=12.0, hip_tilt=3.0, sh_tilt=-4.0, head_dy=10.0, htilt=6.0, squash=1.0, brow_up=0.35, cap_dy=0.0, shrug=0.0,
         look=(0.5, 0.55), arm_fk={'R': (24.0, 58.0), 'L': (34.0, 52.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)},
         hand_shape={'R': 'open', 'L': 'open'}, expr='shock', mouth='O', feet=dict(FEET))
KEYS = [
    (0 / 12, dict(B)),                                                                                    # debruça preocupado sobre o porco tonto
    (8 / 12, dict(lean=13.5, arm_fk={'R': (28.0, 62.0), 'L': (38.0, 56.0)}, head_dy=12.0)),
    (12 / 12, dict(lean=13.0)),
    (14 / 12, dict(lean=-5.0, head_dy=-6.0, htilt=-6.0, look=(-0.2, -0.1), brow_up=0.1, arm_fk={'R': (6.0, 128.0), 'L': dict(HIPS)['L']},
                   hand_shape={'R': 'fist', 'L': 'fist'}, expr='smug', mouth='M', squash=1.03)),          # "Charles GRIFFIN": polegar no peito, queixo para cima
    (15 / 12, dict(lean=-7.0, squash=1.05)),                                                              # passa do ponto
    (16 / 12, dict(lean=-4.0, squash=1.02)),                                                              # assenta
    (25 / 12, dict(lean=-4.5)),
    (27 / 12, dict(arm_fk=dict(HIPS), squash=1.05, lean=-6.0, look=(-0.1, -0.1))),                       # "companhia da Baía de Hudson": mãos na cintura, peito estufado
    (28 / 12, dict(squash=1.07)),
    (29 / 12, dict(squash=1.04)),
    (48 / 12, dict(squash=1.04, lean=-5.0)),
    (50 / 12, dict(look=(0.5, 0.55), expr='suspicious', lean=4.0, head_dy=6.0, brow_up=-0.1, htilt=4.0)),  # "e ele": olha o porco de novo...
    (53 / 12, dict(squash=0.88, head_dy=24.0, shrug=20.0, lean=2.0, arm_fk={'R': (6.0, 128.0), 'L': (-6.0, -128.0)}, expr='angry', mouth='M',
                   brow_up=-0.3, look=(0.3, 0.3))),                                                       # ANTECIPAÇÃO: encolhe, punhos no peito
    (55 / 12, dict(squash=0.87, head_dy=25.0)),                                                           # segura
    (56 / 12, dict(feet=dict(FOOT_UP), squash=0.95, head_dy=14.0)),                                       # ergue o pé
    (57 / 12, dict(feet=dict(FEET), squash=1.10, head_dy=-12.0, shrug=36.0, arm_fk={'R': (-26.0, 14.0), 'L': (26.0, -14.0)}, cap_dy=-62.0,
                   mouth='BIG', expr='angry', brow_up=-0.5, look=(0.0, 0.0), htilt=0.0)),                  # PISA: estica, braços para baixo, o chapéu decola
    (58 / 12, dict(squash=0.93, cap_dy=-84.0, head_dy=2.0)),                                              # o corpo parou; o chapéu continua (follow-through)
    (59 / 12, dict(squash=1.03, cap_dy=-30.0)),
    (60 / 12, dict(squash=1.0, cap_dy=4.0)),                                                              # o chapéu cai e assenta
    (61 / 12, dict(cap_dy=0.0)),
]
FK = AT.filled(KEYS)


def extra(tl, e):
    t = tl + T0
    if int(round(tl * 12)) == 57:
        return dict(smear_k=True)                         # a pisada: desenho mais rápido (linhas de impacto no pé)
    if t >= 20.70:                                       # tremendo de raiva: punhos e ombros
        i = int(round(tl * 12))
        a = 3.0 * (1 if i % 2 else -1)
        return dict(arm_fk={'R': (-26.0 + a, 14.0), 'L': (26.0 - a, -14.0)}, shrug=36.0 + a)
    return {}


def cast(tl):
    t = tl + T0
    if t >= 20.65:
        return dict(skin='#f27a62', skin_sh='#d0503e')     # vermelho de raiva
    if t >= 20.55:
        return dict(skin='#ffb4a0', skin_sh='#e58a74')
    return {}


def pig(tl):
    t = tl + T0
    i = int(round(tl * 12))
    return dict(X=PX, Z=PZ, th=-120.0, tonto=True, fase=t * 6.0, sway=0.03 * math.sin(t * 7), sq=0.10 + 0.06 * math.sin(t * 9),
                aberta=0.3, sorriso=0.2, rabo=0.3 * math.sin(i))


def cam(tl):
    k = PGN.ease(tl / 1.2)
    return dict(pos=[0.08, 1.30, ZG + 4.2 + 0.3 * (1 - k)], look=[0.08, 0.80, ZG])


def overlay(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 16.94:
        PGN.label(im, 'CHARLES GRIFFIN', 540, 250, 60, int((t - 16.94) / 0.045), fill=(170, 30, 40))
    if t >= 17.96:
        PGN.label(im, 'COMPANHIA DA BAÍA DE HUDSON', 540, 345, 40, int((t - 17.96) / 0.03))
    if t >= 19.48 and t < 20.5:                           # bandeira britânica pula (ação secundária)
        import plano2 as P2
        k = t - 19.48
        F = P2.flag('uk', t, 220)
        sc = 1.0 + 0.5 * max(0.0, 1 - k / 0.12) - 0.08 * math.sin(min(1, k / 0.25) * math.pi)
        F = F.resize((int(F.width * sc), int(F.height * sc)))
        im.paste(F, (int(880 - F.width / 2), int(640 - F.height / 2)), F)
    a = qd['actors'].get('griffin')
    if a and 20.62 <= t < 20.95:                           # linhas de impacto da pisada
        d = ImageDraw.Draw(im)
        fx, fy = shot.to_screen(qd['f'], dict(XW=a['XW'], ZW=a['ZW']), a['feet']['R'])
        for j in range(5):
            ang = math.pi * (0.95 + 0.11 * j) + 0.15
            d.line((fx + 60 * math.cos(ang), fy + 25 * math.sin(ang), fx + 130 * math.cos(ang), fy + 55 * math.sin(ang)), fill=(30, 20, 20), width=7)
            d.line((fx - 60 * math.cos(ang), fy + 25 * math.sin(ang), fx - 130 * math.cos(ang), fy + 55 * math.sin(ang)), fill=(30, 20, 20), width=7)
    if a and t >= 20.65:                                  # vapor saindo das orelhas
        d = ImageDraw.Draw(im)
        hx, hy = shot.to_screen(qd['f'], dict(XW=a['XW'], ZW=a['ZW']), a['head'])
        rng = np.random.default_rng(1)
        for j in range(7):
            ph = ((t - 20.65) * 1.6 + j / 7.0) % 1.0
            for sd in (-1, 1):
                x = hx + sd * (95 + 70 * ph) + 12 * math.sin(ph * 9 + j)
                y = hy - 10 - 230 * ph
                r = 18 + 40 * ph
                al = int(235 * (1 - ph))
                L = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
                dl.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=(250, 250, 250, al), outline=(120, 120, 120, al), width=4)
                im.paste(L, (0, 0), L)
    return im


ACT = dict(name='griffin', style='griffin', XW=XG, ZW=ZG, fk=FK, feet=FEET, extra=extra, cast=cast, seed=5)
SHOT = PGN.Shot('plano5', 0, T0, T1, cam, actors=[ACT], pigs=[dict(name='porco', state=pig)], overlay=overlay, main='griffin')
KEYSHEET = [(0, 'debruca preocupado', 'POSE A POSE'), (14, '"Charles GRIFFIN": polegar no peito', 'APELO 17,07 s'), (27, 'maos na cintura, peito estufado', 'SQUASH/STRETCH 18,15 s'),
            (53, 'encolhe, punhos no peito', 'ANTECIPACAO 20,32 s'), (57, 'PISA: o chapeu decola', 'EXAGERO 20,65 s'), (58, 'o corpo para, o chapeu continua', 'FOLLOW-THROUGH 20,73 s'),
            (60, 'o chapeu cai e assenta', 'SETTLE 20,90 s'), (64, 'vermelho, vapor, tremendo', 'EXAGERO 21,23 s')]
ARMSTRIP = (48, 64)
ARMKEY = 'R'

if __name__ == '__main__':
    SHOT.run()
