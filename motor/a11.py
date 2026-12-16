"""A11 (41,70-47,86): "Mas o juiz disse: a horta não tinha cerca, e as abóboras passaram MESES mostrando o xingamento pra quem passasse."
A11a TRIBUNAL (41,70-42,92): o juiz ergue o dedo (decisão).  A11b HORTA (42,92-47,86): sem cerca + meses + quem passava.
PRINCÍPIOS: ARCO (o dedo do juiz sobe girando no ombro); ENCENAÇÃO (plano alto da horta com o tracejado "SEM CERCA" em volta);
TIMING (calendário: OUTUBRO, NOVEMBRO, DEZEMBRO, um por segundo); AÇÃO SECUNDÁRIA (os passantes param, leem e tapam a boca);
EXAGERO (a horta inteira continua xingando)."""
import math
from PIL import ImageDraw
import ab_base as B
import plano_gen as PGN
import atua as AT
import tribunal as TR
import canteiro as CT_

T0A, T1A = 41.70, 42.92
KJ = AT.filled([(0.0, B.base(0.0, expr='neutral', look=(0.0, 0.0))), (0.15, dict(squash=0.95, head_dy=8.0)),
                (0.30, dict(squash=1.04, head_dy=-4.0, arm_fk={'R': (-165.0, 25.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'}, expr='smug', lid=(0.45, -0.2, 0.15))),
                (0.42, dict(arm_fk={'R': (-171.0, 30.0), 'L': (6.0, -14.0)})), (0.54, dict(arm_fk={'R': (-165.0, 25.0), 'L': (6.0, -14.0)}, squash=1.02)), (1.22, dict())])


def camA(tl):
    return dict(pos=[0.0, 2.0, TR.JUIZ['ZW'] + 3.6], look=[0.0, 1.30, TR.JUIZ['ZW']])


SHOTA = PGN.Shot('a11a', 1, T0A, T1A, camA, main='juiz', actors=[TR.ator('juiz', 'juiz', TR.JUIZ, KJ, 7, extra=lambda tl, e: dict(smear_k=True) if int(round(tl * 12)) in (3, 4) else {})], zfx=TR.moveis)

T0B, T1B = 42.92, 47.86
PASS = [('provador_g', -1.1, 1.2, 44.32), ('sra_crouch', 1.0, 1.0, 45.30), ('provador_m', -0.1, 1.6, 46.30)]


def kp(th, t_on):
    return AT.filled([(0.0, B.base(th, expr='neutral')), (t_on - T0B + 0.20, dict(lean=14.0, head_dy=14.0, look=(0.0, 0.8))),
                      (t_on - T0B + 0.55, dict(lean=6.0, head_dy=4.0, expr='shock', mouth='O', arm_fk={'R': (40.0, 140.0), 'L': (6.0 * (1 if th > 0 else -1), -14.0)},
                                               hand_shape={'R': 'open', 'L': 'relax'}, look=(0.0, 0.0))), (5.0, dict())])


def boca(i, tl):
    return 0.3 + 0.7 * abs(((tl * 6 + i * 0.37) % 2) - 1)


def camB(tl):
    k = PGN.ease(tl / 4.9)
    return dict(pos=[0.0, 4.6 - 0.6 * k, 6.6 - 0.6 * k], look=[0.0, 0.3, -1.2])


def overB(im, tq, tf, shot, qd):
    t = tq + T0B
    f = qd['f']; d = ImageDraw.Draw(im)
    if t >= 43.08:                                             # tracejado onde DEVIA ter cerca
        C = [shot.proj(f, x, 0.03, z) for x, z in ((-3.6, -3.8), (3.6, -3.8), (3.6, 0.6), (-3.6, 0.6))]
        n = int(min(1.0, (t - 43.08) / 0.5) * 48)
        for i in range(n):
            if i % 2: continue
            s_ = i / 12.0; j = int(s_) % 4; u = s_ - int(s_); u2 = u + 1 / 24
            p, q = C[j], C[(j + 1) % 4]
            d.line((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, p[0] + (q[0] - p[0]) * u2, p[1] + (q[1] - p[1]) * u2), fill=(200, 30, 30), width=10)
        if t >= 43.70: PGN.stamp_text(im, 'SEM CERCA', 540, 380, 100, t - 43.70, rot=-5, bg=(250, 244, 226))
    if t >= 44.32:                                             # calendário
        m = ['OUTUBRO', 'NOVEMBRO', 'DEZEMBRO', 'JANEIRO'][min(3, int((t - 44.32) / 1.0))]
        d.rounded_rectangle((330, 520, 750, 720), 20, fill=(250, 244, 226), outline=(40, 30, 25), width=8)
        d.rectangle((330, 520, 750, 580), fill=(196, 40, 40)); d.text((540, 650), m, font=PGN.font(64), fill=(40, 30, 25), anchor='mm')
    if t >= 45.30: PGN.stamp_text(im, 'MESES!', 540, 1650, 110, t - 45.30, rot=4, bg=(250, 244, 226))
    return im


SHOTB = PGN.Shot('a11b', 0, T0B, T1B, camB, pigs=CT_.horta(txt_on=lambda i, tl: 1.0, boca=boca),
                 actors=[dict(name=st, style=st, XW=x, ZW=z, fk=kp(30.0 if x < 0 else -30.0, ton), feet={'R': (500.0, PGN.G), 'L': (580.0, PGN.G)}, seed=20 + j,
                              on=lambda tl, ton=ton: tl + T0B >= ton - 0.05) for j, (st, x, z, ton) in enumerate(PASS)], overlay=overB)

if __name__ == '__main__':
    import sys
    if 'a' in sys.argv[1:] or len(sys.argv) == 1: SHOTA.run()
    if 'b' in sys.argv[1:] or len(sys.argv) == 1: SHOTB.run()
