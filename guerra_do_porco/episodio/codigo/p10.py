"""PLANO 10 (50,0-57,0 s): a ilha hoje: a estátua do porco "KAISER WIL-HAM".
Princípios: EASE IN/OUT (a câmera sai do rosto da estátua e revela o Elad, 50,0-51,5 s), ANTECIPAÇÃO + ARCO (aponta para a estátua, 51,82 s),
SQUASH/STRETCH (brilho pulsando na batata da boca, 53,14 s), TIMING + APELO (piscadinha no "Ham", 55,16 s), AÇÃO SECUNDÁRIA (ri com os ombros, 56,4 s)."""
import math
from PIL import Image, ImageDraw
import plano_gen as PGN
import plano1 as P1
import atua as AT

T0, T1 = 50.0, 57.0
XE, ZE = -0.30, -0.9
MOUTH = (1.19, 1.97, -2.30)                       # batata na boca do porco de bronze (mundo)
FEET = {'R': (540.0 - 70.0, PGN.G), 'L': (540.0 + 50.0, PGN.G)}
B = dict(P1.B); B['xf'] = dict(sy_top=1.0, sy_bot=1.0, sx=1.0); B.update(look=(0.5, -0.4), hth=34.0)
GESTO = dict(arm_fk={'R': (-20.0, 105.0), 'L': (4.0, 14.0)}, hand_shape={'R': 'open', 'L': 'lado'})
POINT = {'R': (-62.0, 84.0), 'L': (128.0, 8.0)}
KEYS = [
    (0 / 12, dict(B)),
    (12 / 12, dict(GESTO, lean=4.0, head_dy=4.0, look=(0.1, 0.0), hth=20.0)),                                      # "hoje": fala com a gente
    (13 / 12, dict(arm_fk={'R': (-23.0, 110.0), 'L': (4.0, 14.0)}, lean=4.5)),
    (15 / 12, dict(arm_fk={'R': (-20.0, 104.0), 'L': (-20.0, 40.0)}, squash=0.95, head_dy=10.0, lean=-2.0, hand_shape={'R': 'open', 'L': 'fist'})),   # ANTECIPAÇÃO
    (19 / 12, dict(arm_fk={'R': (-40.0, 70.0), 'L': (-8.0, 62.0)}, squash=0.94, head_dy=11.0)),                   # segura
    (20 / 12, dict(arm_fk={'R': (-62.0, 84.0), 'L': (12.0, 84.0)}, squash=1.0, head_dy=2.0, look=(0.6, -0.5), hth=36.0)),   # breakdown: o cotovelo primeiro
    (21 / 12, dict(arm_fk={'R': (-62.0, 84.0), 'L': (78.0, 52.0)}, squash=1.03, hand_shape={'R': 'fist', 'L': 'point'})),   # o desenho mais rápido (smear)
    (22 / 12, dict(arm_fk=dict(POINT), squash=1.05, lean=6.0, x=546.0, hand_shape={'R': 'fist', 'L': 'point'}, sh_up={'R': (0.0, 0.0), 'L': (6.0, 14.0)},
                   brow_up=0.3, expr='smug')),                                                                       # "do PORCO": aponta a estátua (arco)
    (23 / 12, dict(arm_fk={'R': (-62.0, 84.0), 'L': (133.0, 6.0)}, lean=7.0)),                                         # passa do ponto
    (24 / 12, dict(arm_fk=dict(POINT), lean=6.0)),                                                                     # assenta
    (40 / 12, dict(arm_fk={'R': (-62.0, 84.0), 'L': (126.0, 9.0)}, lean=5.5)),
    (44 / 12, dict(arm_fk={'R': (-4.0, 12.0), 'L': (4.0, 12.0)}, hand_shape={'R': 'lado', 'L': 'lado'}, th=18.0, hth=14.0, look=(0.0, 0.0), lean=0.0,
                   x=540.0, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, expr='neutral', brow_up=0.1)),                   # "e o nome dele": vira para nós
    (60 / 12, dict(GESTO, th=18.0, hth=14.0, hand_shape={'R': 'point', 'L': 'lado'}, arm_fk={'R': (-20.0, 140.0), 'L': (4.0, 12.0)}, brow_up=0.2)),   # dedo para cima
    (62 / 12, dict(expr='wink', htilt=-9.0, head_dy=4.0, brow_up=-0.1)),                                               # "HAM": piscadinha
    (65 / 12, dict(expr='smug', htilt=-6.0, head_dy=2.0)),
    (77 / 12, dict(expr='smug', htilt=-5.0)),
]
FK = AT.filled(KEYS)


def extra(tl, e):
    i = int(round(tl * 12))
    if i == 21: return dict(smear_k=True)
    if tl + T0 >= 56.44:                                 # ri: ombros sobem e descem (ação secundária)
        a = 10.0 * (1 if i % 2 else 0)
        return dict(shrug=a, mouth='BIG', jaw=0.5, expr='smug')
    return {}


def cam(tl):
    k = PGN.ease((tl - 0.15) / 1.4)
    a = dict(pos=[1.0, 2.05, 0.3], look=[0.95, 2.0, -2.35])                         # close no rosto da estátua
    b = dict(pos=[0.30, 1.25, ZE + 5.6], look=[0.30, 0.82, ZE])                        # revela o Elad do lado
    return dict(pos=[a['pos'][j] + (b['pos'][j] - a['pos'][j]) * k for j in range(3)], look=[a['look'][j] + (b['look'][j] - a['look'][j]) * k for j in range(3)])


def ham(im, cx, cy, s, k):
    sc = 1.0 + 0.5 * max(0.0, 1 - k / 0.12) - 0.08 * math.sin(min(1, k / 0.25) * math.pi)
    s *= sc
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.line((cx + 0.2 * s, cy + 0.2 * s, cx + 0.95 * s, cy + 0.95 * s), fill=(40, 30, 25, 255), width=int(0.30 * s))
    d.line((cx + 0.2 * s, cy + 0.2 * s, cx + 0.95 * s, cy + 0.95 * s), fill=(245, 238, 220, 255), width=int(0.18 * s))
    for dx, dy in ((0.95, 0.80), (0.80, 0.95)):
        d.ellipse((cx + dx * s - 0.15 * s, cy + dy * s - 0.15 * s, cx + dx * s + 0.15 * s, cy + dy * s + 0.15 * s), fill=(245, 238, 220, 255), outline=(40, 30, 25, 255), width=6)
    d.ellipse((cx - 0.75 * s, cy - 0.55 * s, cx + 0.45 * s, cy + 0.45 * s), fill=(232, 120, 120, 255), outline=(40, 30, 25, 255), width=9)
    d.ellipse((cx - 0.55 * s, cy - 0.38 * s, cx + 0.20 * s, cy + 0.25 * s), fill=(246, 170, 160, 255))
    d.arc((cx - 0.45 * s, cy - 0.30 * s, cx + 0.10 * s, cy + 0.15 * s), 200, 320, fill=(255, 235, 230, 255), width=8)
    im.paste(L, (0, 0), L)


def overlay(im, tq, tf, shot, qd):
    t = tq + T0
    d = ImageDraw.Draw(im)
    if t >= 50.10:
        PGN.label(im, 'A ILHA HOJE', 540, 240, 56, int((t - 50.10) / 0.05))
    if 53.0 <= t < 54.1:                                 # a batata da boca: brilho pulsando com squash/stretch
        x, y = shot.proj(qd['f'], *MOUTH)
        r = int(round((t - 53.14) * 12))
        sx, sy = {-1: (0.8, 0.8), 0: (1.35, 0.75), 1: (0.85, 1.25), 2: (1.08, 0.95)}.get(r, (1.0, 1.0)) if r < 3 else (1.0, 1.0)
        R = 70
        d.ellipse((x - R * sx, y - R * sy, x + R * sx, y + R * sy), outline=(255, 214, 40), width=10)
        d.ellipse((x - R * sx, y - R * sy, x + R * sx, y + R * sy), outline=(40, 30, 25), width=3)
        for j in range(8):
            a = j * math.pi / 4
            d.line((x + 1.25 * R * sx * math.cos(a), y + 1.25 * R * sy * math.sin(a), x + 1.6 * R * sx * math.cos(a), y + 1.6 * R * sy * math.sin(a)), fill=(255, 214, 40), width=8)
        if t >= 53.14:
            PGN.label(im, 'BATATA NA BOCA', int(min(800, x)), int(y - 170), 44, int((t - 53.14) / 0.04), fill=(170, 30, 40))
    if 54.18 <= t < 55.85:
        PGN.stamp_text(im, 'KAISER WIL-HAM', 540, 370, 84, t - 54.18, rot=-4)
    if t >= 55.88:
        ham(im, 840, 330, 80, t - 55.88)
        PGN.label(im, 'HAM = PRESUNTO', 470, 360, 58, int((t - 55.88) / 0.04), fill=(170, 30, 40))
    return im


SHOT = PGN.Shot('plano10', 4, T0, T1, cam, main='elad', main_t0=1.6,
                actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=FK, feet=FEET, seed=1, talk=True, extra=extra)], overlay=overlay)

if __name__ == '__main__':
    SHOT.run()
