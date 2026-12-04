"""A12 (47,86-52,54): "Ou seja: pra justiça francesa, aquela horta era um jornal. E ele pagou multa."
A12a (47,86-51,36): PIADA VISUAL 4: a abóbora de óculos lendo a si mesma, com cabeçalho de jornal "O DIÁRIO DA HORTA".
A12b (51,36-52,54): a testemunha paga a multa, moeda por moeda, desolada.
PRINCÍPIOS: EXAGERO + APELO (a abóbora vira jornal: cabeçalho, data, colunas); TIMING (o cabeçalho bate no "jornal");
SQUASH (as moedas batem na mesa e achatam); ACTING/SECUNDÁRIA (a testemunha conta as moedas com o dedo e funga)."""
from PIL import ImageDraw
import ab_base as B
import plano_gen as PGN
import atua as AT
import tribunal as TR

T0A, T1A = 47.86, 51.36


def stA(tl):
    t = tl + T0A
    return dict(X=0.0, Z=0.0, Y=0.0, cresce=1.0, txt=1.0, estica=0.8, oculos=t >= 48.6, boca=0.0)


def camA(tl):
    k = PGN.ease(tl / 3.5)
    return dict(pos=[0.05, 0.62, 1.70 - 0.25 * k], look=[0.05, 0.36, 0.0])


def overA(im, tq, tf, shot, qd):
    t = tq + T0A
    d = ImageDraw.Draw(im)
    if t >= 50.80:                                             # cabeçalho de jornal por cima da abóbora
        k = min(1.0, (t - 50.80) / 0.10)
        y0 = int(260 - 120 * (1 - k))
        d.rectangle((90, y0, 990, y0 + 150), fill=(250, 246, 236), outline=(30, 24, 22), width=8)
        d.text((540, y0 + 62), 'O DIÁRIO DA HORTA', font=PGN.font(76), fill=(30, 24, 22), anchor='mm')
        d.line((110, y0 + 112, 970, y0 + 112), fill=(30, 24, 22), width=4)
        d.text((540, y0 + 132), 'CLAMART · 1875 · EDIÇÃO DE ABÓBORA', font=PGN.font(26), fill=(30, 24, 22), anchor='mm')
    if 48.60 <= t < 50.6: PGN.label(im, 'A ABÓBORA LENDO A SI MESMA', 540, 300, 50, int((t - 48.6) / 0.03))
    return im


SHOTA = PGN.Shot('a12a', 0, T0A, T1A, camA, pigs=[B.abo('abobora', stA)], overlay=overA)

T0B, T1B = 51.36, 52.54
KT = AT.filled([(0.0, B.base(15.0, expr='sad', lid=(0.20, -0.8, 0.0), brow_up=0.3, arm_fk={'R': (45.0, 70.0), 'L': (45.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'},
                              look=(0.0, 0.8), fx=['sweat'])), (0.5, dict(squash=0.95, head_dy=8.0)), (1.18, dict(squash=0.94))])


def camB(tl):
    return dict(pos=[TR.REU['XW'], 1.45, TR.REU['ZW'] + 2.4], look=[TR.REU['XW'], 1.30, TR.REU['ZW']])


def overB(im, tq, tf, shot, qd):
    t = tq + T0B
    d = ImageDraw.Draw(im)
    for j in range(5):                                         # moedas caindo e achatando
        tj = 51.50 + j * 0.12
        if t >= tj:
            k = t - tj; y = min(1180, 760 + 2600 * k * k)
            fl = 0.4 if y >= 1180 else 1.0
            d.ellipse((500 + j * 14 - 34, y - 34 * fl, 500 + j * 14 + 34, y + 34 * fl), fill=(240, 196, 60), outline=(90, 60, 10), width=6)
    if t >= 51.62: PGN.stamp_text(im, 'MULTA', 540, 1300, 120, t - 51.62, rot=-6, bg=(250, 244, 226))
    return im


SHOTB = PGN.Shot('a12b', 1, T0B, T1B, camB, main='testemunha', actors=[TR.ator('testemunha', 'testemunha', TR.REU, KT, 10)], overlay=overB, zfx=TR.moveis)

if __name__ == '__main__':
    import sys
    if 'a' in sys.argv[1:] or len(sys.argv) == 1: SHOTA.run()
    if 'b' in sys.argv[1:] or len(sys.argv) == 1: SHOTB.run()
