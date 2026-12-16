"""Base do episódio O CACHORRO JACK: cenário de Woolwich, narração nova, elenco novo e o Jack como 'bicho' do motor."""
import os, json, wave, math
import numpy as np
import plano_gen as PGN
import plano1 as P1
import elenco_jack, cachorro
import animacao as _A
HIP0 = _A.HIP0
import sif, personagem as PG

H = os.path.dirname(os.path.abspath(__file__))
PGN.PAGE = 'jack_cen.html'
G = PGN.G
if os.path.exists(os.path.join(H, 'vo_jack', 'narracao.wav')):   # narração do episódio (os outros episódios carregam a sua)
    _w = wave.open(os.path.join(H, 'vo_jack', 'narracao.wav'))
    P1.SR = _w.getframerate()
    P1.AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
    P1.WORDS = json.load(open(os.path.join(H, 'vo_jack', 'palavras.json')))
_m0 = P1.mouth_at
BIG = ('treze', 'mesma', 'mesmo', 'tinha', 'todos', 'gratidão', 'sim', 'não', 'jack')


def mouth_at(t):
    m = _m0(t)
    for w in P1.WORDS:
        if w['s'] - 0.03 <= t < w['e']:
            txt = ''.join(ch for ch in w['w'].lower() if ch.isalpha())
            if txt in BIG and m in ('A', 'O', 'E') and P1.rms(t) > 0.03:
                return 'BIG'
    return m


P1.mouth_at = mouth_at
cachorro.U, cachorro.GVR = 260.0, 1300.0
CAO_PPM = 0.80 * 260.0 / 0.45          # terrier: ~45 cm até o alto da cabeça


def jack(name, state, **k):
    """o Jack no motor: respira e abana o rabo sozinho (vida), pisca a cada 2-4 s"""
    def st(tl, state=state):
        d = state(tl)
        d.setdefault('resp', tl / 1.4)
        d.setdefault('rabo', tl * (2.2 if d.get('feliz', 0) > 0.3 else 1.0))
        if d.get('blink') is None:
            ph = (tl + 0.4) % 2.7
            d['blink'] = 1.0 if ph < 0.09 else 0.0
        d.setdefault('fase', tl * 2.2)
        return d
    d = dict(name=name, state=st, mod=cachorro, ppm=CAO_PPM, no_shadow=False); d.update(k); return d


def elad_base(**k):
    d = dict(th=30.0, hth=26.0, lean=0.0, hip_tilt=0.0, sh_tilt=0.0, head_dy=0.0, htilt=0.0, squash=1.0, shrug=0.0, brow_up=0.0, curl_lag=0.0,
             arm_fk={'R': (-4.0, 12.0), 'L': (4.0, 12.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'lado', 'L': 'lado'}, expr='neutral')
    d.update(k); return d


def base(th, **k):
    d = dict(th=th, hth=th, lean=0.0, squash=1.0, head_dy=0.0, htilt=0.0, hip_tilt=0.0, sh_tilt=0.0, brow_up=0.0, expr='neutral', mouth='M',
             look=(0.0, 0.0), arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, shrug=0.0)
    d.update(k); return d


def bolsa(lim, P, tl):
    """bolsa de cartas do carteiro: alça cruzada do ombro ao quadril do outro lado, bolsa de couro com aba"""
    if abs(P.get('th', 0)) > 150: return []
    m = PGN.PPM; S_ = PG.S
    a = lim['L']['sh']; hpR = lim['R']['hp']
    b = (hpR[0] + 0.02 * m, hpR[1] - 0.02 * m)
    bag = [(b[0] - 0.13 * m, b[1] - 0.06 * m), (b[0] + 0.11 * m, b[1] - 0.06 * m), (b[0] + 0.12 * m, b[1] + 0.14 * m), (b[0] - 0.14 * m, b[1] + 0.14 * m)]
    aba = [bag[0], bag[1], (b[0] + 0.08 * m, b[1] + 0.04 * m), (b[0] - 0.10 * m, b[1] + 0.04 * m)]
    return [PG.outline([a, (b[0], b[1] - 0.06 * m)], '#1c1514', 0.016 * S_), PG.outline([a, (b[0], b[1] - 0.06 * m)], '#7a4a26', 0.010 * S_),
            PG.region(bag, '#8a5430'), PG.outline(bag, '#1c1514', 0.005 * S_, loop=True), PG.region(aba, '#6a3e22'), PG.outline(aba, '#1c1514', 0.004 * S_, loop=True),
            PG.region(PG.ellipse(b[0] - 0.01 * m, b[1] + 0.03 * m, 0.012 * m, 0.012 * m, 10), '#c8a040')]


def rolo(lim, P, tl, mao='R'):
    """rolo de atadura na mão"""
    h = lim[mao]['hand']; m = PGN.PPM
    e = PG.ellipse(h[0], h[1] - 0.03 * m, 0.035 * m, 0.035 * m, 20)
    return [PG.region(e, '#fbfbf6'), PG.outline(e, '#1c1514', 0.004 * PG.S, loop=True), PG.outline(PG.ellipse(h[0], h[1] - 0.03 * m, 0.012 * m, 0.012 * m, 10), '#c8c8c0', 0.003 * PG.S, loop=True)]


def carta(lim, P, tl, mao='R'):
    h = lim[mao]['hand']; m = PGN.PPM
    r = [(h[0] - 0.06 * m, h[1] - 0.08 * m), (h[0] + 0.06 * m, h[1] - 0.08 * m), (h[0] + 0.06 * m, h[1] - 0.005 * m), (h[0] - 0.06 * m, h[1] - 0.005 * m)]
    return [PG.region(r, '#f6efdc'), PG.outline(r, '#1c1514', 0.004 * PG.S, loop=True), PG.outline([r[0], (h[0], h[1] - 0.04 * m), r[1]], '#8a7a5a', 0.003 * PG.S)]


# ---- andar de verdade (ciclo clássico do kit: contato, descida, passagem, subida), para a ronda
def andar(st, th, x0, dirx=1, perfil=None):
    """devolve (extra(tl, e), XW(tl)): o ator anda no plano lateral; o corpo avança no mundo a cada desenho"""
    import walk_v4 as WV
    WV.PERS.setdefault(st, perfil or dict(adj='carteiro: passo firme', step=0.95, T=15, bob=1.5, sway=0.012, tilt=3.0, lift=2.0, arm=26, elbow=0.8, lean=2.0, twist=7))
    def cfg():
        WV.setup(st)
        return WV.WK
    WK = cfg()
    T = WK.T_STEP; adv_m = WK.STEP * PG.S / PGN.PPM
    def tau(tl):
        q = int(round(tl * 24)); q -= q % 2
        return q / T
    def extra(tl, e):
        cfg()
        P, c = WV.pose_at(st, tau(tl), th)
        keep = {k: P[k] for k in ('hip', 'hands', 'feet', 'leg_j', 'hip_abs', 'hands_abs', 'lean', 'sh_tilt', 'hip_tilt', 'twist', 'arm_ang', 'arm_reach', 'elbow_pref', 'knee_pref') if k in P}
        keep['th'] = th; keep['hth'] = e.get('hth', th)
        keep['arm_fk'] = {}                      # os braços balançam pelo ciclo de andar
        return keep
    def XW(tl):
        return x0 + dirx * tau(tl) * adv_m
    return extra, XW


def fix(cam, fov=40.0, ped=0.0, tilt=0.0):
    """Enquadramento revisado (diretor, rev. 3): abre o campo (fov) e desce a câmera (pedestal) para o Jack inteiro ficar acima
    da faixa da legenda (22% de baixo) e os rostos com margem de 5%. Valores achados pelo _fit.py (medida a seco)."""
    def c(tl):
        d = cam(tl)
        d = dict(pos=list(d['pos']), look=list(d['look']), fov=d.get('fov', 40.0) * fov / 40.0)
        d['pos'][1] += ped; d['look'][1] += ped + tilt
        return d
    return c


def fix_close(cam, dx=0.0, dz=0.0, ped=0.0):
    """Close do Jack (rev. 3): desloca de lado, afasta na linha da câmera e desce, para ele caber INTEIRO acima da faixa da legenda."""
    import numpy as _np
    def c(tl):
        d = cam(tl)
        p, l = _np.array(d['pos'], float), _np.array(d['look'], float)
        v = p - l; v[1] = 0; n = _np.linalg.norm(v); v = v / n if n > 0 else _np.array([0, 0, 1.0])
        p = p + v * dz; p[0] += dx; l[0] += dx; p[1] += ped; l[1] += ped
        return dict(pos=list(p), look=list(l), fov=d.get('fov', 40.0))
    return c
