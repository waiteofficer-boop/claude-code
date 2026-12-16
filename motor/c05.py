"""PLANO C5 (17,30-21,00 s): "Foram vários minutos, numa área quase do tamanho de um campo de futebol."
PRINCÍPIOS:
- ENCENAÇÃO: plano aberto e alto: a chuva de carne cobre o quintal inteiro e a dona Crouch fica pequenininha (escala da coisa).
- TIMING: o relógio de bolso gira rápido no "vários minutos" (o tempo passando em 1 s).
- EXAGERO: a carne vira um "tapete" no chão; o retângulo do campo é desenhado por cima do quintal.
- ARCOS: cada pedaço cai em parábola e bate achatado (squash) no chão."""
import math
from PIL import ImageDraw
import carne_base as CB
import plano_gen as PGN
import atua as AT
import c03

G = PGN.G
T0, T1 = 17.30, 21.00
FIM = c03.keys()[-1][1]


def cam(tl):
    k = PGN.ease(tl / 3.7)
    return dict(pos=[0.6 + 0.4 * k, 6.5 - 0.6 * k, 11.0 - 0.8 * k], look=[0.6, 0.0, -2.0])


def fx(f, tl, shot, info):
    L = CB.chuva(shot, f, tl + 3.0, 0.0, n=150, area=(-7.0, 7.0, -7.0, 4.0), seed=51, tam=(0.07, 0.13))
    a = info['actors'].get('sra')
    if a:
        top = shot.to_screen(f, a, (a['head'][0], a['head'][1] - 0.150 * PGN.PG.S))
        L.append(PGN.sif.group(CB.bife(top[0], top[1] + 8 * a['z'], 34 * a['z'] * 2.2, 0.15, 9, sq=0.25)))
    return L


def over(im, tq, tf, shot, qd):
    t = tq + T0
    d = ImageDraw.Draw(im)
    if 17.34 <= t < 18.5:                                  # relógio girando
        cx, cy, r = 540, 330, 120
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 244, 226), outline=(40, 30, 25), width=10)
        a = (t - 17.34) * 14
        d.line((cx, cy, cx + 0.8 * r * math.sin(a), cy - 0.8 * r * math.cos(a)), fill=(196, 40, 40), width=10)
        d.line((cx, cy, cx + 0.5 * r * math.sin(a / 12), cy - 0.5 * r * math.cos(a / 12)), fill=(40, 30, 25), width=12)
        PGN.stamp_text(im, 'VÁRIOS MINUTOS', 540, 520, 72, t - 17.34, rot=-4, bg=(250, 244, 226))
    if t >= 18.52:                                         # o retângulo do "campo" no chão
        f = qd['f']; k = min(1.0, (t - 18.52) / 0.6)
        C = [shot.proj(f, x, 0.02, z) for x, z in ((-6.0, -6.0), (6.0, -6.0), (6.0, 3.5), (-6.0, 3.5))]
        n = int(4 * k * 12)
        pts = []
        for i in range(n + 1):
            s_ = i / 12.0; j = int(s_) % 4; u = s_ - int(s_)
            p, q = C[j], C[(j + 1) % 4]; pts.append((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u))
        if len(pts) > 1:
            d.line(pts, fill=(255, 255, 255), width=12, joint='curve')
        if t >= 19.9:
            m = shot.proj(f, 0.0, 0.02, -6.0); m2 = shot.proj(f, 0.0, 0.02, 3.5)
            d.line((m[0], m[1], m2[0], m2[1]), fill=(255, 255, 255), width=10)
        if t >= 20.04:
            PGN.stamp_text(im, '≈ CAMPO DE FUTEBOL', 540, 1250, 76, t - 20.04, rot=3, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('c05', 0, T0, T1, cam,
                actors=[dict(name='sra', style='sra_crouch', XW=c03.XS, ZW=c03.ZS, fk=AT.filled([(0.0, dict(FIM))]), feet=c03.FEET, seed=3,
                             extra=lambda tl, e: dict(look=(0.0, -1.0)) if int(tl * 12) % 18 < 9 else {})], fx=fx, overlay=over)

if __name__ == '__main__':
    SHOT.run()
