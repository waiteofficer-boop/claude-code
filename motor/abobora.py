"""A ABÓBORA (Clamart, 1875), no traço do elenco: gomos com contorno grosso, 2 tons, cabinho torto e folha.
O xingamento é riscado na casca: "#@!%" de desenho (o jornal não diz qual era) e ESTICA junto quando ela cresce.
  P: x, y (tela), esc (escala), cresce (0..1: abóbora pequena -> madura), txt (0..1: quanto do risco aparece),
     estica (0..1: letras esticando como borracha), sq (squash), oculos (bool), boca (0..1: a abóbora "fala"), cor"""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import sif

LINHA = '#1c1514'; LW = 6.0
LAR, LAR_SH, LAR_LT = '#f08a24', '#c86414', '#ffb45a'
VERDE, VERDE_DK = '#5f9a3c', '#3c6a24'
RISCO = '#7a3a0e'


def _ell(cx, cy, rx, ry, n=40, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (0 if a1 - a0 >= 6.28 else 1))]


def glyph(c, x, y, w, h):
    """letras de desenho de xingamento (#, @, !, %) como traços"""
    L = []
    if c == '#':
        for k in (-0.25, 0.25):
            L += [[(x + k * w - 0.1 * w, y - 0.5 * h), (x + k * w + 0.1 * w, y + 0.5 * h)], [(x - 0.5 * w, y + k * h * 0.8), (x + 0.5 * w, y + k * h * 0.8)]]
    elif c == '@':
        L += [_ell(x, y, 0.45 * w, 0.48 * h, 20, 0.0, 5.6), _ell(x + 0.02 * w, y, 0.18 * w, 0.2 * h, 12)]
    elif c == '!':
        L += [[(x, y - 0.5 * h), (x, y + 0.2 * h)], [(x, y + 0.42 * h), (x, y + 0.5 * h)]]
    elif c == '%':
        L += [[(x + 0.45 * w, y - 0.5 * h), (x - 0.45 * w, y + 0.5 * h)], _ell(x - 0.25 * w, y - 0.28 * h, 0.13 * w, 0.15 * h, 10), _ell(x + 0.25 * w, y + 0.28 * h, 0.13 * w, 0.15 * h, 10)]
    elif c == '*':
        for a in range(3):
            t = a * math.pi / 3
            L.append([(x - 0.5 * w * math.cos(t), y - 0.5 * h * math.sin(t)), (x + 0.5 * w * math.cos(t), y + 0.5 * h * math.sin(t))])
    return L


def draw(P):
    k = 0.25 + 0.75 * P.get('cresce', 1.0)
    esc = P.get('esc', 1.0)
    R = 130.0 * k * esc
    sq = P.get('sq', 0.0)
    rx, ry = R * (1.18 + 0.15 * sq), R * (0.86 - 0.15 * sq)
    cx, cy = P.get('x', 540.0), P.get('y', 1300.0) - ry
    out = []
    # sombra
    out.append(sif.region(_ell(cx, cy + ry * 0.98, rx * 0.95, ry * 0.16, 30), (0, 0, 0, 0.18)))
    # gomos: de fora para dentro
    cor, sh, lt = P.get('cor', LAR), LAR_SH, LAR_LT
    body = _ell(cx, cy, rx, ry, 48)
    out += [sif.region(body, cor), sif.region([(x + 0.06 * rx, y + 0.02 * ry) for x, y in body[2:22]], sh)]
    for f in (0.70, 0.38):
        for sd in (-1, 1):
            g = _ell(cx + sd * rx * (1 - f) * 0.55, cy, rx * f * 0.62, ry * 0.98, 30, -math.pi / 2, math.pi / 2) if sd > 0 else _ell(cx + sd * rx * (1 - f) * 0.55, cy, rx * f * 0.62, ry * 0.98, 30, math.pi / 2, 3 * math.pi / 2)
            out.append(sif.outline(g, sh, LW * 0.8 * esc * k))
    out.append(sif.region(_ell(cx - rx * 0.45, cy - ry * 0.45, rx * 0.16, ry * 0.10, 16), lt))
    out.append(sif.outline(body + [body[0]], LINHA, LW * esc * max(0.6, k)))
    # cabinho e folha
    st = [(cx - 0.05 * R, cy - ry * 0.92), (cx - 0.02 * R, cy - ry * 1.25), (cx + 0.12 * R, cy - ry * 1.40), (cx + 0.10 * R, cy - ry * 1.22), (cx + 0.08 * R, cy - ry * 0.92)]
    out += [sif.region(st, VERDE_DK), sif.outline(st, LINHA, LW * 0.7 * esc)]
    lf = [(cx + 0.10 * R, cy - ry * 1.10), (cx + 0.45 * R, cy - ry * 1.35), (cx + 0.70 * R, cy - ry * 1.15), (cx + 0.40 * R, cy - ry * 0.98)]
    out += [sif.region(lf, VERDE), sif.outline(lf + [lf[0]], LINHA, LW * 0.6 * esc)]
    # o xingamento riscado na casca (cresce junto e estica como borracha)
    txt = P.get('txt', 0.0)
    if txt > 0:
        s = '#@!%*!'
        n = max(1, int(round(len(s) * min(1.0, txt))))
        e = P.get('estica', 0.0)
        gw, gh = rx * 0.26 * (1 + 0.6 * e), ry * 0.42 * (1 - 0.25 * e)
        x0 = cx - (len(s) - 1) * gw * 0.62 / 2
        for i, c in enumerate(s[:n]):
            x = x0 + i * gw * 0.62
            curv = (x - cx) / rx                    # acompanha a curva da abóbora
            yy = cy + 0.10 * ry * curv * curv
            ww = gw * 0.55 * (1 - 0.35 * curv * curv)
            for seg in glyph(c, x, yy, ww, gh):
                out.append(sif.outline(seg, '#ffd9a0', LW * 1.5 * esc * k))      # risco: borda clara...
                out.append(sif.outline(seg, RISCO, LW * 0.9 * esc * k))          # ...e o fundo escuro do corte
    # óculos (a abóbora lendo a si mesma)
    if P.get('oculos'):
        for sd in (-1, 1):
            e_ = _ell(cx + sd * 0.30 * rx, cy - 0.40 * ry, 0.17 * rx, 0.15 * ry, 24)
            out += [sif.region(e_, (0.9, 0.97, 1.0, 0.5)), sif.outline(e_ + [e_[0]], LINHA, LW * 0.8 * esc)]
            out.append(sif.region(_ell(cx + sd * 0.30 * rx, cy - 0.40 * ry, 0.06 * rx, 0.07 * ry, 12), LINHA))
        out.append(sif.outline([(cx - 0.13 * rx, cy - 0.42 * ry), (cx + 0.13 * rx, cy - 0.42 * ry)], LINHA, LW * 0.7 * esc))
    if P.get('boca', 0) > 0:                         # a abóbora "xinga" (boca de lanterna abrindo e fechando)
        b = P['boca']
        m = [(cx - 0.35 * rx, cy + 0.30 * ry), (cx, cy + (0.30 + 0.35 * b) * ry), (cx + 0.35 * rx, cy + 0.30 * ry), (cx, cy + 0.38 * ry)]
        out += [sif.region(m, '#5a1a08'), sif.outline(m + [m[0]], LINHA, LW * 0.8 * esc)]
    return out
