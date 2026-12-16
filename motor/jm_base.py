"""Base do episódio O CACHORRO QUE MORREU EM 1896 E CONTINUA TRABALHANDO (Station Jim, Slough 1894-1896).
Cenários da estação vitoriana (jim_cen.html, com luz), narração vo_jim, elenco do Jim (prova 4 aprovada), o Jim (jim2) como bicho do motor,
luz nos personagens (luz.py) e a câmera que segue o olhar (cam_olhar.py)."""
import os, json, wave, math
import numpy as np
import jk_base as JB
from jk_base import *                      # elad_base, base, fix, fix_close, HIP0, andar ...
import plano_gen as PGN
import plano1 as P1
import elenco_jim as EL
import jim2, luz as LZ, cam_olhar as CO
import personagem as PG
from PIL import Image, ImageDraw

H = os.path.dirname(os.path.abspath(__file__))
PGN.PAGE = 'jim_cen.html'
if os.path.exists(os.path.join(H, 'vo_jim', 'narracao.wav')):   # narração do episódio (os outros episódios carregam a sua)
    _w = wave.open(os.path.join(H, 'vo_jim', 'narracao.wav'))
    P1.SR = _w.getframerate()
    P1.AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
    P1.WORDS = json.load(open(os.path.join(H, 'vo_jim', 'palavras.json')))
JB.BIG = ('trabalhando', 'latia', 'paddington', 'andando', 'prata', 'novembro', 'hoje', 'calma', 'moeda')
jim2.U, jim2.GVR = 260.0, 1300.0
JIM_PPM = 0.62 * 260.0 / 0.42             # vira-lata pequeno: ~42 cm até o alto da cabeça
NT_TOTAL = 67.9                           # narração 67,36 s + respiro final


def cao(name, state, vivo=True, **k):
    """o Jim no motor: respira, abana o rabo (que nunca para) e pisca a cada 2-4 s. vivo=False: o Jim empalhado (parado, olho de vidro)"""
    def st(tl, state=state):
        d = state(tl)
        if vivo:
            d.setdefault('resp', tl / 1.2)
            d.setdefault('rabo', tl * (3.0 if d.get('feliz', 0) > 0.3 else 1.6))
            if d.get('blink') is None:
                ph = (tl + 0.5) % 2.9
                d['blink'] = 1.0 if ph < 0.09 else 0.0
            d.setdefault('fase', tl * 2.4)
        else:
            d.setdefault('resp', 0.0); d.setdefault('rabo', 0.0); d.setdefault('blink', 0.0)
        return d
    d = dict(name=name, state=st, mod=jim2, ppm=JIM_PPM, no_shadow=True); d.update(k); return d


# ---- traço vivo em todo desenho (quadro a quadro): o contorno treme a cada desenho
_ap0 = PGN.Shot.actor_pose


def _ap(self, a, tl):
    e = _ap0(self, a, tl)
    e.setdefault('boil', 3.0)
    return e


PGN.Shot.actor_pose = _ap


def W(word, n=0):
    """tempo (s) da n-ésima ocorrência de uma palavra na narração"""
    k = 0
    for w in P1.WORDS:
        if ''.join(c for c in w['w'].lower() if c.isalpha()) == word:
            if k == n:
                return w['s']
            k += 1
    raise KeyError(word)


def gente(name, style, XW, ZW, fk, maos=None, **k):
    """ator humano com as mãos na pose do elenco aprovado (palma pra coxa, cotovelo dobrado): 'post' pode desenhar acessórios"""
    d = dict(name=name, style=style, XW=XW, ZW=ZW, fk=fk, feet=dict(R=(500.0, PGN.G), L=(585.0, PGN.G)), seed=hash(name) % 97)
    pr = EL.PROPS.get(style, {})
    if pr.get('post') and 'post' not in k: d['post'] = pr['post']
    if pr.get('pre') and 'pre' not in k: d['pre'] = pr['pre']
    d.update(k)
    return d


# ---------------- acessórios desenhados por cima (overlay, PIL) ----------------
def pig_box(qd, nome):
    p = qd['pigs'].get(nome)
    return p and p.get('box')


def moeda(d, x, y, r, prata=False, brilho=0.0):
    col = (205, 205, 215) if prata else (196, 140, 64)
    d.ellipse((x - r, y - r * 0.92, x + r, y + r * 0.92), fill=col, outline=(28, 20, 18), width=max(2, int(r * 0.18)))
    d.ellipse((x - r * 0.62, y - r * 0.56, x + r * 0.62, y + r * 0.56), outline=(150, 150, 160) if prata else (150, 100, 40), width=max(1, int(r * 0.10)))
    if brilho > 0:
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            d.line((x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 1.2, x + math.cos(a) * r * (1.2 + 0.9 * brilho), y + math.sin(a) * r * (1.2 + 0.9 * brilho)), fill=(255, 250, 220), width=max(2, int(r * 0.16)))


def vidro(im, shot, f, x0, x1, y0, y1, z, t, brilho=0.0, qd=None):
    """o VIDRO da vitrine, na frente do Jim: moldura escura, véu claro e faixas de reflexo que andam com a câmera"""
    pts = [shot.proj(f, x0, y0, z), shot.proj(f, x1, y0, z), shot.proj(f, x1, y1, z), shot.proj(f, x0, y1, z)]
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.polygon([tuple(p) for p in pts], fill=(220, 235, 240, 38))
    xa = min(p[0] for p in pts); xb = max(p[0] for p in pts); ya = min(p[1] for p in pts); yb = max(p[1] for p in pts)
    off = (xa * 0.35 + 140 * t) % max(1, (xb - xa))
    for k, (w_, a_) in enumerate(((0.10, 70), (0.04, 95), (0.06, 50))):
        cx = xa + (off + k * 0.33 * (xb - xa)) % (xb - xa)
        ww = w_ * (xb - xa)
        d.polygon([(cx, ya), (cx + ww, ya), (cx + ww - 0.35 * (yb - ya), yb), (cx - 0.35 * (yb - ya), yb)], fill=(255, 255, 255, int(a_ * (1 + brilho))))
    d.line([tuple(p) for p in pts] + [tuple(pts[0])], fill=(40, 26, 18, 255), width=10)
    if qd is not None:                              # quem está NA FRENTE da vitrine (pé no chão, abaixo do móvel) não leva vidro por cima
        import numpy as _np
        from scipy import ndimage as _nd
        a = _np.asarray(Image.open(qd['png']).convert('RGBA'))[..., 3] > 20
        lab, n = _nd.label(_nd.binary_dilation(a, iterations=2))
        base_y = shot.proj(f, 0.0, y0, z)[1]
        oa = _np.asarray(ov).copy()
        for i, sl in enumerate(_nd.find_objects(lab), 1):
            if sl is not None and sl[0].stop > base_y + 40:
                m = (lab[sl] == i)
                blk = oa[sl]; blk[..., 3][m] = 0; oa[sl] = blk
        ov = Image.fromarray(oa, 'RGBA')
    im = Image.alpha_composite(im.convert('RGBA'), ov)
    return im.convert('RGB')


def plim(im, x, y, t, size=90):
    if t < 0.6:
        PGN.comic(im, 'PLIM!', int(x), int(y), size, t)
