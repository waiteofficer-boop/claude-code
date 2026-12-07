"""Base do episódio O COLLIE QUE DESOBEDECEU: cenários da Escócia (collie_cen.html), narração nova (vo_collie), elenco novo,
o collie e as ovelhas como bichos do motor. Reaproveita as ferramentas do Jack (poses, câmera, andar)."""
import os, json, wave, math
import numpy as np
import jk_base as JB
from jk_base import *                      # elad_base, base, fix, fix_close, HIP0, andar ...
import plano_gen as PGN
import plano1 as P1
import elenco_collie, collie, ovelha
import animacao as _A
H = os.path.dirname(os.path.abspath(__file__))
PGN.PAGE = 'collie_cen.html'
_w = wave.open(os.path.join(H, 'vo_collie', 'narracao.wav'))
P1.SR = _w.getframerate()
P1.AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
P1.WORDS = json.load(open(os.path.join(H, 'vo_collie', 'palavras.json')))
JB.BIG = ('três', 'desobedeceu', 'sumido', 'nada', 'não', 'novo', 'vivo', 'ninguém', 'só', 'sim')
collie.U, collie.GVR = 260.0, 1300.0
COLLIE_PPM = 0.98 * 260.0 / 0.62          # collie: ~62 cm até o alto da cabeça
OVELHA_PPM = 0.62 * 260.0 / 0.80          # ovelha: ~80 cm


def cao(name, state, **k):
    """o collie no motor: respira e abana o rabo sozinho, pisca a cada 2-4 s"""
    def st(tl, state=state):
        d = state(tl)
        d.setdefault('resp', tl / 1.3)
        d.setdefault('rabo', tl * (2.4 if d.get('feliz', 0) > 0.3 else 0.9))
        if d.get('blink') is None:
            ph = (tl + 0.7) % 3.1
            d['blink'] = 1.0 if ph < 0.09 else 0.0
        d.setdefault('fase', tl * 2.0)
        return d
    d = dict(name=name, state=st, mod=collie, ppm=COLLIE_PPM, no_shadow=False); d.update(k); return d


def ovelha_(name, state, **k):
    d = dict(name=name, state=state, mod=ovelha, ppm=OVELHA_PPM, no_shadow=False); d.update(k); return d


# ---- traço vivo em todo desenho (pedido do Waite: quadro a quadro): o contorno treme mais a cada desenho
_ap0 = PGN.Shot.actor_pose


def _ap(self, a, tl):
    e = _ap0(self, a, tl)
    e.setdefault('boil', 3.0)
    return e


PGN.Shot.actor_pose = _ap
import personagem as PG


def gorro(lim, P, tl, mao='R'):
    """o gorrinho de lã amarelo do menino, na mão do Elad (o objeto da história)"""
    h = lim[mao]['hand']; m = PGN.PPM
    cx, cy = h[0], h[1] - 0.07 * m
    dome = [(cx + 0.075 * m * math.cos(a), cy - 0.06 * m * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]]
    band = [(cx - 0.08 * m, cy), (cx + 0.08 * m, cy), (cx + 0.08 * m, cy + 0.03 * m), (cx - 0.08 * m, cy + 0.03 * m)]
    pom = PG.ellipse(cx, cy - 0.075 * m, 0.022 * m, 0.022 * m, 12)
    o = [PG.region(dome, '#e0b040'), PG.outline(dome, '#1c1514', 0.004 * PG.S), PG.region(band, '#c89a30'), PG.outline(band, '#1c1514', 0.004 * PG.S, loop=True),
         PG.region(pom, '#e8c060'), PG.outline(pom, '#1c1514', 0.003 * PG.S, loop=True)]
    for k in range(-2, 3):
        o.append(PG.outline([(cx + k * 0.025 * m, cy - 0.005 * m), (cx + k * 0.02 * m, cy - 0.05 * m)], '#b88a28', 0.003 * PG.S))
    return o


def cajado(lim, P, tl, mao='R'):
    """cajado do pastor: da mão até o chão, com a volta em cima"""
    h = lim[mao]['hand']; m = PGN.PPM
    top = (h[0] + 0.02 * m, h[1] - 0.30 * m); bot = (h[0] + 0.06 * m, PGN.G)
    hook = [top, (top[0] + 0.06 * m, top[1] - 0.08 * m), (top[0] + 0.13 * m, top[1] - 0.04 * m), (top[0] + 0.12 * m, top[1] + 0.04 * m)]
    return [PG.outline([bot, top], '#1c1514', 0.020 * PG.S), PG.outline([bot, top], '#8a5a32', 0.012 * PG.S),
            PG.outline(hook, '#1c1514', 0.020 * PG.S), PG.outline(hook, '#8a5a32', 0.012 * PG.S)]


def lanterna(lim, P, tl, mao='R', luz=True):
    """lanterna de querosene pendurada na mão (busca à noite e de dia)"""
    h = lim[mao]['hand']; m = PGN.PPM
    cx, cy = h[0], h[1] + 0.12 * m
    body = [(cx - 0.05 * m, cy - 0.06 * m), (cx + 0.05 * m, cy - 0.06 * m), (cx + 0.06 * m, cy + 0.08 * m), (cx - 0.06 * m, cy + 0.08 * m)]
    o = []
    if luz:
        o.append(PG.region(PG.ellipse(cx, cy, 0.22 * m, 0.22 * m, 24), (1.0, 0.85, 0.45, 0.28)))
    o += [PG.outline([(h[0], h[1]), (cx, cy - 0.06 * m)], '#1c1514', 0.006 * PG.S), PG.region(body, '#f6d880'), PG.outline(body, '#1c1514', 0.005 * PG.S, loop=True),
          PG.region([(cx - 0.065 * m, cy - 0.06 * m), (cx + 0.065 * m, cy - 0.06 * m), (cx, cy - 0.11 * m)], '#2a2a2e')]
    return o


def zzz(im, x, y, t, size=60):
    """Zzz do sono: três letras subindo e balançando"""
    for k in range(3):
        ph = (t * 0.8 + k / 3.0) % 1.0
        PGN.label(im, 'z' if k < 2 else 'Z', int(x + 40 * k + 18 * math.sin(ph * 6)), int(y - 160 * ph), int(size * (0.7 + 0.4 * ph)), bg=(250, 244, 226))


def W(word, n=0):
    """tempo (s) da n-ésima ocorrência de uma palavra na narração"""
    k = 0
    for w in P1.WORDS:
        if ''.join(c for c in w['w'].lower() if c.isalpha()) == word:
            if k == n:
                return w['s']
            k += 1
    raise KeyError(word)
