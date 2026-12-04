"""PLANO C2 (4,80-9,50 s): "Kentucky, Estados Unidos. Três de março, céu limpinho, sol brilhando."
PRINCÍPIOS:
- ENCENAÇÃO: a câmera começa no céu limpo com o sol (o que importa: nenhuma nuvem de chuva) e desce até o quintal.
- EASE IN/OUT: a grua sai devagar, acelera e assenta devagar no quintal.
- AÇÃO SECUNDÁRIA: lá embaixo a dona Crouch já mexe o sabão (continuidade com o plano seguinte).
- TIMING: o carimbo da data bate no "Três de março" e o brilho do sol no "sol brilhando"."""
import math
from PIL import ImageDraw
import carne_base as CB
import plano_gen as PGN
import c03

G = PGN.G
T0, T1 = 4.80, 9.50


def cam(tl):
    k = PGN.ease((tl - 0.3) / 3.4)
    a, b = (6.6, 10.0, -14.0), (0.9, 1.0, -1.0)                # começa olhando o sol, desce até o quintal
    return dict(pos=[0.6, 1.5 + 0.4 * (1 - k), 8.5 - 1.0 * k], look=[a[i] + (b[i] - a[i]) * k for i in range(3)])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 4.92:
        PGN.label(im, 'KENTUCKY, EUA', 540, 300, 76, int((t - 4.92) / 0.05), fill=(40, 30, 25))
    if t >= 6.66:
        PGN.stamp_text(im, '3 DE MARÇO DE 1876', 540, 1250, 84, t - 6.66, rot=-4, bg=(250, 244, 226))
    if 7.70 <= t < 8.70:
        PGN.stamp_text(im, 'CÉU LIMPO', 540, 470, 70, t - 7.70, rot=5, color=(30, 110, 190))
    if t >= 8.74:                                                    # brilho do sol: raios que piscam
        sx, sy = shot.proj(qd['f'], 31.5, 59.8, -70.0)
        d = ImageDraw.Draw(im)
        for i in range(12):
            a = i * math.pi / 6 + t * 1.5
            r0, r1 = 90, 150 + 25 * math.sin(t * 20 + i)
            d.line((sx + r0 * math.cos(a), sy + r0 * math.sin(a), sx + r1 * math.cos(a), sy + r1 * math.sin(a)), fill=(255, 220, 90), width=10)
    return im


SHOT = PGN.Shot('c02', 0, T0, T1, cam,
                actors=[dict(name='sra', style='sra_crouch', XW=c03.XS, ZW=c03.ZS, fk=c03.keys(), feet=c03.FEET, seed=3, post=c03.paddle,
                             extra=lambda tl, e: {})], overlay=over)
import atua as AT
_K = [(0.0, dict(c03.keys()[0][1]))]
for i in range(1, 10):
    _K.append((i * 0.5, dict(arm_fk=dict(c03.STIR_B if i % 2 else c03.STIR_A), htilt=4.0 * (1 if i % 2 else -1), head_dy=3.0 * (i % 2))))
SHOT.actors[0]['fk'] = AT.filled(_K)

if __name__ == '__main__':
    SHOT.run()
