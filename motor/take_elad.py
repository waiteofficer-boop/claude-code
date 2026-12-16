"""Take do Elad quadro a quadro (24 fps, desenhos em 2s)."""
import sys, os
H = os.path.dirname(os.path.abspath(__file__))
import elad_style
sys.path.insert(0, os.path.join(H, 'kit'))
import sif, personagem as PG, animacao as A

TH = 20
# (nome, dict de pose) — cada desenho fica 2 quadros
def L(a, b, t): return a + (b - a) * t
def hands(sp, up):
    return {'R': (-98 - 140 * sp, 1410 - 360 * up), 'L': (98 + 140 * sp, 1410 - 360 * up)}

DESENHOS = [
    ('neutro', dict()),
    ('neutro2', dict(look=(0.3, 0))),
    ('antecipa1', dict(squash=0.93, head_dy=14, blink=0.5, expr='suspicious', hands=hands(-0.2, -0.05), xf=dict(sy_top=0.95, sx=1.03))),
    ('antecipa2', dict(squash=0.86, head_dy=30, blink=1.0, expr='angry', hands=hands(-0.35, -0.08), xf=dict(sy_top=0.86, sy_bot=0.9, sx=1.08))),
    ('smear', dict(squash=1.22, head_dy=-60, pop=0.45, pop_st=0.55, spike=0.6, mouth='O', jaw=0.4, expr='shock', hands=hands(0.4, 0.6),
                   xf=dict(sy_top=1.30, sy_bot=1.20, sx=0.86), smear=[(430, 1.0)])),
    ('pico', dict(squash=1.12, head_dy=-40, pop=1.15, spike=1.0, mouth='O', jaw=1.0, expr='shock', hands=hands(1.0, 1.0),
                  xf=dict(sy_top=1.22, sy_bot=1.38, sx=0.95, pinch=0.12, bulge=0.06))),
    ('volta1', dict(squash=1.05, head_dy=-20, pop=0.82, pop_sq=1, spike=0.9, mouth='O', jaw=0.85, expr='shock', hands=hands(0.95, 0.9),
                    xf=dict(sy_top=1.10, sy_bot=1.25, sx=0.99, pinch=0.08))),
    ('volta2', dict(squash=1.08, head_dy=-28, pop=1.06, spike=0.85, mouth='O', jaw=0.9, expr='shock', hands=hands(0.95, 0.95),
                    xf=dict(sy_top=1.16, sy_bot=1.30, sx=0.97, pinch=0.1))),
    ('volta3', dict(squash=1.03, head_dy=-18, pop=0.95, spike=0.75, mouth='O', jaw=0.8, expr='shock', hands=hands(0.9, 0.88),
                    xf=dict(sy_top=1.10, sy_bot=1.22, sx=0.99, pinch=0.08))),
    ('recolhe', dict(squash=1.0, head_dy=-6, pop=0.38, pop_st=0.75, spike=0.5, mouth='O', jaw=0.5, expr='shock', hands=hands(0.7, 0.6),
                     xf=dict(sy_top=1.04, sy_bot=1.08))),
    ('assenta', dict(squash=0.98, head_dy=4, eye_sq=0.32, spike=0.3, mouth='O', jaw=0.25, expr='shock', hands=hands(0.55, 0.45))),
    ('fixa', dict(squash=1.0, eye_sq=-0.10, spike=0.25, mouth='O', jaw=0.2, expr='shock', hands=hands(0.5, 0.42))),
    ('fixa2', dict(squash=1.0, spike=0.25, mouth='O', jaw=0.2, expr='shock', hands=hands(0.5, 0.42))),
]


def pose(i):
    nome, d = DESENHOS[i]
    h0, f0 = A.idle_targets(TH, 0.0)
    P = dict(th=TH, hth=TH, G=A.G, hip=A.HIP0, hands=h0, feet=f0, expr='neutral', boil=1.5, x=0.0, style='elad')
    P.update(d)
    return nome, P


def desenho(i, seed=None):
    nome, P = pose(i)
    lay, _ = PG.draw(P, 100 + i if seed is None else seed)
    return nome, sif.canvas([sif.group(lay, dx_px=540.0)])
