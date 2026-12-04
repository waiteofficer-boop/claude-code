"""PLANO C10 (36,70-40,70 s): "URUBU. O urubu, quando se assusta, vomita pra ficar leve e fugir."
PRINCÍPIOS:
- ARCOS + ONDA: a asa bate em onda (ombro -> ponta), o corpo sobe e desce em arco a cada batida.
- ANTECIPAÇÃO: no susto ele encolhe (achata) 1 desenho antes do olhão.
- EXAGERO: olho salta, penas voam, o vômito sai em jato.
- SQUASH & STRETCH: depois de vomitar ele fica magrinho (estica) e dispara.
- TIMING: o "fugir" é 3 desenhos só: some da tela com linhas de velocidade (smear)."""
import math
from PIL import ImageDraw
import carne_base as CB
import plano_gen as PGN

T0, T1 = 36.70, 40.70


def uru(tl):
    t = tl + T0
    i = int(round(tl * 12))
    X = -0.6 + 0.15 * tl; Y = 5.0 + 0.10 * math.sin(i * 0.9); Z = -3.0
    st = dict(X=X, Z=Z, Y=Y, th=80.0, voo=1.0, asa=math.sin(i * 1.3), look=(0.2, 0.0))
    if 38.36 <= t < 38.45:
        st.update(sq=0.35, asa=0.9)                                    # antecipação do susto
    elif 38.45 <= t < 38.96:
        st.update(olhao=1.0, sq=-0.2, asa=-0.9 if i % 2 else 0.9)      # SUSTO
    elif 38.96 <= t < 39.62:
        st.update(vomito=min(1.0, (t - 38.96) / 0.15), enjoo=0.5, sq=0.1)
    elif t >= 39.62:
        k = t - 39.62
        st.update(X=X + 2.5 * k * k * 6, sq=-0.35, asa=math.sin(i * 2.6), olhao=0.3)   # leve: estica e dispara
    return st


def cam(tl):
    k = PGN.ease(tl / 4.0)
    return dict(pos=[0.0, 1.4, 5.5 - 0.5 * k], look=[0.0, 4.6, -3.0])


def fx(f, tl, shot, info):
    t = tl + T0
    L = []
    if 38.45 <= t < 39.3:                                              # penas soltas no susto
        for j in range(6):
            k = t - 38.45
            p = shot.proj(f, -0.4 + 0.15 * tl + 0.6 * math.cos(j) * k, 5.2 + 0.5 * math.sin(j * 2) * k - 0.8 * k * k, -3.0)
            L.append(PGN.sif.group([PGN.PG.region(PGN.PG.ellipse(p[0], p[1], 22, 7, 16, rot=j + k * 4), '#3a2c2a'),
                                    PGN.PG.outline(PGN.PG.ellipse(p[0], p[1], 22, 7, 16, rot=j + k * 4), '#1c1514', 3, loop=True)]))
    return L


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 36.74:
        PGN.stamp_text(im, 'URUBU', 540, 1250, 130, t - 36.74, rot=-5, bg=(250, 244, 226))
    if 38.45 <= t < 39.0:
        PGN.comic(im, '!!', 760, 420, 100, t - 38.45)
    if t >= 39.62:                                                     # linhas de velocidade
        d = ImageDraw.Draw(im)
        for j in range(9):
            y = 500 + j * 70
            d.line((0, y, 700 + 40 * (j % 3), y), fill=(255, 255, 255), width=6)
        PGN.stamp_text(im, 'MAIS LEVE = MAIS RÁPIDO', 540, 360, 60, t - 39.62, rot=3, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('c10', 0, T0, T1, cam, pigs=[CB.urubu_ator('urubu', uru, no_shadow=True)], fx=fx, overlay=over)

if __name__ == '__main__':
    SHOT.run()
