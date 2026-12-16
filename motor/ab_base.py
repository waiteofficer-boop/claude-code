"""Base do episódio AS ABÓBORAS DIFAMADORAS: cenário novo, narração nova (boca), elenco novo e a abóbora como 'bicho' do motor."""
import os, json, wave
import numpy as np
import plano_gen as PGN
import plano1 as P1
import elenco_abobora, abobora
import sif, personagem as PG

H = os.path.dirname(os.path.abspath(__file__))
PGN.PAGE = 'abobora_cen.html'
G = PGN.G
_w = wave.open(os.path.join(H, 'vo_abobora', 'narracao.wav'))
P1.SR = _w.getframerate()
P1.AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
P1.WORDS = json.load(open(os.path.join(H, 'vo_abobora', 'palavras.json')))
_m0 = P1.mouth_at
BIG = ('abóbora', 'xingamento', 'junto', 'inteira', 'eu', 'jornal', 'meses', 'sim', 'não', 'condenado')


def mouth_at(t):
    m = _m0(t)
    for w in P1.WORDS:
        if w['s'] - 0.03 <= t < w['e']:
            txt = ''.join(ch for ch in w['w'].lower() if ch.isalpha())
            if txt in BIG and m in ('A', 'O', 'E') and P1.rms(t) > 0.03:
                return 'BIG'
    return m


P1.mouth_at = mouth_at
abobora.U, abobora.GVR = 130.0, 1300.0
ABO_PPM = 2 * 1.18 * 130.0 / 0.45            # abóbora madura ~45 cm de largura


def abo(name, state, **k):
    d = dict(name=name, state=state, mod=abobora, ppm=ABO_PPM, no_shadow=True); d.update(k); return d


def elad_base(**k):
    d = dict(th=30.0, hth=26.0, lean=0.0, hip_tilt=0.0, sh_tilt=0.0, head_dy=0.0, htilt=0.0, squash=1.0, shrug=0.0, brow_up=0.0, curl_lag=0.0,
             arm_fk={'R': (-4.0, 12.0), 'L': (4.0, 12.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'lado', 'L': 'lado'}, expr='neutral')
    d.update(k); return d


def base(th, **k):
    d = dict(th=th, hth=th, lean=0.0, squash=1.0, head_dy=0.0, htilt=0.0, hip_tilt=0.0, sh_tilt=0.0, brow_up=0.0, expr='neutral', mouth='M',
             look=(0.0, 0.0), arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, shrug=0.0)
    d.update(k); return d


def rabat(lim, P, tl):
    """peitilho branco da beca (juiz e advogado)"""
    if abs(P.get('th', 0)) > 120:
        return []
    hc = lim['head']; R = PG.R
    x, y = hc[0], hc[1] + 1.05 * R
    w = 0.16 * R
    L = []
    for sd in (-1, 1):
        p = [(x + sd * 0.02 * R, y), (x + sd * (w + 0.02 * R), y), (x + sd * (w * 0.9 + 0.02 * R), y + 0.55 * R), (x + sd * 0.04 * R, y + 0.50 * R)]
        L += [PG.region(p, '#f8f6f0'), PG.outline(p, '#1c1514', 0.0035 * PG.S, loop=True)]
    return L
