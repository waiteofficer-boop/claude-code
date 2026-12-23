"""E SE VOCÊ ACORDASSE NO BRASIL DE 1887? (sertão da Bahia: o meteorito do Bendegó) — 19 planos sobre vo_1887.
Cenário: Blender (sertao1887.py) + relevo terreno1887.py. Coordenadas do motor: Y pra cima; riacho seco perto de z = 0;
morro do achado ao sul (topo em z = -175); estrada da expedição rumo ao norte (+z) até a estação de Jacuricy (z = 1900);
Paço de São Cristóvão (Museu Nacional) e o salão com a pedra ficam longe, isolados."""
import math, os, sys
import numpy as np
import b87_base as B
from b87_base import BR
import plano_gen as PGN
import atua as AT
import luz as LZ
import operador as OP
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v2d'))
import terreno1887 as T

G = PGN.G
ease = PGN.ease
stamp, lab, elad, lin, fnt = BR.stamp, BR.lab, BR.elad, BR.lin, BR.fnt
M = B.MEMES_T
SH = {}
VERM = (170, 30, 30)
VERDE = (20, 120, 60)
AZUL = (30, 70, 150)
MARROM = (120, 60, 20)
RES = 70
H = T.H


def EB(**k):
    d = dict(arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'relax', 'L': 'relax'})
    d.update(k)
    return B.elad_base(**d)


def WA(word, depois=0.0):
    for w in B.P1.WORDS:
        if ''.join(c for c in w['w'].lower() if c.isalpha()) == word and w['s'] >= depois - 1e-6:
            return w['s']
    raise KeyError(word)


def grade(im, antigo=False, tarde=False):
    """sertão: quente e seco; 'antigo' (1784/1785) = sépia de foto velha com vinheta"""
    a = np.asarray(im, np.float32)
    lum = a.mean(axis=2, keepdims=True)
    if antigo:
        a = a * 0.45 + lum * 0.55
        a = a * np.array([1.10, 0.98, 0.78], np.float32)
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        v = 1 - 0.45 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) ** 1.4
        a = a * np.clip(v, 0.35, 1)[..., None]
    else:
        a = a * 0.92 + lum * 0.08
        a = (a - 128) * 1.06 + 128
        a = a * (np.array([1.06, 1.0, 0.92], np.float32) if not tarde else np.array([1.08, 0.97, 0.88], np.float32))
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def shot(nome, t0, t1, keys, actors=(), overlay=None, mostra=(), pos=None, anim=None, hide=(), main=None, page=None, bl=None, op=None, tarde=False):
    sh = PGN.Shot(nome, 0, t0, t1, OP.trilho(keys), actors=list(actors), overlay=overlay, main=main, hide=list(hide))
    sh.bl = dict(res=RES, mostra=list(mostra), pos=pos or {}, anim=anim or {}, tarde=tarde, **(bl or {}))
    if page: sh.page = page
    sh.luz = dict(LZ.PADRAO, sol=(-0.6, -0.8), quente=(1.12, 1.00, 0.84)) if not tarde else dict(LZ.PADRAO, sol=(0.9, -0.35), quente=(1.2, 0.92, 0.72))
    if op is not None and main: sh.operar(main, **op)
    SH[nome] = sh
    return sh


def ov(extra=None, antigo=False, tarde=False):
    def f(im, tq, tf, sh, qd):
        im = grade(im, antigo, tarde)
        r = extra(im, tq, tf, sh, qd) if extra else None
        if isinstance(r, Image.Image): im = r
        qd.setdefault('ov_txt', [])
        return im
    return f


def rumo(de, para):
    """ângulo th do Elad (0 = olhando pra +z, 90 = pra +x) pra olhar de 'de' até 'para' (x, z)"""
    return math.degrees(math.atan2(para[0] - de[0], para[1] - de[1]))


Z0 = T.meandro(0.0)                       # a pedra no leito do riacho
YP = H(0.0, Z0) + 0.22
PEDRA_RIACHO = [0.0, YP, Z0]
EXC = T.estrada_x(T.CARRO87_Z)            # o carretão na estrada (1887), virado pro norte
CARRO87 = [EXC, 0.0, T.CARRO87_Z, 0, -90, 0]
PEDRA_CARRO = [EXC, 1.14 + 0.36, T.CARRO87_Z, 0, 12, 0]

# ============================================================ c01 "E se você dormisse hoje..." (quarto de hoje, noite)
t1 = WA('e', 1.0)
SH['g01'] = PGN.Shot('g01', 0, 0.0, t1, OP.trilho([(0.0, [0.25, 1.5, 2.5], [-1.05, 0.85, -1.5], 50.0), (t1, [0.0, 1.35, 1.9], [-1.1, 0.85, -1.5], 50.0)]),
                     actors=[elad('elad', -0.55, -1.45, BR.KA, 1, YW=-0.12, ang=lambda tl: 90.0, pivo=(540.0, G - 330.0), no_foot=True)], overlay=BR.s01_over)
SH['g01'].page = 'br1950_cen.html'
SH['g01'].luz = dict(LZ.NOITE, sol=(0.8, -0.5))

# ============================================================ c02 "...e acordasse no Brasil de 1887?" — voo baixo sobre a caatinga e as serras
a0, a1 = t1, WA('cê')
tM = WA('mil') - a0
def _o2(im, tq, tf, sh, qd):
    if tq >= tM + 0.5: stamp(im, '1887', tq, tM + 0.5, size=190, col=VERM); qd['ov_txt'] = [(240, 1640, 840, 1880)]
shot('g02', a0, a1, [(0.0, [-500, 160, -620], [100, 0, 400], 52.0), (a1 - a0, [-160, 60, -200], [40, 2, 80], 54.0)], overlay=ov(_o2))

# ============================================================ c03 "Cê abre o olho... e tá no sertão da Bahia, no meio da caatinga." — acorda no mato seco
EX, EZ = T.E_ACORDA
a0, a1 = a1, WA('na', 8.0)
tS = WA('sertão') - a0; tCa = WA('caatinga') - a0
K3 = AT.filled([(0.0, EB(th=-20.0, hth=0.0, expr='happy', blink=1.0, squash=0.93, head_dy=10.0)),
                (0.2, dict(blink=0.0, squash=1.06, head_dy=-8.0, expr='shock', arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (0.5, dict(squash=1.0, head_dy=0.0)), (1.1, dict(expr='neutral', arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
                (1.6, dict(th=-150.0, hth=-140.0)), (tCa, dict(htilt=8.0, look=(-0.4, 0.0))), (a1 - a0, dict())])
def _o3(im, tq, tf, sh, qd):
    if tq >= tS: lab(im, 'SERTÃO DA BAHIA', tq, tS, y=240, size=66); qd['ov_txt'] = [(120, 190, 960, 300)]
shot('g03', a0, a1, [(0.0, [EX + 1.6, H(EX, EZ) + 1.4, EZ + 3.6], [EX, H(EX, EZ) + 1.3, EZ], 46.0), (1.3, [EX + 2.0, H(EX, EZ) + 2.2, EZ + 5.5], [EX, H(EX, EZ) + 1.5, EZ], 50.0),
                     (a1 - a0, [EX + 6.5, H(EX, EZ) + 3.4, EZ + 9.0], [EX - 40, 0, EZ - 70], 56.0)],
     actors=[elad('elad', EX, EZ, K3, 3, YW=H(EX, EZ))], overlay=ov(_o3), main='elad', op=dict(desde=0.0, max_dist=8.0))

# ============================================================ c04 "Na sua frente tem uma pedra de metal, com mais de dois metros." — a pedra no leito
PX, PZ = T.E_PEDRA
YE = H(PX, PZ)
thP = rumo((PX, PZ), (0.0, Z0))
a0, a1 = a1, WA('ela')
tPe = WA('pedra', 9.0) - a0; tD = WA('dois') - a0
K4 = AT.filled([(0.0, EB(th=thP + 40, hth=thP + 30, expr='neutral')), (tPe - 0.3, dict(th=thP, hth=thP)), (tPe - 0.05, dict(th=thP + 150, hth=thP + 165)),
                (tPe, dict(expr='shock', squash=1.06, head_dy=-6.0, arm_fk={'R': (-60.0, -40.0), 'L': (60.0, 40.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (tPe + 0.3, dict(squash=1.0, head_dy=0.0)), (tPe + 1.2, dict(expr='neutral', arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
                (a1 - a0, dict())])
def _o4(im, tq, tf, sh, qd):
    if tq >= tD: stamp(im, 'MAIS DE 2 METROS', tq, tD, size=110, col=MARROM); qd['ov_txt'] = [(60, 1640, 1020, 1880)]
dpx, dpz = (0.0 - PX), (Z0 - PZ)
nrm = math.hypot(dpx, dpz); ux, uz = dpx / nrm, dpz / nrm
# por cima do ombro do Elad: ele em primeiro plano (direita), a pedra no leito lá na frente
rx_, rz_ = uz, -ux                                  # direita de quem olha pra pedra
shot('g04', a0, a1, [(0.0, [PX - ux * 3.6 + rx_ * 1.3, YE + 1.9, PZ - uz * 3.6 + rz_ * 1.3], [PX + (0.0 - PX) * 0.5, (YE + YP) / 2, PZ + (Z0 - PZ) * 0.5], 52.0),
                     (a1 - a0, [PX - ux * 2.8 + rx_ * 1.2, YE + 1.8, PZ - uz * 2.8 + rz_ * 1.2], [PX + (0.0 - PX) * 0.6, (YE + YP) / 2, PZ + (Z0 - PZ) * 0.6], 48.0)],
     actors=[elad('elad', PX, PZ, K4, 4, YW=YE)], overlay=ov(_o4), pos={'pedra': PEDRA_RIACHO + [0, 23, 0]})

# ============================================================ c05 "Ela caiu do CÉU." — da pedra pro céu (o rastro de fogo) — meme 1 depois
a0, a1 = a1, M[0]['t0']
def _o5(im, tq, tf, sh, qd):
    d = ImageDraw.Draw(im, 'RGBA')
    k = min(1.0, tq / max(0.1, (a1 - a0)))
    x1, y1 = 880 - 420 * k, 120 + 520 * k                         # bola de fogo descendo pelo céu, com rastro
    for i in range(18):
        f = i / 18.0; x = x1 + 260 * f; y = y1 - 320 * f
        r = 34 * (1 - f) + 6
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, int(200 - 120 * f), 60, int(230 * (1 - f))))
    d.ellipse((x1 - 30, y1 - 30, x1 + 30, y1 + 30), fill=(255, 250, 220, 255))
shot('g05', a0, a1, [(0.0, [1.8, YP + 0.9, Z0 + 2.6], [0.0, YP + 0.2, Z0], 50.0), (a1 - a0, [1.6, YP + 0.7, Z0 + 2.2], [-6.0, YP + 14.0, Z0 - 10.0], 60.0)],
     overlay=ov(_o5), pos={'pedra': PEDRA_RIACHO + [0, 23, 0]})

# ============================================================ c06 "Um menino achou ela em 1784, cuidando do gado." — o morro, o gado, a pedra (foto velha)
TX_, TZ_ = T.TOPO
YT = H(TX_, TZ_)
a0, a1 = M[0]['t1'], WA('no', 17.8)
tA = WA('mil', 15.0) - a0; tG = WA('gado') - a0
def _o6(im, tq, tf, sh, qd):
    if tq >= tA: stamp(im, '1784', tq, tA, size=170, col=MARROM, y=300)
    if tq >= tG: lab(im, 'UM MENINO CUIDANDO DO GADO', tq, tG, y=1700, size=52)
    qd['ov_txt'] = ([(240, 180, 840, 420)] if tq >= tA else []) + ([(40, 1650, 1040, 1760)] if tq >= tG else [])
shot('g06', a0, a1, [(0.0, [TX_ + 26, YT + 6, TZ_ + 24], [TX_, YT + 0.5, TZ_], 48.0), (a1 - a0, [TX_ + 14, YT + 3.2, TZ_ + 13], [TX_, YT + 0.4, TZ_], 46.0)],
     overlay=ov(_o6, antigo=True), mostra=['gado'], pos={'pedra': [TX_, YT + 0.30, TZ_, 0, 40, 0]})

# ============================================================ c07 "No ano seguinte, tentaram levar ela num carro de boi..." — 12 juntas na descida (1785)
def slope_pitch(z):
    return math.degrees(math.atan2(H(0, z + 1) - H(0, z - 1), 2.0))
Z85a, Z85b = -126.0, -116.0
a0, a1 = a1, WA('o', 20.4)
tAn = WA('ano', 17.8) - a0
def _o7(im, tq, tf, sh, qd):
    if tq >= tAn: stamp(im, '1785', tq, tAn, size=170, col=MARROM, y=300); qd['ov_txt'] = [(240, 180, 840, 420)]
def _c85(t, z):
    return (t, [0.0, H(0, z), z], [-slope_pitch(z), -90, 0])
def _p85(t, z):
    return (t, [0.0, H(0, z) + 1.5, z], [-slope_pitch(z), 30, 0])
d7 = a1 - a0
shot('g07', a0, a1, [(0.0, [13, H(13, -110) + 3.2, -110], [0, H(0, -118) + 1.3, -116], 50.0), (d7, [10, H(10, -113) + 2.6, -113], [0, H(0, -116) + 1.3, -112], 48.0)],
     overlay=ov(_o7, antigo=True), mostra=['carro1785'],
     anim={'carro85': [_c85(0.0, Z85a), _c85(d7, Z85a + 3.0)], 'pedra': [_p85(0.0, Z85a), _p85(d7, Z85a + 3.0)]})

# ============================================================ c08 "o carro quebrou na descida, e a pedra rolou pro fundo de um riacho." — a pedra rola morro abaixo
a0, a1 = a1, WA('ficou')
tQ = WA('quebrou') - a0; tRo = WA('rolou') - a0; tRi = WA('riacho') - a0
zc = Z85a + 3.0
def _rola():
    ks = [(0.0, [0.0, H(0, zc) + 1.5, zc], [-slope_pitch(zc), 30, 0]), (tQ, [0.0, H(0, zc) + 1.5, zc], [-slope_pitch(zc), 30, 0]),
          (tQ + 0.35, [2.4, H(2.4, zc + 1.5) + 0.9, zc + 1.5], [-30, 40, -40])]
    zs = np.linspace(zc + 1.5, Z0, 9)
    t0_, t1_ = tQ + 0.35, tRi + 0.3
    for i, z in enumerate(zs[1:], 1):
        x = 2.4 + 2.6 * (i / 8.0) - 5.0 * max(0, i - 6) / 8.0 * 2.2
        x = 5.0 if i < 7 else (5.0 - (i - 6) * 2.5)
        t = t0_ + (t1_ - t0_) * i / 8.0
        ks.append((t, [x, H(x, z) + 0.45, z], [-30 - i * 110, 40 + i * 20, -40]))
    ks.append((a1 - a0, [0.0, YP, Z0], [0, 23, 0]))
    return ks
K8 = _rola()
def _o8(im, tq, tf, sh, qd):
    if tq >= tRi: lab(im, 'RIACHO BENDEGÓ', tq, tRi, y=240, size=62); qd['ov_txt'] = [(140, 190, 940, 300)]
shot('g08', a0, a1, [(0.0, [15, H(15, -108) + 3.5, -106], [1, H(0, zc) + 1.2, zc], 50.0), (tRo + 0.3, [20, H(20, -60) + 6, -58], [5, H(5, -62), -62], 54.0),
                     (a1 - a0, [11, YP + 3.2, 10], [0.5, YP, Z0], 50.0)],
     overlay=ov(_o8, antigo=True), mostra=['carro1785'], pos={'carro85': [0.0, H(0, zc), zc, -slope_pitch(zc), -90, 0]}, anim={'pedra': K8})

# ============================================================ c09 "Ficou lá mais de CEM anos." — a pedra no leito, os anos passando
a0, a1 = a1, M[1]['t0']
tC = WA('cem') - a0
def _o9(im, tq, tf, sh, qd):
    k = ease(tq / max(0.1, (a1 - a0) * 0.9))
    stamp(im, str(int(1785 + 101 * k)), tq, 0.0, size=170, col=MARROM, y=300)
    if tq >= tC: lab(im, 'MAIS DE 100 ANOS ALI', tq, tC, y=1700, size=58)
    qd['ov_txt'] = [(240, 180, 840, 420)] + ([(60, 1650, 1020, 1760)] if tq >= tC else [])
shot('g09', a0, a1, [(0.0, [3.2, YP + 1.0, Z0 + 3.0], [0, YP + 0.1, Z0], 46.0), (a1 - a0, [2.4, YP + 0.7, Z0 + 2.2], [0, YP + 0.1, Z0], 44.0)],
     overlay=ov(_o9), pos={'pedra': PEDRA_RIACHO + [0, 23, 0]}, bl=dict(sol_az=200))

# ============================================================ c10 "Agora, o imperador Dom Pedro II quer essa pedra no Rio de Janeiro." — o Paço de São Cristóvão
QX, QZ = T.PACO
a0, a1 = M[1]['t1'], WA('só', 31.0)
tDP = WA('dom') - a0; tRJ = WA('rio', 30.0) - a0
def _o10(im, tq, tf, sh, qd):
    if tq >= tDP: lab(im, 'IMPERADOR DOM PEDRO II', tq, tDP, y=240, size=60)
    if tq >= tRJ: stamp(im, 'QUER A PEDRA NO RIO', tq, tRJ, size=88, col=VERDE)
    qd['ov_txt'] = ([(60, 190, 1020, 300)] if tq >= tDP else []) + ([(40, 1640, 1040, 1880)] if tq >= tRJ else [])
shot('g10', a0, a1, [(0.0, [QX - 40, 4, QZ - 150], [QX, 16, QZ], 50.0), (a1 - a0, [QX - 18, 7, QZ - 95], [QX, 18, QZ], 48.0)], overlay=ov(_o10), mostra=['imperio'])

# ============================================================ c11 "Só que ela pesa mais de CINCO toneladas." — o Elad tenta levantar a pedra (no leito)
LX = 2.9; LZ_ = T.meandro(LX); YL = H(LX, LZ_)
a0, a1 = a1, WA('então')
tCi = WA('cinco') - a0
K11 = AT.filled([(0.0, EB(th=-90.0, hth=-90.0, expr='happy', look=(-0.5, -0.5))),
                 (0.3, dict(squash=0.90, head_dy=10.0, arm_fk={'R': (-35.0, -20.0), 'L': (35.0, 20.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, expr='sad', blink=0.6)),
                 (0.7, dict(squash=0.93, head_dy=6.0)), (1.1, dict(squash=0.89, head_dy=11.0)), (tCi, dict(squash=1.0, head_dy=0.0, expr='shock', th=-20.0, hth=-10.0, blink=0.0,
                  arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})), (a1 - a0, dict())])
def _o11(im, tq, tf, sh, qd):
    if tq >= tCi: stamp(im, '5 TONELADAS', tq, tCi, size=150, col=VERM); qd['ov_txt'] = [(120, 1640, 960, 1880)]
shot('g11', a0, a1, [(0.0, [LX + 3.2, YL + 1.5, LZ_ + 3.0], [1.3, YL + 0.8, LZ_], 48.0), (a1 - a0, [LX + 2.6, YL + 1.4, LZ_ + 2.6], [1.5, YL + 0.8, LZ_], 46.0)],
     actors=[elad('elad', LX, LZ_, K11, 11, YW=YL)], overlay=ov(_o11), pos={'pedra': PEDRA_RIACHO + [0, 23, 0]})   # sem operador: no leito (y < 0) ele mirava alto demais

# ============================================================ c12 "Então botam trilho na frente da carroça, pedaço por pedaço, e os bois vão puxando." — a expedição
a0, a1 = a1, WA('são', 37.5)
tTr = WA('trilho') - a0; tBo = WA('bois') - a0
def _o12(im, tq, tf, sh, qd):
    if tq >= tTr: lab(im, 'TRILHOS NA FRENTE', tq, tTr, y=240, size=62); qd['ov_txt'] = [(140, 190, 940, 300)]
d12 = a1 - a0
shot('g12', a0, a1, [(0.0, [EXC + 9, 3.0, T.CARRO87_Z - 4], [EXC, 1.4, T.CARRO87_Z + 2], 50.0), (tBo, [EXC + 10, 3.4, T.CARRO87_Z + 16], [EXC, 1.3, T.CARRO87_Z + 22], 52.0),
                     (d12, [EXC + 11, 4.2, T.CARRO87_Z + 40], [EXC + 0.5, 1.0, T.CARRO87_Z + 52], 54.0)],
     overlay=ov(_o12), mostra=['expedicao'], pos={'carro87': CARRO87}, anim={'pedra': [(0.0, PEDRA_CARRO[:3], PEDRA_CARRO[3:]), (d12, PEDRA_CARRO[:3], PEDRA_CARRO[3:])]})

# ============================================================ c13 "São 113 quilômetros até o trem... e leva 126 DIAS." — de cima, a estrada até a estação — meme 3 depois
a0, a1 = a1, M[2]['t0']
tTz = WA('treze') - a0; tDi = WA('dias') - a0
def _o13(im, tq, tf, sh, qd):
    if tq >= tTz and tq < tDi: stamp(im, '113 KM', tq, tTz, size=170, col=AZUL)
    if tq >= tDi: stamp(im, '126 DIAS', tq, tDi, size=170, col=VERM)
    qd['ov_txt'] = [(200, 1640, 880, 1880)] if tq >= tTz else []
shot('g13', a0, a1, [(0.0, [EXC - 150, 140, T.CARRO87_Z - 120], [EXC, 0, T.CARRO87_Z + 200], 52.0),
                     (a1 - a0, [EXC - 260, 420, T.CARRO87_Z + 300], [T.ESTACAO[0], 0, T.ESTACAO[1] - 100], 56.0)],
     overlay=ov(_o13), mostra=['expedicao', 'estacao'], pos={'carro87': CARRO87, 'pedra': PEDRA_CARRO}, bl=dict(sombra_dist=1500))

# ============================================================ c14 "Menos de um quilômetro por dia!" — o Elad esperando do lado do carretão
CX, CZ = T.E_CTA
YC = H(CX, CZ)
thC = rumo((CX, CZ), (EXC, T.CARRO87_Z))
a0, a1 = M[2]['t1'], WA('e', 45.0)
tMe = WA('menos') - a0
K14 = AT.filled([(0.0, EB(th=thC + 20, hth=thC + 10, expr='sad', look=(0.3, -0.2), blink=0.5)), (0.6, dict(shrug=12.0, htilt=-10.0)),
                 (1.2, dict(blink=1.0)), (1.35, dict(blink=0.5, shrug=0.0, htilt=6.0)), (a1 - a0, dict())])
def _o14(im, tq, tf, sh, qd):
    stamp(im, 'MENOS DE 1 KM POR DIA', tq, max(0.0, tMe), size=80, col=MARROM); qd['ov_txt'] = [(40, 1640, 1040, 1880)]
shot('g14', a0, a1, [(0.0, [CX + 3.2, YC + 1.6, CZ - 2.6], [CX, YC + 1.3, CZ], 46.0), (a1 - a0, [CX + 2.6, YC + 1.5, CZ - 2.1], [CX, YC + 1.3, CZ], 44.0)],
     actors=[elad('elad', CX, CZ, K14, 14, YW=YC)], overlay=ov(_o14), mostra=['expedicao'], pos={'carro87': CARRO87, 'pedra': PEDRA_CARRO}, main='elad', op={})

# ============================================================ c15 "E no caminho, a pedra ainda caiu da carroça, várias vezes." — a pedra despenca do carretão
a0, a1 = a1, M[3]['t0']
tCai = WA('caiu', 46.0) - a0; tVa = WA('várias') - a0
K15 = AT.filled([(0.0, EB(th=thC, hth=thC, expr='neutral')), (tCai + 0.25, dict(expr='shock', squash=1.08, head_dy=-8.0, arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                 (tCai + 0.55, dict(squash=1.0, head_dy=0.0)), (a1 - a0, dict())])
pc = PEDRA_CARRO
K15p = [(0.0, pc[:3], pc[3:]), (tCai, pc[:3], pc[3:]), (tCai + 0.25, [EXC + 1.2, 1.55, T.CARRO87_Z + 0.2], [0, 12, -35]),
        (tCai + 0.5, [EXC + 2.5, 0.45, T.CARRO87_Z + 0.5], [5, 15, -80]), (tCai + 0.62, [EXC + 2.7, 0.62, T.CARRO87_Z + 0.5], [3, 15, -84]),
        (tCai + 0.75, [EXC + 2.8, 0.42, T.CARRO87_Z + 0.5], [0, 15, -88]), (a1 - a0, [EXC + 2.8, 0.42, T.CARRO87_Z + 0.5], [0, 15, -88])]
def _o15(im, tq, tf, sh, qd):
    if tq >= tVa: stamp(im, 'VÁRIAS VEZES!', tq, tVa, size=110, col=VERM, y=300); qd['ov_txt'] = [(120, 180, 960, 420)]
shot('g15', a0, a1, [(0.0, [CX + 1.2, YC + 1.9, CZ - 5.6], [(CX + EXC) / 2 + 0.8, 1.1, (CZ + T.CARRO87_Z) / 2], 52.0), (a1 - a0, [CX + 0.9, YC + 1.8, CZ - 5.0], [(CX + EXC) / 2 + 1.0, 1.0, (CZ + T.CARRO87_Z) / 2], 50.0)],
     actors=[elad('elad', CX, CZ, K15, 15, YW=YC)], overlay=ov(_o15), mostra=['expedicao'], pos={'carro87': CARRO87}, anim={'pedra': K15p})

# ============================================================ c16 "Hoje, ela tá no Museu Nacional, no Rio..." — o Paço virou o Museu Nacional
a0, a1 = M[3]['t1'], WA('e', 52.7)
tMu = WA('museu') - a0
def _o16(im, tq, tf, sh, qd):
    if tq >= tMu: lab(im, 'MUSEU NACIONAL (RIO)', tq, tMu, y=240, size=62); qd['ov_txt'] = [(100, 190, 980, 300)]
shot('g16', a0, a1, [(0.0, [QX + 70, 5, QZ - 110], [QX, 15, QZ], 52.0), (a1 - a0, [QX + 45, 6, QZ - 80], [QX, 16, QZ], 50.0)], overlay=ov(_o16))

# ============================================================ c17 "...e sobreviveu até ao incêndio de 2018." — a pedra no salão do museu
SX, SZ = T.SALAO
a0, a1 = a1, WA('cê', 55.4)
tSo = WA('sobreviveu') - a0; tIn = WA('incêndio') - a0
def _o17(im, tq, tf, sh, qd):
    if tq >= tIn: lab(im, 'INCÊNDIO DE 2018', tq, tIn, y=240, size=62)
    if tq >= tSo: stamp(im, 'SOBREVIVEU!', tq, tSo + 0.6, size=140, col=VERDE)
    qd['ov_txt'] = ([(120, 190, 960, 300)] if tq >= tIn else []) + ([(120, 1640, 960, 1880)] if tq >= tSo else [])
shot('g17', a0, a1, [(0.0, [SX + 3.0, 2.2, SZ - 5.2], [SX, 1.1, SZ], 50.0), (a1 - a0, [SX + 1.8, 1.8, SZ - 3.6], [SX, 1.2, SZ], 46.0)], overlay=ov(_o17))

# ============================================================ c18 "Cê ajudaria a empurrar? Comenta EMPURRO." — CTA do lado do carretão
a0, a1 = a1, WA('porque')
tCo = WA('comenta') - a0
K18 = AT.filled([(0.0, EB(th=0.0, hth=0.0, expr='happy', look=(0.0, 0.0))), (0.5, dict(th=10.0, hth=25.0, arm_fk={'R': (-10.0, 25.0), 'L': (110.0, -5.0)}, hand_shape={'R': 'relax', 'L': 'point'})),
                 (tCo, dict(th=0.0, hth=0.0, arm_fk={'R': (-160.0, 20.0), 'L': (160.0, -20.0)}, hand_shape={'R': 'open', 'L': 'open'})), (a1 - a0, dict())])
def _o18(im, tq, tf, sh, qd):
    if tq >= tCo: stamp(im, 'COMENTA: EMPURRO', tq, tCo, size=100, col=VERDE); qd['ov_txt'] = [(60, 1630, 1020, 1880)]
shot('g18', a0, a1, [(0.0, [CX + 0.6, YC + 1.9, CZ - 5.6], [CX - 0.2, YC + 1.15, CZ], 46.0), (a1 - a0, [CX + 0.4, YC + 1.8, CZ - 5.0], [CX - 0.2, YC + 1.15, CZ], 44.0)],
     actors=[elad('elad', CX, CZ, K18, 18, YW=YC)], overlay=ov(_o18), mostra=['expedicao'], pos={'carro87': CARRO87, 'pedra': PEDRA_CARRO}, main='elad', op={})

# ============================================================ c19 "Porque se você acordasse no Brasil de 1887..." — fim de tarde, sobe sobre a caatinga (emenda no começo)
a0, a1 = a1, B.TOTAL
K19 = AT.filled([(0.0, EB(th=0.0, hth=0.0, expr='happy')), (0.8, dict(arm_fk={'R': (-90.0, 5.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'open', 'L': 'relax'})), (a1 - a0, dict(blink=1.0))])
def _o19(im, tq, tf, sh, qd):
    k = ease((tq - (a1 - a0 - 0.8)) / 0.8)
    if k > 0: im = Image.blend(im, Image.new('RGB', im.size, (10, 8, 14)), 0.8 * k)
    return im
shot('g19', a0, a1, [(0.0, [CX + 0.5, YC + 1.6, CZ - 4.0], [CX, YC + 1.4, CZ], 46.0), (1.0, [CX + 6, YC + 8, CZ - 20], [CX, YC + 1.6, CZ], 50.0),
                     (1.9, [CX + 30, 40, CZ - 80], [CX, 0, CZ + 40], 54.0), (a1 - a0, [CX + 260, 380, CZ - 700], [CX - 200, 0, CZ + 900], 58.0)],
     actors=[elad('elad', CX, CZ, K19, 19, YW=YC)], overlay=ov(_o19, tarde=True), mostra=['expedicao'], pos={'carro87': CARRO87, 'pedra': PEDRA_CARRO}, tarde=True)

ORDEM = ['g%02d' % i for i in range(1, 20)]
