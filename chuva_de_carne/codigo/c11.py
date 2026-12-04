"""PLANO C11 (40,70-44,60 s): "E quando um vomita... o bando inteiro fica enjoado e vomita junto."
PRINCÍPIOS:
- ENCENAÇÃO: bando em V voando; o do meio vomita primeiro (o foco).
- ANTECIPAÇÃO / REAÇÃO EM CADEIA: os outros olham para ele, ficam verdes um depois do outro (overlap de 2 desenhos entre eles).
- EXAGERO (piada visual 3): todos com a ponta da asa tapando o bico, enjoados.
- TIMING: o "vomita junto" é um corte seco: os 5 vomitam no mesmo desenho.
- ARCOS: cada um sobe e desce em arco próprio (batidas defasadas)."""
import math
import carne_base as CB
import plano_gen as PGN

T0, T1 = 40.70, 44.60
POS = [(0.0, 5.3, -3.2), (-1.3, 4.7, -3.6), (1.3, 4.8, -3.5), (-2.4, 4.2, -4.2), (2.5, 4.3, -4.1)]


def mk(j):
    X0, Y0, Z0 = POS[j]

    def st(tl):
        t = tl + T0; i = int(round(tl * 12))
        s = dict(X=X0 + 0.10 * tl, Y=Y0 + 0.08 * math.sin(i * 0.9 + j * 1.7), Z=Z0, th=80.0, voo=1.0, asa=math.sin(i * 1.3 + j * 1.1), look=(0.0, 0.0))
        if j == 0 and 41.14 <= t < 42.0:
            s.update(vomito=min(1.0, (t - 41.14) / 0.15), enjoo=0.4)
        if j > 0 and 41.6 <= t < 42.66:
            s.update(look=(0.7 if X0 < 0 else -0.7, 0.0), olhao=0.6)          # olham para o que vomitou
        if 42.66 + 0.08 * j <= t < 43.72:
            s.update(enjoo=1.0, asa_boca=True, sq=0.12, asa=0.2 * math.sin(i))  # enjoados, asa no bico
        if t >= 43.72:
            s.update(vomito=1.0, enjoo=0.6, sq=-0.1)                            # vomitam JUNTO
        return s
    return st


def cam(tl):
    k = PGN.ease(tl / 3.9)
    return dict(pos=[0.1, 1.4, 6.6 - 0.5 * k], look=[0.1, 4.4, -3.6])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 42.92:
        PGN.stamp_text(im, 'O BANDO INTEIRO', 540, 1250, 90, t - 42.92, rot=-4, color=(110, 140, 40), bg=(250, 244, 226))
    if 43.72 <= t < 44.3:
        PGN.comic(im, 'BLÉÉ!', 540, 330, 110, t - 43.72, col=(180, 230, 120))
    return im


SHOT = PGN.Shot('c11', 0, T0, T1, cam, pigs=[CB.urubu_ator('u%d' % j, mk(j), no_shadow=True) for j in range(5)], overlay=over)

if __name__ == '__main__':
    SHOT.run()
