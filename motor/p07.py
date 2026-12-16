"""PLANO 7 (32,7-38,2 s): "E sabe quantos tiros?... NENHUM! A única vítima foi o porco."
7a PRAIA (32,7-36,1): Pickett x Hornby frente a frente. ANTECIPAÇÃO (mão no coldre 33,2 s) -> sacam a pistola em ARCO (33,54 s);
   TIMING: seguram parados suando (33,6-35,2 s); ANTECIPAÇÃO + EXAGERO no "NENHUM" (35,44 s): os dois dão de ombros, carimbo "0 TIROS".
7b HORTA (36,1-38,2): close no porco tonto (APELO), "a única vítima"; no "PORCO" (37,56 s) ele soluça (SQUASH/STRETCH)."""
import math
from PIL import ImageDraw
import plano_gen as PGN
import atua as AT

G = PGN.G
T0A, T1A = 32.7, 36.1
FEET = {'R': (540.0 - 62.0, G), 'L': (540.0 + 50.0, G)}
REST = {'R': (-14.0, 20.0), 'L': (14.0, -20.0)}
HIP = {'R': (-30.0, 60.0), 'L': (14.0, -20.0)}             # mão no coldre
AIM = {'R': (88.0, 4.0), 'L': (14.0, -20.0)}               # pistola apontada para o outro
SHRUG = {'R': (-28.0, -70.0), 'L': (28.0, 70.0)}            # cotovelos colados, antebraços para fora, palmas para cima


def keys(th, seed_dt=0.0):
    B = dict(th=th, hth=th, x=540.0, lean=0.0, squash=1.0, head_dy=0.0, htilt=0.0, hip_tilt=0.0, sh_tilt=0.0, brow_up=-0.2, expr='angry', mouth='M',
             look=(0.3, 0.0), arm_fk=dict(REST), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, shrug=0.0, fx=[])
    return AT.filled([
        (0 / 12, dict(B)),                                                                                  # frente a frente
        (5 / 12, dict(arm_fk=dict(HIP), squash=0.94, head_dy=10.0, lean=4.0, look=(0.4, 0.1), brow_up=-0.4)),  # ANTECIPAÇÃO: mão no coldre, abaixa
        (8 / 12, dict(arm_fk=dict(HIP), squash=0.93, head_dy=12.0)),                                         # segura
        (9 / 12, dict(arm_fk={'R': (30.0, 70.0), 'L': (14.0, -20.0)}, squash=1.0, head_dy=4.0)),              # breakdown: o cotovelo sobe (arco)
        (10 / 12, dict(arm_fk=dict(AIM), sh_up={'R': (6.0, 6.0), 'L': (0.0, 0.0)}, squash=1.04, head_dy=-4.0, lean=7.0, x=546.0)),   # SACA (33,54 s)
        (11 / 12, dict(arm_fk={'R': (92.0, 2.0), 'L': (14.0, -20.0)}, lean=8.0)),                             # passa do ponto
        (12 / 12, dict(arm_fk=dict(AIM), lean=6.5, squash=1.02)),                                             # assenta
        (14 / 12, dict(expr='shock', brow_up=0.3, mouth='O', fx=['sweat'])),                                  # percebe: suor (exagero)
        (30 / 12, dict(squash=1.01, lean=6.0)),                                                               # SEGURA parado (timing)
        (32 / 12, dict(squash=0.92, head_dy=14.0, shrug=-6.0, arm_fk={'R': (40.0, 60.0), 'L': (10.0, -30.0)})),  # ANTECIPAÇÃO do "nenhum"
        (33 / 12, dict(arm_fk=dict(SHRUG), sh_up={'R': (0.0, 30.0), 'L': (0.0, 30.0)}, shrug=34.0, squash=1.06, head_dy=-6.0, lean=-4.0, x=540.0,
                       hand_shape={'R': 'fist', 'L': 'open'}, expr='sad', mouth='A', brow_up=0.6, look=(0.0, 0.0), htilt=8.0)),  # "NENHUM!": dão de ombros
        (34 / 12, dict(shrug=38.0, squash=1.08, sh_up={'R': (0.0, 34.0), 'L': (0.0, 34.0)})),                 # passa do ponto
        (35 / 12, dict(shrug=30.0, squash=1.03, sh_up={'R': (0.0, 28.0), 'L': (0.0, 28.0)})),                  # assenta
        (41 / 12, dict(shrug=30.0, htilt=6.0)),
    ])


def pistol(lim, P, tl):
    el, h = lim['R']['el'], lim['R']['hand']
    dx, dy = h[0] - el[0], h[1] - el[1]; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n
    m = PGN.PPM; nx, ny = -dy, dx
    p = lambda a, b: (h[0] + dx * a * m + nx * b * m, h[1] + dy * a * m + ny * b * m)
    sd = 1 if dx * (1 if P['th'] >= 0 else -1) >= 0 else -1
    grip = [p(-0.01, 0.0), p(0.03, 0.0), p(0.02, 0.07 * sd), p(-0.03, 0.065 * sd)]
    barrel = [p(-0.02, -0.018), p(0.17, -0.018), p(0.17, 0.018), p(-0.02, 0.018)]
    return [PG.region(grip, '#6b3f22', desc='cabo'), PG.outline(grip, '#1c1514', 0.004 * PG.S, loop=True),
            PG.region(barrel, '#4a4a50', desc='pistola'), PG.outline(barrel, '#1c1514', 0.004 * PG.S, loop=True),
            PG.outline([p(0.0, -0.006), p(0.15, -0.006)], '#9a9aa2', 0.004 * PG.S)]


PG = PGN.PG


def extA(tl, e):
    i = int(round(tl * 12))
    if i == 9 or i == 33:
        return dict(smear_k=True)                       # o desenho mais rápido (saca / dá de ombros)
    if 14 <= i < 30:                                     # suando parados: só o olho corre de um lado pro outro
        return dict(look=((-0.4, 0.4)[(i // 3) % 2], 0.0), no_live=True)
    return {}


def camA(tl):
    k = PGN.ease(tl / 2.6)
    z = 2.2 + 5.3 - 0.25 * k                               # aproxima devagar enquanto seguram (tensão)
    return dict(pos=[0.08, 1.35, z], look=[0.08, 0.98, 2.2])


def overA(im, tq, tf, shot, qd):
    t = tq + T0A
    d = ImageDraw.Draw(im)
    if 33.54 <= t < 34.3:
        PGN.comic(im, '?!', 540, 520, 120, t - 33.54)
    if t >= 35.44:
        PGN.stamp_text(im, '0 TIROS', 540, 1640, 130, t - 35.44, rot=-5)
    return im


SHOTA = PGN.Shot('plano7a', 1, T0A, T1A, camA, main='pickett',
                 actors=[dict(name='pickett', style='pickett', XW=-0.58, ZW=2.2, fk=keys(32.0), feet=FEET, seed=7, extra=extA, post=pistol),
                         dict(name='hornby', style='hornby', XW=0.72, ZW=2.2, fk=keys(-32.0), feet=FEET, seed=8, extra=extA, post=pistol)],
                 overlay=overA)

# ---------------- 7b ----------------
T0B, T1B = 36.1, 38.2
PX, PZ = 0.0, 1.0


def pig(tl):
    t = tl + T0B
    i = int(round(tl * 12))
    st = dict(X=PX, Z=PZ, th=-25.0, tonto=True, fase=t * 6.0, sway=0.04 * math.sin(t * 6), sq=0.06 * math.sin(t * 8), aberta=0.25, sorriso=0.3,
              rabo=0.4 * math.sin(i), look=(0.0, 0.0))
    r = int(round((t - 37.56) * 12))
    if -2 <= r < 0:
        st.update(sq=0.30, hbob=-0.04)                    # ANTECIPAÇÃO: achata
    elif r == 0:
        st.update(sq=-0.40, hbob=0.06, aberta=0.9, Y=0.10, orelha_e=-30, orelha_d=-30)   # soluço: estica e sobe (STRETCH)
    elif r == 1:
        st.update(sq=-0.15, Y=0.05, aberta=0.6, orelha_e=-12, orelha_d=-12)
    elif r == 2:
        st.update(sq=0.35, Y=0.0)                         # aterrissa achatado (SQUASH)
    elif r == 3:
        st.update(sq=-0.08)
    return st


def camB(tl):
    k = PGN.ease(tl / 1.5)
    return dict(pos=[PX + 0.15, 0.55, PZ + 2.5 - 0.5 * k], look=[PX, 0.36, PZ])


def overB(im, tq, tf, shot, qd):
    t = tq + T0B
    if t >= 36.15:
        PGN.label(im, 'A ÚNICA VÍTIMA:', 540, 300, 64, int((t - 36.15) / 0.045), fill=(170, 30, 40))
    PGN.stamp_text(im, 'O PORCO', 540, 1680, 130, t - 37.56, rot=4)
    return im


SHOTB = PGN.Shot('plano7b', 0, T0B, T1B, camB, pigs=[dict(name='porco', state=pig)], overlay=overB)

if __name__ == '__main__':
    import sys
    if 'a' in sys.argv[1:] or len(sys.argv) == 1: SHOTA.run()
    if 'b' in sys.argv[1:] or len(sys.argv) == 1: SHOTB.run()
