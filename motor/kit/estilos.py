"""Estilos dos personagens (cores, roupa, chapéu, cabelo). O desenho fino de cada peça vem de elad_style / corpo_v3 / cabelo_v3,
que trocam estas funções; aqui ficam o registro de estilos e o padrão (chapéus de época e defaults vazios)."""
import math
import personagem as PG
from sif import region, outline
STYLE = {}
C = PG.C
R = PG.R
_CUR = [None]
_C0 = dict(PG.C)


def set_style(P):
    st = P.get('style')
    sty = STYLE.get(st, dict(hat='none', hair_style='short', outfit='vest', W=1.0, c={}))
    _CUR[0] = st
    PG.C.clear(); PG.C.update(_C0); PG.C.update(sty.get('c', {}))
    return sty


def _scallop(x, y, r, n, amp=0.12, ph=0.0, m=None):
    m = m or n * 8
    return [(x + r * (1 + amp * math.cos(n * 2 * math.pi * i / m + ph)) * math.cos(2 * math.pi * i / m),
             y + r * (1 + amp * math.cos(n * 2 * math.pi * i / m + ph)) * math.sin(2 * math.pi * i / m)) for i in range(m)]


def saia_layers(sty, limbs, bo, lw): return []
def outfit_layers(kind, tor, body_pt, ct, bo): return []
def outfit_front(kind, body_pt, bo, lw): return []
def hair_back(sty, head_c, hth, htilt, bo, lw, P): return []
def hair_front(sty, head_c, hth, htilt, bo, lw, P): return []
def head_inner(sty, head_c, hth, htilt, bo): return []
def face_extras(head_c, hth, htilt, sty, bo): return []
def props_layers(P, limbs, head_c, bo): return []


def _rot(p, c, a):
    ca, sa = math.cos(a), math.sin(a)
    return (c[0] + (p[0] - c[0]) * ca - (p[1] - c[1]) * sa, c[1] + (p[0] - c[0]) * sa + (p[1] - c[1]) * ca)


def hat_layers(kind, head_c, hth, htilt, P, bo, lw):
    """chapéus de época: flatcap (boné de jornaleiro), tophat (cartola), bowler (coco), feltro, kepi simples; 'none' = nada"""
    if kind in (None, 'none'): return []
    Rh = PG.R
    cx, cy = head_c[0] + P.get('cap_dx', 0.0), head_c[1] - P.get('cap_dy', 0.0)
    a = math.radians(htilt) if abs(htilt) > 0.5 else 0.0
    sx = math.sin(math.radians(hth)); fs = 1 if sx >= 0 else -1
    col = C.get('hatCol', C.get('cap', '#3a3a44')); dk = C.get('cap_sh', '#22222a'); line = C['line']
    out = []
    def poly(pts, c):
        pts = bo.wob([_rot(p, (cx, cy), a) for p in pts], 0.4, True)
        return [region(pts, c), outline(pts, line, lw * 0.9, loop=True)]
    top = cy - 1.02 * Rh
    if kind == 'flatcap':
        crown = [(cx - 1.02 * Rh + math.cos(t) * 0.0, 0) for t in ()]
        crown = [(cx + 1.04 * Rh * math.cos(t), cy - 0.55 * Rh - 0.52 * Rh * math.sin(t)) for t in [math.pi * i / 24 for i in range(25)]]
        crown += [(cx + 1.04 * Rh, cy - 0.42 * Rh), (cx - 1.04 * Rh, cy - 0.42 * Rh)]
        brim = [(cx + fs * 0.55 * Rh, cy - 0.50 * Rh), (cx + fs * 1.45 * Rh, cy - 0.38 * Rh), (cx + fs * 1.35 * Rh, cy - 0.28 * Rh), (cx + fs * 0.45 * Rh, cy - 0.34 * Rh)]
        out += poly(crown, col) + poly(brim, C.get('brim', dk))
        btn = [(cx + 0.09 * Rh * math.cos(t), cy - 1.07 * Rh + 0.06 * Rh * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)]]
        out += poly(btn, dk)
    elif kind == 'tophat':
        brim = [(cx + 1.25 * Rh * math.cos(t), cy - 0.62 * Rh + 0.22 * Rh * math.sin(t)) for t in [2 * math.pi * i / 36 for i in range(36)]]
        tube = [(cx - 0.78 * Rh, cy - 0.66 * Rh), (cx - 0.72 * Rh, cy - 2.05 * Rh), (cx + 0.72 * Rh, cy - 2.05 * Rh), (cx + 0.78 * Rh, cy - 0.66 * Rh)]
        band = [(cx - 0.77 * Rh, cy - 0.70 * Rh), (cx - 0.76 * Rh, cy - 0.92 * Rh), (cx + 0.76 * Rh, cy - 0.92 * Rh), (cx + 0.77 * Rh, cy - 0.70 * Rh)]
        out += poly(brim, col) + poly(tube, col) + poly(band, C.get('red', '#8a1a1a'))
    elif kind in ('bowler', 'feltro'):
        h = 0.95 if kind == 'bowler' else 1.05
        brim = [(cx + (1.30 if kind == 'feltro' else 1.18) * Rh * math.cos(t), cy - 0.58 * Rh + 0.20 * Rh * math.sin(t)) for t in [2 * math.pi * i / 36 for i in range(36)]]
        dome = [(cx + 0.86 * Rh * math.cos(t), cy - 0.62 * Rh - h * Rh * math.sin(t)) for t in [math.pi * i / 24 for i in range(25)]]
        out += poly(brim, col) + poly(dome, col)
        band = [(cx - 0.85 * Rh, cy - 0.66 * Rh), (cx - 0.82 * Rh, cy - 0.86 * Rh), (cx + 0.82 * Rh, cy - 0.86 * Rh), (cx + 0.85 * Rh, cy - 0.66 * Rh)]
        out += poly(band, dk)
    elif kind == 'cap':
        crown = [(cx + 1.0 * Rh * math.cos(t), cy - 0.50 * Rh - 0.62 * Rh * math.sin(t)) for t in [math.pi * i / 24 for i in range(25)]]
        brim = [(cx + fs * 0.5 * Rh, cy - 0.5 * Rh), (cx + fs * 1.6 * Rh, cy - 0.42 * Rh), (cx + fs * 1.5 * Rh, cy - 0.32 * Rh), (cx + fs * 0.4 * Rh, cy - 0.36 * Rh)]
        out += poly(crown, C.get('cap', col)) + poly(brim, C.get('brim', dk))
    return out
