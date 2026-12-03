"""PLANO 3 (9,5-13,8 s): o porco entra na horta do Cutlar e come as batatas.
Princípios: SQUASH/STRETCH (pulos, 9,9 s), ARCOS (parábola dos pulos), STRAIGHT-AHEAD (terra voando, 12,3 s),
AÇÃO SECUNDÁRIA (orelhas e rabo enquanto mastiga, 12,66 s), EASE IN/OUT (câmera)."""
import math
import numpy as np
from PIL import Image, ImageDraw
import plano_gen as PGN

T0, T1 = 9.5, 13.8
PZ = 0.15                                   # porco na frente da 1ª fileira de batata (z -0,30)
HOPS = [(9.50, 9.83, -2.6, -1.7), (9.83, 10.16, -1.7, -0.8), (10.16, 10.50, -0.8, 0.05)]   # (t0, t1, x0, x1): 3 pulos até a horta
XEND = 0.05


def cam(tl):
    k = PGN.ease(tl / 1.4)
    return dict(pos=[-0.7 + 0.85 * k, 1.05, PZ + 4.6 - 0.9 * k], look=[-0.7 + 0.85 * k, 0.40, PZ])


def pig(tl):
    t = tl + T0
    st = dict(th=90.0, Z=PZ, X=XEND, Y=0.0, sq=0.0, look=(0.3, 0.0), sorriso=0.6, rabo=0.0)
    for a, b, x0, x1 in HOPS:
        if a <= t < b:
            u = (t - a) / (b - a)
            st.update(X=x0 + (x1 - x0) * u, Y=0.30 * 4 * u * (1 - u),                       # arco (parábola)
                      sq=0.45 if u < 0.12 else -0.40 * math.sin(math.pi * u), orelha_e=-25 * math.sin(math.pi * u), orelha_d=-25 * math.sin(math.pi * u),
                      rabo=0.8, hbob=0.02 * math.sin(math.pi * u))
            return st
    if t < HOPS[0][0]:
        st.update(X=HOPS[0][2])
        return st
    r = t - HOPS[-1][1]                                     # aterrissa: SQUASH e assenta (3 desenhos)
    st['sq'] = {0: 0.55, 1: -0.15, 2: 0.12, 3: 0.0}.get(int(round(r * 12)), 0.0)
    if t >= 10.75:                                          # fareja a terra: cabeça baixa, rabo balança
        k = PGN.ease((t - 10.75) / 0.25)
        st.update(hbob=-0.10 * k, look=(0.4, 0.6), rabo=0.6 * math.sin(t * 14), th=90 - 20 * k)
    if t >= 12.20:                                          # cava (a terra voa no straight-ahead)
        st.update(hbob=-0.13 + 0.03 * math.sin(t * 40), aberta=0.4, sorriso=0.9, th=70.0)
    if t >= 12.66:                                          # mastiga a batata: orelhas e rabo (ação secundária)
        i = int(round(t * 12))
        st.update(batata=True, hbob=0.0, th=55.0, aberta=[0.2, 0.6, 0.35, 0.65][i % 4], sorriso=0.7, look=(0.0, 0.0),
                  orelha_e=[10, -14, 6, -10][i % 4], orelha_d=[-8, 12, -6, 10][i % 4], rabo=[1, -1][i % 2], blink=1.0 if i % 9 == 0 else 0.0)
    return st


# terra voando: simulada desenho a desenho a partir do focinho (straight-ahead)
CLODS = []
rng = np.random.default_rng(3)
for i, t in enumerate(np.arange(12.20, 12.95, 1 / 12)):
    for j in range(5):
        CLODS.append(dict(t0=t, vx=rng.uniform(0.3, 1.3), vy=rng.uniform(1.4, 2.8), s=rng.uniform(0.025, 0.05)))


def overlay(im, tq, tf, shot, qd):
    t = tq + T0
    d = ImageDraw.Draw(im)
    if 'porco' in qd['pigs']:
        X = qd['pigs']['porco']['X']
        for c in CLODS:
            dt = t - c['t0']
            if 0 <= dt < 0.6:
                x = X + 0.45 + c['vx'] * dt; y = 0.10 + c['vy'] * dt - 4.9 * dt * dt
                if y < 0: continue
                px, py = shot.proj(qd['f'], x, y, PZ + 0.05)
                _, ppm = shot.place(qd['f'], x, PZ)
                r = c['s'] * ppm
                d.ellipse((px - r, py - r * 0.8, px + r, py + r * 0.8), fill=(108, 72, 44), outline=(40, 28, 20), width=3)
    n = int(max(0, t - 10.54) / 0.045)
    PGN.label(im, 'HORTA DO AMERICANO', 540, 250, 52, n)
    if t > 11.24:
        PGN.label(im, 'LYMAN CUTLAR', 540, 340, 60, int((t - 11.24) / 0.045), fill=(170, 30, 40))
    return im


SHOT = PGN.Shot('plano3', 0, T0, T1, cam, pigs=[dict(name='porco', state=pig)], overlay=overlay)
KEYSHEET = [(1, 'pula: estica no ar', 'SQUASH/STRETCH 9,58 s'), (4, 'aterrissa e achata', 'SQUASH 9,83 s'), (12, 'chega na horta', 'ARCOS 10,50 s'),
            (17, 'fareja a terra', 'EASE IN 10,92 s'), (33, 'cava: a terra voa', 'STRAIGHT-AHEAD 12,26 s'), (40, 'mastiga: orelha e rabo', 'ACAO SECUNDARIA 12,83 s')]

if __name__ == '__main__':
    SHOT.run()
