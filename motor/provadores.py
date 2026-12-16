"""Os dois provadores (planos C6, C7 e C12): posições, pés e poses-base."""
import math
import plano_gen as PGN
import atua as AT

G = PGN.G
XG, XM, ZP = -0.42, 0.46, 0.6
FEET_G = {'R': (540.0 - 60.0, G), 'L': (540.0 + 60.0, G)}
FEET_M = {'R': (540.0 - 40.0, G), 'L': (540.0 + 46.0, G)}
REST = {'R': (-6.0, 14.0), 'L': (6.0, -14.0)}
EAT = {'R': (40.0, 118.0), 'L': (6.0, -14.0)}             # mão na boca (o pedaço de carne)
CHEW = {'R': (30.0, 100.0), 'L': (6.0, -14.0)}


def base(th):
    return dict(th=th, hth=th, lean=0.0, squash=1.0, head_dy=0.0, htilt=0.0, hip_tilt=0.0, sh_tilt=0.0, brow_up=0.0, expr='neutral', mouth='M',
                look=(0.0, 0.0), arm_fk=dict(REST), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, shrug=0.0)


def salt(lim, P, tl, t_on, t_off):
    """saleiro na mão esquerda do magro"""
    if not (t_on <= tl < t_off):
        return []
    h = lim['L']['hand']; m = PGN.PPM; S_ = PGN.PG.S
    sh = math.sin(tl * 40) * 0.02 * m
    body = [(h[0] - 0.025 * m, h[1] - 0.10 * m + sh), (h[0] + 0.025 * m, h[1] - 0.10 * m + sh), (h[0] + 0.03 * m, h[1] + 0.02 * m + sh), (h[0] - 0.03 * m, h[1] + 0.02 * m + sh)]
    cap = [(h[0] - 0.026 * m, h[1] - 0.13 * m + sh), (h[0] + 0.026 * m, h[1] - 0.13 * m + sh), (h[0] + 0.025 * m, h[1] - 0.10 * m + sh), (h[0] - 0.025 * m, h[1] - 0.10 * m + sh)]
    L = [PGN.PG.region(body, '#f6f4ee'), PGN.PG.outline(body, '#1c1514', 0.004 * S_, loop=True),
         PGN.PG.region(cap, '#b8b8c0'), PGN.PG.outline(cap, '#1c1514', 0.004 * S_, loop=True)]
    for i in range(7):                                       # grãos de sal caindo
        y = h[1] - 0.15 * m - ((tl * 3 + i * 0.13) % 0.5) * -0.6 * m
        L.append(PGN.PG.region(PGN.PG.ellipse(h[0] - 0.05 * m + (i % 3) * 0.02 * m, h[1] - 0.16 * m + ((tl * 2.7 + i * 0.37) % 1.0) * 0.30 * m, 2.5, 2.5, 6), '#ffffff'))
    return L
