"""E SE VOCÊ ACORDASSE NO BRASIL DE 1960? (Brasília, inauguração 21/04/1960) — 20 planos sobre a narração vo_1960.
Cenário: Blender (brasilia60.py), luz física, texturas de foto. Câmera: trilho fluido (operador.trilho) + operador que segue o Elad.
Coordenadas do motor: Y pra cima; Eixo Monumental ao longo de Z; Congresso em z ~ -560 (torres em -612); Praça -660;
ministérios x = ±225, z -470..160; canteiro de obras em (330, 120); Rodoviária z = 1200; cerrado aberto em z > 2000."""
import math
import numpy as np
import b6_base as B
from b6_base import BR
import plano_gen as PGN
import atua as AT
import luz as LZ
import operador as OP
from PIL import Image, ImageDraw

G = PGN.G
ease = PGN.ease
stamp, lab, elad, lin, fnt = BR.stamp, BR.lab, BR.elad, BR.lin, BR.fnt
M = B.MEMES_T
SH = {}
VERM = (170, 30, 30)
VERDE = (20, 120, 60)
AZUL = (30, 70, 150)
RES = 70                                      # fundo do Blender em 70% (o motor amplia pra 1080x1920)


def EB(**k):
    d = dict(arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'relax', 'L': 'relax'})
    d.update(k)
    return B.elad_base(**d)


def WA(word, depois=0.0):
    for w in B.P1.WORDS:
        if ''.join(c for c in w['w'].lower() if c.isalpha()) == word and w['s'] >= depois - 1e-6:
            return w['s']
    raise KeyError(word)


def grade(im, k=0.10):
    """cor de filme de 1960: leve quente e um pouco de contraste"""
    a = np.asarray(im, np.float32)
    a = (a - 128) * 1.05 + 128
    a = a * np.array([1.03, 1.0, 0.94], np.float32)
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def poeira(im, t, forca=1.0, seed=1):
    """poeira vermelha no ar: véu + grãos voando"""
    if forca <= 0: return im
    a = np.asarray(im, np.float32)
    veu = np.array([200, 150, 110], np.float32)
    y = np.linspace(0, 1, a.shape[0])[:, None, None]
    k = (0.10 + 0.22 * y) * forca
    a = a * (1 - k) + veu * k
    im = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    d = ImageDraw.Draw(im, 'RGBA')
    R = np.random.default_rng(seed)
    n = int(160 * forca)
    xs, ys, vs, ss = R.uniform(0, 1080, n), R.uniform(0, 1920, n), R.uniform(500, 1100, n), R.uniform(2, 7, n)
    for x, y0, v, s in zip(xs, ys, vs, ss):
        x2 = (x + v * t) % 1240 - 80; y2 = y0 + 40 * math.sin(t * 2 + x)
        d.ellipse((x2 - s, y2 - s * 0.6, x2 + s, y2 + s * 0.6), fill=(150, 80, 50, int(140 * min(1, forca))))
    return im


def shot(nome, t0, t1, keys, actors=(), overlay=None, scene=0, mult=False, hide=(), main=None, page=None, bl=None, op=None):
    sh = PGN.Shot(nome, scene, t0, t1, OP.trilho(keys), actors=list(actors), overlay=overlay, main=main, hide=list(hide))
    sh.bl = dict(res=RES, multidao=mult, **(bl or {}))
    if page: sh.page = page
    sh.luz = dict(LZ.PADRAO, sol=(-0.6, -0.7), quente=(1.10, 1.00, 0.86))
    if op is not None and main: sh.operar(main, **op)
    SH[nome] = sh
    return sh


def ov_padrao(extra=None, po=0.0):
    def f(im, tq, tf, sh, qd):
        im = grade(im)
        if po: im = poeira(im, tq, po)
        r = extra(im, tq, tf, sh, qd) if extra else None
        if isinstance(r, Image.Image): im = r
        qd.setdefault('ov_txt', [])
        return im
    return f


# ============================================================ d01 "E se você dormisse hoje..." (quarto de hoje, noite; cenário antigo)
T = [0.0]
t1 = WA('e', 1.0)
SH['d01'] = PGN.Shot('d01', 0, 0.0, t1, OP.trilho([(0.0, [0.25, 1.5, 2.5], [-1.05, 0.85, -1.5], 50.0), (t1, [0.0, 1.35, 1.9], [-1.1, 0.85, -1.5], 50.0)]),
                     actors=[elad('elad', -0.55, -1.45, BR.KA, 1, YW=-0.12, ang=lambda tl: 90.0, pivo=(540.0, G - 330.0), no_foot=True)], overlay=BR.s01_over)
SH['d01'].page = 'br1950_cen.html'
SH['d01'].luz = dict(LZ.NOITE, sol=(0.8, -0.5))

# ============================================================ d02 "...e acordasse no Brasil de 1960?" — acorda no meio do cerrado
EX, EZ = -900.0, -300.0                      # a oeste da Esplanada: o cerrado pra um lado, a cidade (a ~1 km) pro outro                          # onde o Elad acorda (cerrado aberto, a cidade a 3 km no horizonte)
a0, a1 = t1, WA('cê')
tM = WA('mil') - a0
K2 = AT.filled([(0.0, EB(th=10.0, hth=0.0, expr='happy', blink=1.0, squash=0.93, head_dy=10.0)),
                (0.15, dict(blink=0.0, squash=1.08, head_dy=-10.0, expr='shock', brow_up=1.0, arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (0.45, dict(squash=1.0, head_dy=0.0)), (tM - 0.2, dict(look=(-0.6, 0.0), hth=-40.0)), (tM + 0.3, dict(th=-30.0, look=(0.6, 0.0), hth=40.0)),
                (tM + 0.9, dict(th=10.0, hth=0.0, look=(0.0, 0.0), arm_fk={'R': (-25.0, -65.0), 'L': (25.0, 65.0)})), (a1 - a0, dict())])
def _o2(im, tq, tf, sh, qd):
    stamp(im, '1960', tq, tM + 0.5, size=170, col=VERM); qd['ov_txt'] = [(240, 1640, 840, 1880)] if tq >= tM + 0.5 else []
shot('d02', a0, a1, [(0.0, [EX + 0.4, 1.3, EZ + 3.2], [EX, 1.2, EZ], 44.0), (a1 - a0, [EX - 0.6, 1.45, EZ + 3.8], [EX, 1.3, EZ], 46.0)],
     actors=[elad('elad', EX, EZ, K2, 2)], overlay=ov_padrao(_o2), main='elad', op={})

# ============================================================ d03 "Cê abre o olho... e tá no meio do NADA." — grua sobe e mostra o vazio
a0, a1 = a1, WA('poeira')
tN = WA('nada') - a0
K3 = AT.filled([(0.0, EB(th=0.0, hth=0.0, expr='neutral', look=(0.0, 0.0))), (tN, dict(shrug=10.0, expr='sad', arm_fk={'R': (-25.0, -65.0), 'L': (25.0, 65.0)}, hand_shape={'R': 'open', 'L': 'open'})), (a1 - a0, dict())])
def _o3(im, tq, tf, sh, qd):
    if tq >= tN: stamp(im, 'NADA', tq, tN, size=150, col=VERM); qd['ov_txt'] = [(240, 1640, 840, 1880)]
shot('d03', a0, a1, [(0.0, [EX, 1.6, EZ - 4.0], [EX, 1.2, EZ], 46.0), (0.9, [EX + 6, 8, EZ - 14], [EX, 1.0, EZ], 52.0), (a1 - a0, [EX + 30, 60, EZ - 70], [EX, 0, EZ + 20], 60.0)],
     actors=[elad('elad', EX, EZ, K3, 3)], overlay=ov_padrao(_o3, po=0.25), main='elad')

# ============================================================ d04 "Poeira vermelha, cerrado..." — rente ao chão, poeira passando, ele tosse
a0, a1 = a1, WA('e', 8.0)
K4 = AT.filled([(0.0, EB(th=40.0, hth=30.0, expr='sad', look=(0.5, 0.2))), (0.4, dict(arm_fk={'R': (15.0, 150.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, squash=0.95, head_dy=6.0)),
                (0.6, dict(squash=1.02, head_dy=-3.0)), (0.8, dict(squash=0.95, head_dy=6.0)), (1.0, dict(squash=1.0, head_dy=0.0)), (a1 - a0, dict())])
def _o4(im, tq, tf, sh, qd):
    if tq >= 0.4 and tq < 1.2: PGN.comic(im, 'COF!', 760, 520, 100, tq - 0.4)
    qd['ov_txt'] = [(620, 420, 900, 620)] if 0.4 <= tq < 1.2 else []
shot('d04', a0, a1, [(0.0, [EX + 2.6, 0.5, EZ + 3.4], [EX, 1.1, EZ], 46.0), (a1 - a0, [EX + 1.4, 0.6, EZ + 4.2], [EX, 1.2, EZ], 48.0)],
     actors=[elad('elad', EX, EZ, K4, 4)], overlay=ov_padrao(_o4, po=0.6), main='elad', op={})

# ============================================================ d05 "e do nada, uma cidade INTEIRA, novinha." — vira e vê a cidade no horizonte
a0, a1 = a1, WA('é', 11.0)
tI = WA('inteira') - a0
K5 = AT.filled([(0.0, EB(th=160.0, hth=160.0, expr='neutral')), (1.0, dict()), (tI, dict(expr='shock', squash=1.05, head_dy=-6.0)), (a1 - a0, dict(squash=1.0, head_dy=0.0))])
def _o5(im, tq, tf, sh, qd):
    if tq >= tI: stamp(im, 'UMA CIDADE INTEIRA', tq, tI, size=82, col=AZUL, y=330); qd['ov_txt'] = [(60, 230, 1020, 430)]
shot('d05', a0, a1, [(0.0, [EX - 6, 1.7, EZ + 0.6], [EX, 1.5, EZ], 46.0), (1.4, [EX - 7, 2.0, EZ + 0.4], [EX + 60, 12, EZ - 60], 40.0),
                     (a1 - a0, [EX - 8, 2.4, EZ + 0.2], [0, 50, -600], 22.0)],
     actors=[elad('elad', EX, EZ, K5, 5)], overlay=ov_padrao(_o5, po=0.2))

# ============================================================ d06 "É Brasília, e ela tá sendo inaugurada HOJE." — voo sobre o Eixo até a Praça lotada (meme 1 entra por cima)
a0, a1 = a1, M[0]['t1']
tB = WA('brasília') - a0; tH = WA('hoje', 12.0) - a0
def _o6(im, tq, tf, sh, qd):
    if tq >= tB: stamp(im, 'BRASÍLIA', tq, tB, size=150, col=AZUL, y=330, t1=tH)
    if tq >= tH: stamp(im, '21 DE ABRIL DE 1960', tq, tH, size=84, col=VERM)
    qd['ov_txt'] = ([(100, 230, 980, 430)] if tB <= tq < tH else []) + ([(60, 1640, 1020, 1880)] if tq >= tH else [])
shot('d06', a0, a1, [(0.0, [0, 650, 1900], [0, 0, -200], 55.0), (1.4, [0, 300, 600], [0, 0, -500], 55.0), (2.3, [60, 90, -150], [0, 20, -580], 52.0), (a1 - a0, [90, 40, -330], [0, 25, -600], 50.0)],
     overlay=ov_padrao(_o6), mult=True)

# ============================================================ d07 "Até ontem, a capital do Brasil era o Rio de Janeiro." — órbita no Congresso
a0, a1 = a1, WA('essa')
tR = WA('rio') - a0
def _o7(im, tq, tf, sh, qd):
    d = ImageDraw.Draw(im, 'RGBA')
    if tq >= 0.2:
        k = ease((tq - 0.2) / 0.4); d.rounded_rectangle((90, 190, 990, 420), 34, fill=(250, 246, 232, int(235 * k)), outline=(28, 21, 20, int(255 * k)), width=8)
        d.text((540, 250), 'CAPITAL DO BRASIL', font=fnt(48), fill=(60, 50, 50, int(255 * k)), anchor='mm')
        d.text((540, 345), 'RIO' if tq < tR + 0.6 else 'BRASÍLIA', font=fnt(100), fill=VERM + (int(255 * k),) if tq < tR + 0.6 else AZUL + (int(255 * k),), anchor='mm')
        if tq >= tR + 0.6: d.line([(300, 345), (780, 345)], fill=(0, 0, 0, 0), width=1)
    qd['ov_txt'] = [(90, 190, 990, 420)]
shot('d07', a0, a1, [(0.0, [-160, 30, -380], [0, 40, -600], 46.0), (a1 - a0, [-40, 22, -350], [0, 45, -610], 44.0)], overlay=ov_padrao(_o7), mult=True)

# ============================================================ d08 "Essa cidade foi levantada em uns quarenta e um meses." — canteiro de obras, guindaste
OX, OZ = 330.0, 120.0
a0, a1 = a1, WA('menos')
tQ = WA('quarenta') - a0
def _o8(im, tq, tf, sh, qd):
    if tq >= tQ:
        k = ease((tq - tQ) / 0.8); stamp(im, '%d MESES' % int(round(lin(0, 41, k))), tq, tQ, size=130, col=VERM)
        qd['ov_txt'] = [(160, 1640, 920, 1880)]
shot('d08', a0, a1, [(0.0, [OX - 40, 3, OZ + 60], [OX, 15, OZ], 50.0), (a1 - a0, [OX - 70, 22, OZ + 70], [OX + 10, 18, OZ - 10], 54.0)], overlay=ov_padrao(_o8, po=0.25))

# ============================================================ d09 "Menos de QUATRO anos!" — o Elad no canteiro, susto (meme 2 entra por cima)
a0, a1 = a1, M[1]['t1']
tQa = WA('quatro') - a0
K9 = AT.filled([(0.0, EB(th=-30.0, hth=-40.0, expr='neutral', look=(-0.6, -0.4))), (tQa - 0.25, dict(squash=0.95, head_dy=5.0)),
                (tQa, dict(th=0.0, hth=0.0, look=(0.0, 0.0), squash=1.08, head_dy=-8.0, expr='shock', arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (tQa + 0.3, dict(squash=1.0, head_dy=0.0)), (a1 - a0, dict())])
CAND = [('cand1', 'carregador', OX - 12, OZ + 16, 60.0), ('cand2', 'vizinho', OX + 6, OZ + 18, -40.0), ('cand3', 'marinheiro', OX + 14, OZ + 14, -70.0)]
def k_cand(th, sd):
    ks = [(0.0, B.base(th, expr='neutral', look=(0.0, 0.3), arm_fk={'R': (-60.0, 70.0), 'L': (60.0, -70.0)}, hand_shape={'R': 'fist', 'L': 'fist'}))]
    for i in range(12):
        t = i * 0.55 + sd * 0.2
        ks += [(t, dict(squash=0.95, head_dy=5.0, arm_fk={'R': (-70.0, 60.0), 'L': (70.0, -60.0)})), (t + 0.27, dict(squash=1.02, head_dy=-2.0, arm_fk={'R': (-55.0, 80.0), 'L': (55.0, -80.0)}))]
    return AT.filled(ks)
def _o9(im, tq, tf, sh, qd):
    if tq >= tQa: stamp(im, 'MENOS DE 4 ANOS', tq, tQa, size=96, col=VERM); qd['ov_txt'] = [(80, 1640, 1000, 1880)]
shot('d09', a0, a1, [(0.0, [OX - 6, 1.5, OZ + 25.5], [OX - 4, 1.8, OZ + 18], 50.0), (a1 - a0, [OX - 5, 1.4, OZ + 24], [OX - 4, 2.0, OZ + 18], 46.0)],
     actors=[elad('elad', OX - 4, OZ + 20, K9, 9)], overlay=ov_padrao(_o9, po=0.2), main='elad', op={})

# ============================================================ d10 "Lá de cima, ela tem formato de AVIÃO." — bem alto, o avião desenhado por cima do plano
a0, a1 = a1, WA('o', 27.0)
tAv = WA('avião') - a0
ARCO = []
for asa in (-1, 1):
    pts = []
    for i in range(0, 61, 4):
        a = math.radians(i) * asa; pts.append((4200 * math.sin(a), 0.0, 5400 - 4200 * math.cos(a)))
    ARCO.append(pts)
def _o10(im, tq, tf, sh, qd):
    k = ease((tq - tAv + 0.3) / 0.9)
    if k > 0:
        d = ImageDraw.Draw(im, 'RGBA')
        for pts in ARCO:
            P = [sh.proj(qd['f'], *p) for p in pts]; n = max(2, int(len(P) * k)); d.line(P[:n], fill=(255, 214, 40, 235), width=16, joint='curve')
        F = [sh.proj(qd['f'], 0, 0, z) for z in (-700, 0, 1200, 2600)]; n = max(2, int(len(F) * k)); d.line(F[:n], fill=(255, 214, 40, 235), width=16)
        stamp(im, 'AVIÃO', tq, tAv, size=150, col=AZUL); qd['ov_txt'] = [(240, 1640, 840, 1880)]
shot('d10', a0, a1, [(0.0, [-5200, 3800, 2000], [200, 0, 2000], 50.0), (a1 - a0, [-6200, 5200, 2300], [300, 0, 2000], 50.0)], overlay=ov_padrao(_o10), bl=dict(poeira=0.10, mist_ini=6000, mist_prof=20000))

# ============================================================ d11 "O plano é do Lúcio Costa, e os prédios são do Oscar Niemeyer." — trilho ao longo dos ministérios
a0, a1 = a1, WA('o', 30.8)
tL = WA('lúcio') - a0; tO = WA('oscar') - a0
def _o11(im, tq, tf, sh, qd):
    if tq >= tL: lab(im, 'PLANO: LÚCIO COSTA', tq, tL, y=230, size=56)
    if tq >= tO: lab(im, 'PRÉDIOS: OSCAR NIEMEYER', tq, tO, y=320, size=56)
    qd['ov_txt'] = [(60, 170, 1020, 380)]
shot('d11', a0, a1, [(0.0, [-120, 6, 180], [-225, 25, 60], 50.0), (a1 - a0, [-120, 9, -260], [-225, 25, -380], 50.0)], overlay=ov_padrao(_o11), mult=True)

# ============================================================ d12 "O Congresso tá ali, branquinho, com as duas torres e as duas cúpulas." — o Elad pequenininho embaixo do Congresso
a0, a1 = a1, WA('mas')
tT = WA('torres') - a0; tCu = WA('cúpulas') - a0
CX, CZ = -8.0, -430.0
K12 = AT.filled([(0.0, EB(th=-150.0, hth=-150.0, expr='happy')), (0.6, dict()), (1.0, dict(th=-20.0, hth=-10.0, look=(0.0, -0.8))),
                 (tT - 0.3, dict(look=(0.2, -0.9), hth=10.0)), (tT, dict(arm_fk={'R': (-140.0, 10.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'point', 'L': 'relax'})),
                 (tCu, dict(th=20.0, hth=40.0, look=(0.8, -0.3), arm_fk={'R': (-100.0, 5.0), 'L': (10.0, -25.0)})), (a1 - a0, dict())])
def _o12(im, tq, tf, sh, qd):
    if tq >= tT: stamp(im, 'CONGRESSO NACIONAL', tq, tT, size=80, col=AZUL); qd['ov_txt'] = [(60, 1640, 1020, 1880)]
shot('d12', a0, a1, [(0.0, [CX + 2, 1.3, CZ + 7], [CX, 1.4, CZ], 50.0), (1.3, [CX + 4, 2.0, CZ + 10], [CX, 10, CZ - 60], 56.0), (a1 - a0, [CX + 6, 1.2, CZ + 14], [0, 55, -612], 62.0)],
     actors=[elad('elad', CX, CZ, K12, 12)], overlay=ov_padrao(_o12), mult=False, main='elad', op=dict(desde=0.0, max_dist=12.0))

# ============================================================ d13 "Mas tem um detalhe: muita coisa ainda tá vazia." — superquadra vazia
a0, a1 = a1, WA('prédio')
QX, QZ = 4200 * math.sin(math.radians(19.6)) + 230 * math.cos(math.radians(19.6)), 5400 - 4200 * math.cos(math.radians(19.6)) + 230 * math.sin(math.radians(19.6))
def _o13(im, tq, tf, sh, qd):
    if tq >= 1.0: stamp(im, 'VAZIA', tq, 1.0, size=150, col=VERM); qd['ov_txt'] = [(240, 1640, 840, 1880)]
shot('d13', a0, a1, [(0.0, [QX - 160, 30, QZ + 160], [QX, 10, QZ], 52.0), (a1 - a0, [QX - 110, 14, QZ + 120], [QX, 12, QZ], 50.0)], overlay=ov_padrao(_o13, po=0.15))

# ============================================================ d14 "Prédio sem morador, avenida sem carro..." — o Elad sozinho no Eixo vazio
a0, a1 = a1, WA('e', 38.6)
AX, AZ = 135.0, 300.0
K14 = AT.filled([(0.0, EB(th=-60.0, hth=-40.0, expr='sad', look=(-0.6, 0.0))), (0.8, dict(th=60.0, hth=50.0, look=(0.6, 0.0))), (a1 - a0, dict(th=0.0, hth=0.0, look=(0.0, 0.0), shrug=10.0))])
def _o14(im, tq, tf, sh, qd):
    d = ImageDraw.Draw(im, 'RGBA'); BR.tumbleweed(d, lin(1200, -150, tq / (a1 - a0)), 1500 - abs(math.sin(tq * 5)) * 60, 60, tq)
shot('d14', a0, a1, [(0.0, [AX + 2, 2.5, AZ + 12], [AX, 1.4, AZ - 30], 52.0), (a1 - a0, [AX + 1, 3.5, AZ + 16], [AX, 1.4, AZ - 60], 54.0)],
     actors=[elad('elad', AX, AZ, K14, 14)], overlay=ov_padrao(_o14, po=0.25), hide=['carros'], main='elad', op={})

# ============================================================ d15 "e muita, MUITA poeira." — redemoinho de poeira engole o Elad (meme 3 entra por cima)
a0, a1 = a1, M[2]['t1']
tMu = WA('muita', 39.5) - a0
K15 = AT.filled([(0.0, EB(th=0.0, hth=0.0, expr='neutral')), (tMu, dict(expr='sad', squash=0.95, head_dy=6.0, arm_fk={'R': (15.0, 150.0), 'L': (-25.0, -110.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, blink=0.6)),
                 (tMu + 0.2, dict(squash=1.0, head_dy=0.0)), (a1 - a0, dict())])
def _o15(im, tq, tf, sh, qd):
    return poeira(im, tq, min(1.6, 0.3 + max(0.0, tq - tMu + 0.5) * 1.4), seed=7)
shot('d15', a0, a1, [(0.0, [AX + 0.5, 1.5, AZ + 4.0], [AX, 1.4, AZ], 46.0), (a1 - a0, [AX - 0.5, 1.6, AZ + 3.0], [AX, 1.4, AZ], 42.0)],
     actors=[elad('elad', AX, AZ, K15, 15)], overlay=ov_padrao(_o15), hide=['carros'], main='elad', op=dict(mao=1.8))

# ============================================================ d16 "Quem ergueu tudo isso foram os candangos:" — os candangos trabalhando
a0, a1 = a1, WA('dezenas')
tCa = WA('candangos') - a0
CAND2 = [('c1', 'carregador', OX - 2.6, OZ + 14, 70.0), ('c2', 'vizinho', OX - 0.9, OZ + 15.5, 20.0), ('c3', 'marinheiro', OX + 0.9, OZ + 15, -30.0), ('c4', 'vovo2', OX + 2.6, OZ + 14, -70.0)]
def _o16(im, tq, tf, sh, qd):
    if tq >= tCa: stamp(im, 'CANDANGOS', tq, tCa, size=140, col=VERM); qd['ov_txt'] = [(200, 1640, 880, 1880)]
shot('d16', a0, a1, [(0.0, [OX + 2.5, 1.7, OZ + 24], [OX, 1.5, OZ + 14], 50.0), (a1 - a0, [OX - 2.0, 1.9, OZ + 24.5], [OX, 1.6, OZ + 14], 50.0)],
     actors=[B.gente(n, s, x, z, k_cand(th, i)) for i, (n, s, x, z, th) in enumerate(CAND2)], overlay=ov_padrao(_o16, po=0.2))

# ============================================================ d17 "dezenas de milhares de trabalhadores que vieram do Brasil inteiro." — voo sobre o canteiro e a Esplanada
a0, a1 = a1, WA('e', 48.6)
def _o17(im, tq, tf, sh, qd):
    if tq >= 0.3: stamp(im, 'DEZENAS DE MILHARES', tq, 0.3, size=82, col=AZUL); qd['ov_txt'] = [(60, 1640, 1020, 1880)]
shot('d17', a0, a1, [(0.0, [OX + 60, 40, OZ + 120], [OX, 5, OZ], 55.0), (a1 - a0, [OX + 200, 160, OZ + 260], [0, 10, -300], 56.0)], overlay=ov_padrao(_o17), mult=True)

# ============================================================ d18 "E o presidente JK prometeu cinquenta anos em cinco." — a Praça lotada (meme 4 entra por cima)
a0, a1 = a1, M[3]['t1']
tC5 = WA('cinquenta', 49.0) - a0
def _o18(im, tq, tf, sh, qd):
    if tq >= tC5: stamp(im, '50 ANOS EM 5', tq, tC5, size=130, col=VERDE); qd['ov_txt'] = [(120, 1640, 960, 1880)]
shot('d18', a0, a1, [(0.0, [-90, 12, -420], [0, 10, -600], 50.0), (a1 - a0, [90, 18, -420], [0, 12, -600], 50.0)], overlay=ov_padrao(_o18), mult=True)

# ============================================================ d19 "Cê teria coragem de morar aqui em 1960? Comenta MORARIA." — o Elad na Esplanada, câmera dá a volta nele
a0, a1 = a1, WA('porque')
PX, PZ = 0.0, -100.0
tCm = WA('comenta') - a0
K19 = AT.filled([(0.0, EB(th=10.0, hth=0.0, expr='happy', look=(0.0, 0.0))), (0.6, dict(arm_fk={'R': (-90.0, 5.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'open', 'L': 'relax'})),
                 (1.6, dict(arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
                 (tCm, dict(shrug=12.0, arm_fk={'R': (-25.0, -65.0), 'L': (25.0, 65.0)}, hand_shape={'R': 'open', 'L': 'open'}, htilt=8.0)), (a1 - a0, dict())])
def _o19(im, tq, tf, sh, qd):
    if tq >= tCm - 0.05: stamp(im, 'COMENTA: MORARIA', tq, tCm - 0.05, size=96, col=VERDE); qd['ov_txt'] = [(60, 1630, 1020, 1880)]
def _cam19():
    ks = []
    for i in range(6):
        a = math.radians(-50 + i * 20); t = (a1 - a0) * i / 5
        ks.append((t, [PX + 4.2 * math.sin(a), 1.5 + 0.1 * i, PZ + 4.2 * math.cos(a)], [PX, 1.4, PZ], 46.0))
    return ks
shot('d19', a0, a1, _cam19(), actors=[elad('elad', PX, PZ, K19, 19)], overlay=ov_padrao(_o19), mult=True, main='elad', op=dict(mao=0.6), bl=dict(sol_alt=14))

# ============================================================ d20 "Porque se você acordasse no Brasil de 1960..." — sobe até a cidade inteira e anoitece (emenda no começo)
a0, a1 = a1, B.TOTAL
K20 = AT.filled([(0.0, EB(th=10.0, hth=0.0, expr='happy')), (1.0, dict(arm_fk={'R': (-160.0, 20.0), 'L': (160.0, -20.0)}, hand_shape={'R': 'open', 'L': 'open'}, blink=0.5)), (a1 - a0, dict(blink=1.0))])
def _o20(im, tq, tf, sh, qd):
    k = ease((tq - (a1 - a0 - 0.8)) / 0.8)
    if k > 0: im = Image.blend(im, Image.new('RGB', im.size, (10, 12, 26)), 0.8 * k)
    return im
shot('d20', a0, a1, [(0.0, [PX + 3, 1.6, PZ + 4], [PX, 1.4, PZ], 46.0), (1.2, [PX + 20, 25, PZ + 60], [PX, 5, PZ - 100], 52.0), (a1 - a0, [PX + 200, 700, PZ + 1600], [0, 0, -400], 58.0)],
     actors=[elad('elad', PX, PZ, K20, 20)], overlay=ov_padrao(_o20), mult=True, bl=dict(sol_alt=10))

ORDEM = ['d%02d' % i for i in range(1, 21)]
