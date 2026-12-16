"""Ovelha escocesa (blackface) no traço do canal: corpo de lã em nuvem, cara e patas pretas. Mesmo esquema do cachorro (bicho do motor).
P: th (± lado), pose ('em_pe' | 'trote' | 'come'), fase (ciclo das patas), blink."""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import sif
U = 260.0
CX, GVR = 540.0, 1300.0
LINHA = '#1c1514'; LW = 6.0
LA, LA_SH, PRETA = '#f1ece0', '#d2cabb', '#2a2424'


def _ell(cx, cy, rx, ry, n=30):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def draw(P):
    th = P.get('th', 90.0); fs = 1 if th >= 0 else -1
    pose = P.get('pose', 'em_pe'); fase = P.get('fase', 0.0)
    T = lambda X, Y: (CX + X * U * fs, GVR - Y * U)
    out = []
    amp = 0.35 if pose == 'trote' else 0.0
    bob = 0.02 * abs(math.sin(2 * math.pi * fase)) if pose == 'trote' else 0.0
    by = 0.27 + bob                                                    # perninhas curtas
    for k, (px, ph) in enumerate(((-0.18, 0.5), (0.16, 0.0), (-0.12, 0.0), (0.22, 0.5))):     # patas pretas
        a = amp * math.sin(2 * math.pi * fase + math.pi * ph)
        p0, p1 = T(px, by - 0.05), T(px + 0.10 * a, 0.02)
        col = '#3a3434' if k < 2 else PRETA
        out += [sif.outline([p0, p1], LINHA, 20), sif.outline([p0, p1], col, 12)]
    body = []                                                       # lã em nuvem
    for i in range(36):
        a = 2 * math.pi * i / 36
        r = 1 + 0.07 * math.sin(a * 9)
        body.append(T(0.31 * r * math.cos(a), by + 0.10 + 0.18 * r * math.sin(a)))
    out += [sif.region(body, LA), sif.region([(x, y + 0.03 * U) for x, y in body[20:34]], LA_SH), sif.outline(body + [body[0]], LINHA, LW)]
    hx, hy = (0.36, by + 0.16) if pose != 'come' else (0.38, 0.10)
    head = [T(hx + 0.09 * math.cos(a) * (1.25 if math.cos(a) > 0 else 1.0), hy + 0.075 * math.sin(a)) for a in [2 * math.pi * i / 24 for i in range(24)]]
    ear = [T(hx - 0.02, hy + 0.04), T(hx - 0.12, hy + 0.09), T(hx - 0.04, hy - 0.01)]
    out += [sif.region(ear, PRETA), sif.outline(ear + [ear[0]], LINHA, LW * 0.8), sif.region(head, PRETA), sif.outline(head + [head[0]], LINHA, LW)]
    tuft = [T(hx - 0.05 + 0.07 * math.cos(a), hy + 0.07 + 0.04 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]]
    out += [sif.region(tuft, LA), sif.outline(tuft + [tuft[0]], LINHA, LW * 0.7)]
    e = _ell(*T(hx + 0.03, hy + 0.01), 0.025 * U, 0.028 * U, 14)
    out += [sif.region(e, '#ffffff'), sif.region(_ell(*T(hx + 0.035, hy + 0.005), 0.012 * U, 0.016 * U, 10), '#1c1514')]
    if P.get('blink', 0) > 0.5:
        out.append(sif.region(e, PRETA))
    return out
