"""E SE VOCÊ ACORDASSE NO BRASIL DE 1922? (Rio, 7/9/1922: Exposição do Centenário e a 1ª transmissão de rádio) — 20 planos sobre vo_1922.
Cenário: Blender (rio1922.py). Coordenadas do motor: Y pra cima; mar em z < -400; avenida da Exposição ao longo de X em z = -200
(palácios dos dois lados); alto-falante em (0, -150); Morro do Castelo meio derrubado em (1050, 150), paredão em x ~ 990;
Theatro Municipal em (262, 640) com a fachada virada pra -X; Pão de Açúcar em (-2600, -3400)."""
import math
import numpy as np
import b22_base as B
from b22_base import BR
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
RES = 70


def EB(**k):
    d = dict(arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'relax', 'L': 'relax'})
    d.update(k)
    return B.elad_base(**d)


def WA(word, depois=0.0):
    for w in B.P1.WORDS:
        if ''.join(c for c in w['w'].lower() if c.isalpha()) == word and w['s'] >= depois - 1e-6:
            return w['s']
    raise KeyError(word)


def grade(im, noite=False):
    """cor de cartão-postal antigo: quente, leve sépia, contraste suave"""
    a = np.asarray(im, np.float32)
    if noite:
        a = (a - 128) * 1.06 + 128
        a = a * np.array([1.04, 1.0, 0.96], np.float32)
    else:
        lum = a.mean(axis=2, keepdims=True)
        a = a * 0.88 + lum * 0.12
        a = (a - 128) * 1.04 + 128
        a = a * np.array([1.05, 1.0, 0.90], np.float32)
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def ondas(im, cx, cy, t, n=4, r0=30, vel=260, cor=(255, 214, 40), larg=10):
    """ondas de rádio saindo de um ponto (anéis que crescem e somem)"""
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(n):
        r = r0 + ((t * vel + k * 120) % (n * 120))
        a = int(230 * max(0.0, 1 - r / (n * 120 + r0)))
        d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), outline=cor + (a,), width=larg)


def shot(nome, t0, t1, keys, actors=(), overlay=None, mult=False, hide=(), main=None, page=None, bl=None, op=None, noite=False):
    sh = PGN.Shot(nome, 0, t0, t1, OP.trilho(keys), actors=list(actors), overlay=overlay, main=main, hide=list(hide))
    sh.bl = dict(res=RES, multidao=mult, noite=noite, **(bl or {}))
    if page: sh.page = page
    sh.luz = dict(LZ.NOITE, sol=(0.3, -0.8)) if noite else dict(LZ.PADRAO, sol=(-0.5, -0.75), quente=(1.08, 1.00, 0.88))
    if op is not None and main: sh.operar(main, **op)
    SH[nome] = sh
    return sh


def ov(extra=None, noite=False):
    def f(im, tq, tf, sh, qd):
        im = grade(im, noite)
        r = extra(im, tq, tf, sh, qd) if extra else None
        if isinstance(r, Image.Image): im = r
        qd.setdefault('ov_txt', [])
        return im
    return f


# ============================================================ c01 "E se você dormisse hoje..." (quarto de hoje, noite)
t1 = WA('e', 1.0)
SH['c01'] = PGN.Shot('c01', 0, 0.0, t1, OP.trilho([(0.0, [0.25, 1.5, 2.5], [-1.05, 0.85, -1.5], 50.0), (t1, [0.0, 1.35, 1.9], [-1.1, 0.85, -1.5], 50.0)]),
                     actors=[elad('elad', -0.55, -1.45, BR.KA, 1, YW=-0.12, ang=lambda tl: 90.0, pivo=(540.0, G - 330.0), no_foot=True)], overlay=BR.s01_over)
SH['c01'].page = 'br1950_cen.html'
SH['c01'].luz = dict(LZ.NOITE, sol=(0.8, -0.5))

# ============================================================ c02 "...e acordasse no Brasil de 1922?" — voo sobre a baía até o Rio
a0, a1 = t1, WA('cê')
tM = WA('mil') - a0
def _o2(im, tq, tf, sh, qd):
    if tq >= tM + 0.5: stamp(im, '1922', tq, tM + 0.5, size=190, col=VERM); qd['ov_txt'] = [(240, 1640, 840, 1880)]
shot('c02', a0, a1, [(0.0, [-1500, 1100, -3600], [-200, 0, -300], 50.0), (a1 - a0, [-650, 320, -1400], [0, 20, -200], 52.0)], overlay=ov(_o2), mult=True)

# ============================================================ c03 "Cê abre o olho... e tá no Rio de Janeiro, a capital do Brasil." — acorda na beira-mar
EX, EZ = -300.0, -310.0
a0, a1 = a1, WA('é', 7.5)
tR = WA('rio') - a0
K3 = AT.filled([(0.0, EB(th=-20.0, hth=0.0, expr='happy', blink=1.0, squash=0.93, head_dy=10.0)),
                (0.2, dict(blink=0.0, squash=1.06, head_dy=-8.0, expr='shock', arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (0.5, dict(squash=1.0, head_dy=0.0)), (1.1, dict(expr='neutral', arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
                (1.4, dict(th=-160.0, hth=-150.0)), (tR + 0.2, dict(expr='happy', arm_fk={'R': (-90.0, 5.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'point', 'L': 'relax'})),
                (a1 - a0, dict())])
def _o3(im, tq, tf, sh, qd):
    if tq >= tR: lab(im, 'RIO DE JANEIRO, A CAPITAL', tq, tR, y=240, size=58); qd['ov_txt'] = [(40, 190, 1040, 300)]
shot('c03', a0, a1, [(0.0, [EX + 1.6, 1.4, EZ + 3.6], [EX, 1.3, EZ], 46.0), (1.3, [EX + 2.0, 2.2, EZ + 5.5], [EX, 1.5, EZ], 50.0),
                     (a1 - a0, [EX + 7.2, 3.5, EZ + 9.6], [EX - 60, -3.5, EZ - 80], 56.0)],
     actors=[elad('elad', EX, EZ, K3, 3)], overlay=ov(_o3), main='elad', op=dict(desde=0.0, max_dist=8.0))

# ============================================================ c04 "É sete de setembro, e o país tá fazendo CEM anos de independência." — bandeiras na avenida
a0, a1 = a1, WA('pra')
tS = WA('sete') - a0; tC = WA('cem') - a0
def _o4(im, tq, tf, sh, qd):
    if tq >= tS: lab(im, '7 DE SETEMBRO DE 1922', tq, tS, y=240, size=58)
    if tq >= tC: stamp(im, '100 ANOS', tq, tC, size=160, col=VERDE)
    qd['ov_txt'] = ([(40, 190, 1040, 300)] if tq >= tS else []) + ([(180, 1640, 900, 1880)] if tq >= tC else [])
shot('c04', a0, a1, [(0.0, [-420, 3.5, -186], [-200, 9, -204], 46.0), (a1 - a0, [-300, 5.5, -184], [-80, 10, -204], 48.0)], overlay=ov(_o4))

# ============================================================ c05 "Pra comemorar, montaram uma exposição GIGANTE," — mergulho sobre a Exposição
a0, a1 = a1, WA('com', 14.0)
tG = WA('gigante') - a0
def _o5(im, tq, tf, sh, qd):
    if tq >= tG: stamp(im, 'GIGANTE', tq, tG, size=170, col=AZUL); qd['ov_txt'] = [(200, 1640, 880, 1880)]
shot('c05', a0, a1, [(0.0, [-1000, 420, 450], [0, 0, -220], 52.0), (a1 - a0, [-420, 80, -30], [120, 15, -220], 52.0)], overlay=ov(_o5), mult=True)

# ============================================================ c06 "com palácios do lado do mar." — trilho rente aos palácios, o mar do lado
a0, a1 = a1, WA('e', 15.7)
shot('c06', a0, a1, [(0.0, [-640, 2.5, -320], [-480, 14, -255], 50.0), (a1 - a0, [-585, 2.8, -325], [-410, 15, -252], 50.0)], overlay=ov(), bl=dict(obturador=1.0))   # trilho mais lento: rápido demais estroboscopava as janelas

# ============================================================ c07 "E sabe o que tinha ali antes? Um MORRO inteiro." — o Elad aponta pro morro (meme 1 por cima)
PX, PZ = 700.0, -60.0
a0, a1 = a1, M[0]['t1']
tMo = WA('morro') - a0
K7 = AT.filled([(0.0, EB(th=10.0, hth=0.0, expr='happy', look=(0.0, 0.0))), (0.5, dict(htilt=10.0)),
                (tMo - 0.5, dict(th=60.0, hth=70.0, look=(0.7, -0.2), htilt=0.0)),
                (tMo, dict(arm_fk={'R': (-110.0, 5.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'point', 'L': 'relax'}, expr='shock', squash=1.05, head_dy=-5.0)),
                (tMo + 0.3, dict(squash=1.0, head_dy=0.0)), (a1 - a0, dict())])
def _o7(im, tq, tf, sh, qd):
    if tq >= tMo: stamp(im, 'UM MORRO INTEIRO', tq, tMo, size=96, col=VERM); qd['ov_txt'] = [(60, 1640, 1020, 1880)]
shot('c07', a0, a1, [(0.0, [PX - 1.0, 1.5, PZ - 4.2], [PX, 1.4, PZ], 46.0), (tMo - 0.3, [PX - 2.5, 1.7, PZ - 5.0], [PX, 1.6, PZ], 50.0),
                     (a1 - a0, [PX - 4.0, 2.4, PZ - 7.0], [1000, 30, 130], 56.0)],
     actors=[elad('elad', PX, PZ, K7, 7)], overlay=ov(_o7), main='elad', op=dict(desde=0.0, max_dist=7.0))

# ============================================================ c08 "Derrubaram o Morro do Castelo pra abrir espaço." — o desmonte: trabalhadores, paredão de terra
a0, a1 = a1, WA('aí')
tCa = WA('castelo') - a0
WX, WZ = 978.0, 60.0
def k_pica(th, sd):
    ks = [(0.0, B.base(th, expr='neutral', look=(0.0, 0.3), arm_fk={'R': (-140.0, 20.0), 'L': (140.0, -20.0)}, hand_shape={'R': 'fist', 'L': 'fist'}))]
    for i in range(10):
        t = i * 0.5 + sd * 0.17
        ks += [(t, dict(squash=1.03, head_dy=-3.0, arm_fk={'R': (-150.0, 30.0), 'L': (150.0, -30.0)})),
               (t + 0.25, dict(squash=0.93, head_dy=7.0, arm_fk={'R': (-40.0, 40.0), 'L': (40.0, -40.0)}))]
    return AT.filled(ks)
OPER = [('o1', 'carregador', WX - 2.6, WZ, 80.0), ('o2', 'vizinho', WX, WZ + 2.2, 90.0), ('o3', 'marinheiro', WX - 1.0, WZ + 4.6, 70.0)]
def _o8(im, tq, tf, sh, qd):
    if tq >= tCa: lab(im, 'MORRO DO CASTELO', tq, tCa, y=240, size=62); qd['ov_txt'] = [(120, 190, 960, 300)]
shot('c08', a0, a1, [(0.0, [WX - 150, 55, WZ - 190], [WX + 30, 15, WZ + 40], 52.0), (a1 - a0, [WX - 110, 40, WZ - 140], [WX + 30, 18, WZ + 60], 50.0)],
     actors=[B.gente(n, s, x, z, k_pica(th, i)) for i, (n, s, x, z, th) in enumerate(OPER)], overlay=ov(_o8))

# ============================================================ c09 "Aí, de repente, a multidão para... e fica em volta de um alto-falante." — a praça cheia
AFX, AFZ = 0.0, -150.0
AX_, AZ_ = 0.0, -138.0                            # o Elad no corredor livre, olhando o alto-falante
a0, a1 = a1, WA('altofalante')
K9 = AT.filled([(0.0, EB(th=180.0, hth=180.0, expr='neutral', look=(0.0, -0.4))), (a1 - a0, dict())])
shot('c09', a0, a1, [(0.0, [30, 30, -95], [0, 2, -145], 50.0), (a1 - a0, [12, 12, -118], [0, 4, -145], 50.0)],
     actors=[elad('elad', AX_, AZ_, K9, 9)], overlay=ov(), mult=True)

# ============================================================ c10 "...um alto-falante." — a câmera sobe até a corneta
a0, a1 = a1, WA('dele')
def _o10(im, tq, tf, sh, qd):
    lab(im, 'ALTO-FALANTE', tq, 0.0, y=240, size=66); qd['ov_txt'] = [(200, 190, 880, 300)]
shot('c10', a0, a1, [(0.0, [4, 3, -132], [0, 4, -150], 46.0), (a1 - a0, [3.5, 7.5, -138], [0, 9.6, -150], 40.0)], overlay=ov(_o10), mult=True, bl=dict(ssr=False))   # reflexo do metal da corneta piscava

# ============================================================ c11 "Dele sai a voz do presidente, Epitácio Pessoa..." — a corneta 'falando' (ondas)
a0, a1 = a1, WA('sem')
tEp = WA('epitácio') - a0
def _o11(im, tq, tf, sh, qd):
    x, y = sh.proj(qd['f'], AFX, 9.6, AFZ + 2.2)
    ondas(im, x, y, tq)
    if tq >= tEp: lab(im, 'PRESIDENTE EPITÁCIO PESSOA', tq, tEp, y=240, size=54); qd['ov_txt'] = [(40, 190, 1040, 300)]
shot('c11', a0, a1, [(0.0, [3.0, 10.4, -141], [0, 9.6, -150], 42.0), (a1 - a0, [-2.0, 10.0, -141.5], [0, 9.4, -150], 40.0)], overlay=ov(_o11), mult=True)

# ============================================================ c12 "sem fio NENHUM!" — o Elad de olho arregalado (susto de verdade; meme 2 por cima)
a0, a1 = a1, M[1]['t1']
tNe = WA('nenhum') - a0
K12 = AT.filled([(0.0, EB(th=10.0, hth=0.0, expr='neutral', look=(0.0, -0.6))), (tNe - 0.2, dict(squash=0.95, head_dy=5.0)),
                 (tNe, dict(expr='shock', squash=1.08, head_dy=-8.0, look=(0.0, 0.0), arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                 (tNe + 0.3, dict(squash=1.0, head_dy=0.0)), (a1 - a0, dict())])
def _o12(im, tq, tf, sh, qd):
    if tq >= tNe: stamp(im, 'SEM FIO!', tq, tNe, size=150, col=VERM); qd['ov_txt'] = [(200, 1640, 880, 1880)]
shot('c12', a0, a1, [(0.0, [AX_ + 0.9, 1.4, AZ_ + 4.8], [AX_, 1.3, AZ_], 46.0), (a1 - a0, [AX_ + 0.5, 1.3, AZ_ + 4.3], [AX_, 1.3, AZ_], 46.0)],
     actors=[elad('elad', AX_, AZ_, K12, 12)], overlay=ov(_o12), main='elad', op={})

# ============================================================ c13 "É a primeira transmissão de rádio pública do Brasil." — de cima, as ondas saindo da praça
a0, a1 = a1, WA('só')
tP = WA('primeira') - a0
def _o13(im, tq, tf, sh, qd):
    x, y = sh.proj(qd['f'], AFX, 10, AFZ)
    ondas(im, x, y, tq, n=5, r0=20, vel=320, larg=12)
    if tq >= tP: stamp(im, '1ª TRANSMISSÃO DE RÁDIO', tq, tP, size=70, col=AZUL); qd['ov_txt'] = [(40, 1640, 1040, 1880)]
shot('c13', a0, a1, [(0.0, [-260, 200, 160], [0, 0, -160], 50.0), (a1 - a0, [160, 230, 190], [0, 0, -160], 50.0)], overlay=ov(_o13), mult=True)

# ============================================================ c14 "Só que eram uns oitenta aparelhos pra ouvir," — rádios acendendo nos telhados, contador
a0, a1 = a1, WA('e', 36.0)
tO = WA('oitenta') - a0
_R = np.random.default_rng(80)
RADIOS = [(_R.uniform(-700, 800), 22.0, _R.uniform(150, 1500)) for _ in range(80)]
def _o14(im, tq, tf, sh, qd):
    k = ease((tq - tO + 0.4) / 1.1)
    n = int(round(80 * k))
    d = ImageDraw.Draw(im, 'RGBA')
    for (x, y, z) in RADIOS[:n]:
        px, py = sh.proj(qd['f'], x, y, z)
        if -50 < px < 1130 and -50 < py < 1970:
            d.rounded_rectangle((px - 15, py - 11, px + 15, py + 11), 4, fill=(120, 70, 30, 240), outline=(255, 214, 40, 255), width=3)
            d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(255, 214, 40, 255))
    if tq >= tO: stamp(im, '%d APARELHOS' % max(1, n), tq, tO, size=110, col=VERM); qd['ov_txt'] = [(80, 1640, 1000, 1880)]
shot('c14', a0, a1, [(0.0, [-200, 420, -250], [0, 0, 700], 55.0), (a1 - a0, [-120, 380, -120], [60, 0, 800], 55.0)], overlay=ov(_o14))

# ============================================================ c15 "e o som chegava cheio de chiado." — o Elad força o ouvido (meme 3 por cima)
a0, a1 = a1, M[2]['t1']
tCh = WA('chiado') - a0
K15 = AT.filled([(0.0, EB(th=-20.0, hth=-30.0, expr='neutral', look=(-0.4, -0.5))), (0.5, dict(htilt=-14.0, expr='sad', blink=0.5, look=(-0.6, -0.4))),
                 (tCh, dict(shrug=12.0, arm_fk={'R': (-25.0, -65.0), 'L': (25.0, 65.0)}, hand_shape={'R': 'open', 'L': 'open'}, blink=0.0)), (a1 - a0, dict())])
def _o15(im, tq, tf, sh, qd):
    d = ImageDraw.Draw(im, 'RGBA')
    x0, y0 = 24, 560                               # rabiscos de chiado chegando no ouvido (lado esquerdo, longe do rosto)
    for k in range(5):
        pts = [(x0 + i * 15, y0 + k * 36 + 12 * math.sin(i * 1.9 + tq * 18 + k)) for i in range(18)]
        d.line(pts, fill=(255, 255, 255, 200), width=5)
    if tq >= tCh: stamp(im, 'CHIADO', tq, tCh, size=150, col=VERM); qd['ov_txt'] = [(200, 1640, 880, 1880), (10, 520, 300, 760)]
    else: qd['ov_txt'] = [(10, 520, 300, 760)]
shot('c15', a0, a1, [(0.0, [AX_ - 1.6, 1.7, AZ_ + 3.4], [AX_, 1.6, AZ_], 46.0), (a1 - a0, [AX_ - 1.1, 1.6, AZ_ + 2.8], [AX_, 1.6, AZ_], 42.0)],
     actors=[elad('elad', AX_, AZ_, K15, 15)], overlay=ov(_o15), main='elad', op={}, hide=['palmeiras'])

# ============================================================ c16 "À noite, tocou até ópera, direto do Theatro Municipal." — o Theatro aceso
TX, TZ = 262.0, 640.0
a0, a1 = a1, WA('e', 42.7)
tT = WA('theatro') - a0
def _o16(im, tq, tf, sh, qd):
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(4):                                             # notas musicais subindo
        t = (tq * 0.7 + k * 0.25) % 1.0
        x = 640 + 120 * math.sin(k * 2.1 + tq) ; y = 900 - 500 * t
        d.text((x, y), '♪' if k % 2 else '♫', font=fnt(90), fill=(255, 230, 150, int(255 * (1 - t))), anchor='mm')
    if tq >= tT: lab(im, 'THEATRO MUNICIPAL', tq, tT, y=240, size=62); qd['ov_txt'] = [(120, 190, 960, 300)]
shot('c16', a0, a1, [(0.0, [110, 3.0, 560], [TX, 18, TZ], 52.0), (a1 - a0, [150, 6.0, 612], [TX, 20, TZ], 50.0)], overlay=ov(_o16, noite=True), noite=True, hide=['palmeiras'])

# ============================================================ c17 "E rádio de verdade, todo dia, só ia existir no ano seguinte." — a Exposição acesa (meme 4 por cima)
a0, a1 = a1, M[3]['t1']
tSe = WA('seguinte') - a0
def _o17(im, tq, tf, sh, qd):
    if tq >= tSe: stamp(im, 'RÁDIO DE VERDADE: SÓ EM 1923', tq, tSe, size=64, col=AZUL); qd['ov_txt'] = [(40, 1640, 1040, 1880)]
shot('c17', a0, a1, [(0.0, [-620, 160, 120], [0, 0, -210], 50.0), (a1 - a0, [-300, 70, -40], [150, 10, -210], 50.0)], overlay=ov(_o17, noite=True), mult=True, noite=True)

# ============================================================ c18 "Cê trocaria seu celular por um rádio chiando?" — o Elad na avenida acesa
NX, NZ = -14.0, -212.0            # no vão entre dois palácios: atrás dele o mar e o Pão de Açúcar de noite
a0, a1 = a1, WA('comenta')
K18 = AT.filled([(0.0, EB(th=10.0, hth=0.0, expr='happy', look=(0.0, 0.0))), (0.4, dict(arm_fk={'R': (15.0, 150.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, htilt=8.0)),
                 (1.4, dict(arm_fk={'R': (-25.0, -65.0), 'L': (25.0, 65.0)}, hand_shape={'R': 'open', 'L': 'open'}, shrug=10.0, htilt=-6.0)), (a1 - a0, dict())])
def _cam18():
    ks = []
    for i in range(5):
        a = math.radians(-40 + i * 18); t = (a1 - a0) * i / 4
        ks.append((t, [NX + 4.0 * math.sin(a), 1.6, NZ + 4.0 * math.cos(a)], [NX, 1.4, NZ], 46.0))
    return ks
shot('c18', a0, a1, _cam18(), actors=[elad('elad', NX, NZ, K18, 18)], overlay=ov(noite=True), main='elad', op=dict(mao=0.6), noite=True)

# ============================================================ c19 "Comenta TROCARIA." — CTA
a0, a1 = a1, WA('porque')
K19 = AT.filled([(0.0, EB(th=0.0, hth=0.0, expr='happy', arm_fk={'R': (-160.0, 20.0), 'L': (160.0, -20.0)}, hand_shape={'R': 'open', 'L': 'open'})), (a1 - a0, dict())])
def _o19(im, tq, tf, sh, qd):
    stamp(im, 'COMENTA: TROCARIA', tq, 0.0, size=96, col=VERDE); qd['ov_txt'] = [(60, 1630, 1020, 1880)]
shot('c19', a0, a1, [(0.0, [NX + 0.3, 1.5, NZ + 3.4], [NX, 1.5, NZ], 46.0), (a1 - a0, [NX + 0.2, 1.4, NZ + 3.0], [NX, 1.5, NZ], 44.0)],
     actors=[elad('elad', NX, NZ, K19, 19)], overlay=ov(_o19, noite=True), main='elad', op={}, noite=True)

# ============================================================ c20 "Porque se você acordasse no Brasil de 1922..." — sobe até a baía inteira, de noite (emenda no começo)
a0, a1 = a1, B.TOTAL
K20 = AT.filled([(0.0, EB(th=10.0, hth=0.0, expr='happy')), (0.8, dict(arm_fk={'R': (-90.0, 5.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'open', 'L': 'relax'})), (a1 - a0, dict(blink=1.0))])
def _o20(im, tq, tf, sh, qd):
    k = ease((tq - (a1 - a0 - 0.8)) / 0.8)
    if k > 0: im = Image.blend(im, Image.new('RGB', im.size, (8, 10, 22)), 0.8 * k)
    return im
shot('c20', a0, a1, [(0.0, [NX + 3, 1.6, NZ + 4], [NX, 1.4, NZ], 46.0), (1.0, [NX + 12, 9, NZ + 26], [NX, 1.6, NZ], 50.0), (1.8, [NX + 40, 45, NZ + 90], [NX, 0, NZ - 80], 54.0),
                     (a1 - a0, [400, 650, 1400], [-900, 0, -1600], 58.0)],
     actors=[elad('elad', NX, NZ, K20, 20)], overlay=ov(_o20, noite=True), noite=True)

ORDEM = ['c%02d' % i for i in range(1, 21)]
