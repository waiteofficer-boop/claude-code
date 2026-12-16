"""Base do episódio CHUVA DE CARNE: liga o motor dos planos ao cenário novo, à narração nova e ao elenco novo."""
import os, json, math, wave
import numpy as np
import plano_gen as PGN
import plano1 as P1
import elenco_carne, urubu
import sif
import personagem as PG

H = os.path.dirname(os.path.abspath(__file__))
PGN.PAGE = 'carne_cen.html'
G = PGN.G
# ---- narração nova para a boca (whisper + volume)
_w = wave.open(os.path.join(H, 'vo_carne', 'narracao.wav'))
P1.SR = _w.getframerate()
P1.AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
P1.WORDS = json.load(open(os.path.join(H, 'vo_carne', 'palavras.json')))
_m0 = P1.mouth_at
BIG = ('carne', 'provou', 'provaram', 'urubu', 'eca', 'transilvânia', 'nojenta')


def mouth_at(t):
    m = _m0(t)
    for w in P1.WORDS:
        if w['s'] - 0.03 <= t < w['e']:
            txt = ''.join(ch for ch in w['w'].lower() if ch.isalpha())
            if txt in BIG and m in ('A', 'O', 'E') and P1.rms(t) > 0.03:
                return 'BIG'
    return m


P1.mouth_at = mouth_at
URU_PPM = urubu.U / 0.55          # urubu pousado ~0,75 m de altura


def urubu_ator(name, state, **k):
    d = dict(name=name, state=state, mod=urubu, ppm=URU_PPM); d.update(k); return d


# ---- pedaços de carne crua (fx no mundo): bife marmorizado, com contorno
CARNE, CARNE_SH, GORD = '#c8485a', '#9e3044', '#f4d6d0'


def bife(cx, cy, r, rot, seed, sq=0.0):
    rng = np.random.default_rng(seed)
    n = 14
    rr = [r * (0.78 + 0.32 * rng.random()) for _ in range(n)]
    pts = [(cx + rr[i] * math.cos(rot + 2 * math.pi * i / n) * (1 + 0.5 * sq), cy + rr[i] * 0.62 * math.sin(rot + 2 * math.pi * i / n) * (1 - 0.4 * sq)) for i in range(n)]
    L = [PG.region(pts, CARNE, desc='bife'), PG.region([(x + r * 0.10, y + r * 0.10) for x, y in pts[n // 2:]], CARNE_SH)]
    for j in range(3):                                         # gordura marmorizada
        a = rot + rng.random() * 6.28
        L.append(PG.outline([(cx + r * 0.3 * math.cos(a), cy + r * 0.2 * math.sin(a)), (cx + r * 0.55 * math.cos(a + 0.6), cy + r * 0.3 * math.sin(a + 0.6))], GORD, max(2.0, r * 0.10)))
    L.append(PG.outline(pts, '#1c1514', max(3.0, r * 0.10), loop=True))
    return L


def chuva(shot, f, tl, t_ini, n=40, area=(-4.0, 4.0, -3.0, 2.5), vel=6.0, seed=3, tam=(0.05, 0.10), parar=None):
    """Carne caindo do céu: cada pedaço tem (X, Z), altura inicial e hora própria; cai com gravidade e quica achatado no chão."""
    out = []
    rng = np.random.default_rng(seed)
    for i in range(n):
        X = area[0] + (area[1] - area[0]) * rng.random(); Z = area[2] + (area[3] - area[2]) * rng.random()
        t0 = t_ini + rng.random() * 3.0
        sz = tam[0] + (tam[1] - tam[0]) * rng.random()
        if parar and t0 > parar:
            continue
        dt = tl - t0
        if dt < 0:
            continue
        Y = 7.0 - 0.5 * 9.8 * dt * dt
        sq = 0.0
        if Y <= 0:
            Y = 0.0; sq = max(0.0, 0.6 - (dt - math.sqrt(14 / 9.8)) * 3.0)      # bate e achata (SQUASH), depois fica
        p = shot.proj(f, X, Y + sz * 0.3, Z); q = shot.proj(f, X, Y + sz * 0.3 + sz, Z)
        r = abs(q[1] - p[1]) or 1.0
        if not (-50 < p[0] < 1130 and -50 < p[1] < 1970):
            continue
        out.append((Z, bife(p[0], p[1], r, i * 1.7 + dt * 9 * (Y > 0), seed * 100 + i, sq)))
    out.sort(key=lambda z: z[0])
    return [sif.group(L) for _, L in out]
