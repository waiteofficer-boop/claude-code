"""E SE VOCÊ ACORDASSE NO BRASIL DE 1950? Planos sobre a narração (vo_1950/palavras_final.json, com as pausas dos memes).
Cenários (br1950_cen.html): 0 quarto hoje (noite) | 1 sala de 1950 (rádio, bandeirinhas) | 2 armazém | 3 central telefônica | 4 Maracanã.
Regra de apontar: antecipação, olhos/cabeça, tronco/quadril, pé, braço por último com overshoot; volta pro interlocutor com overshoot.
Regra do 1926 que ficou: câmera sempre andando (movimento >= 2 a cada 2 s)."""
import math
import numpy as np
import bc_base as B
from bc_base import BR
import plano_gen as PGN
import atua as AT
import luz as LZ
from PIL import Image, ImageDraw

G = PGN.G
ease = PGN.ease
camk, stamp, lab, elad, lin, fnt = BR.camk, BR.stamp, BR.lab, BR.elad, BR.lin, BR.fnt
M = B.MEMES_T
SH = {}
VERM = (170, 30, 30)
VERDE = (20, 120, 60)


def EB(**k):
    """pose base do Elad: braços relaxados (cotovelo levemente dobrado, mão perto da coxa; nada de mão virada pra fora)"""
    d = dict(arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'relax', 'L': 'relax'})
    d.update(k)
    return B.elad_base(**d)


def WA(word, depois=0.0):
    """tempo da primeira ocorrência da palavra a partir de 'depois' (s)"""
    for w in B.P1.WORDS:
        if ''.join(c for c in w['w'].lower() if c.isalpha()) == word and w['s'] >= depois - 1e-6:
            return w['s']
    raise KeyError(word)


def antigo(im, k=0.16):
    """1950: foto colorida à mão, levemente desbotada"""
    a = np.asarray(im, np.float32)
    g = a @ np.array([0.30, 0.59, 0.11], np.float32)
    s = np.stack([g * 1.05 + 12, g * 0.98 + 6, g * 0.86], -1)
    return Image.fromarray(np.uint8(np.clip(a * (1 - k) + s * k, 0, 255)))


def cinza(im, k):
    a = np.asarray(im, np.float32)
    g = (a @ np.array([0.30, 0.59, 0.11], np.float32))[..., None] * np.array([0.95, 0.97, 1.02], np.float32)
    return Image.fromarray(np.uint8(np.clip(a * (1 - k) + g * k, 0, 255)))


def confete(im, t, seed=3, n=70, fim=None):
    """papel picado caindo (verde, amarelo, branco)"""
    d = ImageDraw.Draw(im, 'RGBA')
    R = np.random.default_rng(seed)
    xs, vs, ph, cs = R.uniform(0, 1080, n), R.uniform(380, 700, n), R.uniform(0, 1, n), R.integers(0, 3, n)
    for x, v, p, c in zip(xs, vs, ph, cs):
        y = (p * 2200 + v * t) % 2200 - 200
        xx = x + 40 * math.sin(t * 3 + p * 9)
        a = 0.5 + 0.5 * math.sin(t * 7 + p * 20)
        col = [(30, 150, 70, 255), (250, 214, 40, 255), (250, 250, 245, 255)][c]
        d.polygon([(xx - 14, y - 8 * a), (xx + 14, y - 8 * a), (xx + 12, y + 8 * a), (xx - 12, y + 8 * a)], fill=col, outline=(40, 30, 20, 255))


def placar(im, gb, gu, t_flip, tq):
    """placar do jogo no alto (o número que acabou de mudar pisca)"""
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((110, 120, 970, 330), 36, fill=(24, 36, 26, 240), outline=(250, 240, 210, 255), width=8)
    d.text((300, 175), 'BRASIL', font=fnt(54), fill=(250, 214, 40), anchor='mm')
    d.text((780, 175), 'URUGUAI', font=fnt(54), fill=(140, 190, 240), anchor='mm')
    pis = t_flip is not None and 0 <= tq - t_flip < 0.8 and int((tq - t_flip) / 0.12) % 2 == 0
    for x, g, quem in ((300, gb, 'b'), (780, gu, 'u')):
        col = (255, 255, 255) if not (pis and quem == placar.ult) else (255, 90, 60)
        d.text((x, 268), str(g), font=fnt(96), fill=col, anchor='mm')
    d.text((540, 262), '×', font=fnt(70), fill=(250, 240, 210), anchor='mm')


placar.ult = 'b'


def relogio(im, cx, cy, r, horas):
    """relógio de parede: o ponteiro das horas gira (a espera da telefonista)"""
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 246, 232, 255), outline=(30, 24, 20, 255), width=10)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(cx + math.sin(a) * r * 0.78, cy - math.cos(a) * r * 0.78), (cx + math.sin(a) * r * 0.9, cy - math.cos(a) * r * 0.9)], fill=(30, 24, 20, 255), width=6)
    ah = horas / 12 * 2 * math.pi; am = horas * 2 * math.pi
    d.line([(cx, cy), (cx + math.sin(ah) * r * 0.5, cy - math.cos(ah) * r * 0.5)], fill=(30, 24, 20, 255), width=14)
    d.line([(cx, cy), (cx + math.sin(am) * r * 0.78, cy - math.cos(am) * r * 0.78)], fill=(180, 30, 30, 255), width=8)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(30, 24, 20, 255))


def shake(cam, t0, amp=0.06, dur=0.5):
    """tremida de câmera (gol)"""
    def c(tl):
        r = cam(tl)
        k = tl - t0
        if 0 <= k < dur:
            a = amp * (1 - k / dur)
            r = dict(r, pos=[r['pos'][0] + a * math.sin(k * 61), r['pos'][1] + a * math.sin(k * 47 + 1), r['pos'][2]])
        return r
    return c


# ============================================================ c01 "E se você dormisse hoje..." (0 - 1,34): o quarto de hoje, noite (o Elad dormindo)
T0a, T1a = 0.0, WA('e', 1.0)
SH['c01'] = PGN.Shot('c01', 0, T0a, T1a, camk([(0.0, [0.25, 1.5, 2.5], [-1.05, 0.85, -1.5], 50.0), (T1a, [0.0, 1.35, 1.9], [-1.1, 0.85, -1.5], 50.0)]),
                     actors=[elad('elad', -0.55, -1.45, BR.KA, 1, YW=-0.12, ang=lambda tl: 90.0, pivo=(540.0, G - 330.0), no_foot=True)], overlay=BR.s01_over)
SH['c01'].luz = dict(LZ.NOITE, sol=(0.8, -0.5))

# ============================================================ c02 "...e acordasse no Brasil de MIL NOVECENTOS E CINQUENTA?" (1,34 - 4,44): a sala de 1950
T0b, T1b = T1a, WA('o', 4.0)
tC = WA('mil') - T0b
KB = AT.filled([
    (0.00, EB(th=20.0, hth=14.0, expr='happy', blink=1.0, squash=0.92, head_dy=10.0, arm_fk={'R': (-10.0, 25.0), 'L': (10.0, -25.0)})),
    (0.12, dict(blink=0.0, squash=1.12, head_dy=-14.0, expr='shock', pop=0.9, spike=1.0, brow_up=1.0, arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),
    (0.24, dict(squash=0.96, head_dy=4.0, pop=0.6)), (0.36, dict(squash=1.02, head_dy=-2.0, pop=0.4, spike=0.6)),
    (tC - 0.40, dict(squash=1.0, head_dy=0.0, pop=0.2, spike=0.3, look=(0.0, 0.0))),
    (tC - 0.25, dict(squash=0.97, head_dy=3.0)),                                                                  # antecipa
    (tC - 0.12, dict(look=(-0.9, -0.3), hth=-60.0)),                                                             # olhos e cabeça (a folhinha, à esquerda)
    (tC + 0.05, dict(th=-55.0, squash=1.0, head_dy=0.0, expr='shock', mouth='O', jaw=0.4)),                       # tronco e quadril
    (tC + 0.35, dict(arm_fk={'R': (6.0, -14.0), 'L': (150.0, -30.0)}, hand_shape={'R': 'relax', 'L': 'point'})),  # braço
    (tC + 0.45, dict(arm_fk={'R': (6.0, -14.0), 'L': (158.0, -24.0)})),                                          # passa do ponto
    (tC + 0.55, dict(arm_fk={'R': (6.0, -14.0), 'L': (150.0, -30.0)})),
    (T1b - T0b - 0.3, dict(th=-50.0)), (T1b - T0b, dict(th=-45.0))])


def c02_over(im, tq, tf, shot, qd):
    im = antigo(im)
    stamp(im, '1950', tq, tC + 0.6, size=170, col=VERDE)
    qd['ov_txt'] = [(240, 1640, 840, 1880)] if tq >= tC + 0.6 else []
    return im


SH['c02'] = PGN.Shot('c02', 1, T0b, T1b, camk([(0.0, [0.30, 1.30, 3.0], [0.1, 1.05, -1.0], 46.0), (tC - 0.1, [0.25, 1.32, 2.8], [0.05, 1.05, -1.0], 46.0),
                                               (tC + 0.4, [0.0, 1.45, 3.6], [-0.45, 1.3, -1.6], 54.0), (T1b - T0b, [-0.1, 1.45, 3.5], [-0.5, 1.32, -1.7], 54.0)]),
                     main='elad', actors=[elad('elad', 0.1, -0.5, KB, 2)], overlay=c02_over)
SH['c02'].luz = LZ.INTERIOR

# ============================================================ c03 "O país inteiro só fala de uma coisa: a Copa é AQUI, e o Maracanã acabou de ficar pronto." (4,44 - 9,43)
# Maracanã vazio na véspera: grua que sobe da geral e revela o anel da arquibancada
T0c, T1c = T1b, WA('cê')
tCo = WA('copa') - T0c
tMa = WA('maracanã') - T0c
KC = AT.filled([(0.0, EB(th=-160.0, hth=-160.0, expr='happy', look=(0.0, -0.3))),
                (3.0, dict()), (3.3, dict(th=-20.0, hth=0.0, look=(0.0, 0.0), expr='happy', squash=0.96)),
                (3.5, dict(squash=1.08, head_dy=-10.0, arm_fk={'R': (-160.0, 20.0), 'L': (160.0, -20.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
                (3.7, dict(squash=1.0, head_dy=0.0)), (4.2, dict(arm_fk={'R': (-90.0, 5.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'open', 'L': 'relax'})),
                (T1c - T0c, dict())])


def c03_over(im, tq, tf, shot, qd):
    im = antigo(im)
    if tq >= tCo:
        stamp(im, 'COPA DE 1950: NO BRASIL', tq, tCo, size=62, col=VERDE, y=300)
    if tq >= tMa:
        stamp(im, 'MARACANÃ NOVINHO', tq, tMa, size=80, col=VERM, y=470)
    qd['ov_txt'] = ([(80, 200, 1000, 400)] if tq >= tCo else []) + ([(80, 380, 1000, 560)] if tq >= tMa else [])
    return im


SH['c03'] = PGN.Shot('c03', 4, T0c, T1c, camk([(0.0, [-90.0, 320.0, 460.0], [0.0, 0.0, -40.0], 58.0), (1.3, [-30.0, 120.0, 180.0], [0.0, 0.0, -40.0], 58.0),
                                               (2.2, [0.0, 45.0, 72.0], [0.0, 4.0, -30.0], 56.0), (2.8, [0.0, 12.0, 8.0], [0.0, 2.0, -20.0], 56.0), (3.3, [0.3, 1.6, 4.2], [0.0, 1.5, -2.0], 54.0),
                                               (T1c - T0c, [0.0, 1.55, 3.6], [0.0, 1.5, -2.0], 52.0)]),
                     main='elad', main_t0=3.3, actors=[elad('elad', 0.0, -0.6, KC, 3)], overlay=c03_over)
SH['c03'].luz = LZ.PADRAO

# ============================================================ c04 "Cê quer ver o jogo na TV? Não dá. A 1ª TV só vai ao ar em setembro... É no rádio mesmo." (9,43 - 16,99)
# sala de 1950: o Elad procura a TV; o vovô ouve o rádio de pé (o meme 1 entra por cima)
T0d, T1d = T1c, M[0]['t1']
tTV = WA('tv') - T0d
tNd = WA('não', T0d) - T0d
tPr = WA('primeira') - T0d
tRa = WA('rádio') - T0d
KD = AT.filled([(0.0, EB(th=20.0, hth=10.0, expr='happy', look=(0.3, 0.0))),
                (tTV - 0.3, dict(th=60.0, hth=70.0, look=(0.9, 0.0))), (tTV + 0.3, dict(th=-30.0, hth=-60.0, look=(-0.9, 0.0))),                       # procura a TV pela sala
                (tNd - 0.1, dict(th=10.0, hth=0.0, look=(0.0, 0.0), expr='sad', shrug=14.0, arm_fk={'R': (-25.0, -65.0), 'L': (25.0, 65.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (tNd + 0.5, dict(shrug=6.0)),
                (tRa - 0.45, dict(squash=0.97, head_dy=3.0)), (tRa - 0.32, dict(look=(-1.0, 0.0), hth=-55.0)),                                         # vira pro rádio: olhos/cabeça
                (tRa - 0.15, dict(th=-55.0, squash=1.0, head_dy=0.0, expr='happy')),                                                                 # tronco/quadril
                (tRa + 0.05, dict(arm_fk={'R': (6.0, -14.0), 'L': (98.0, 0.0)}, hand_shape={'R': 'relax', 'L': 'point'})),                           # braço
                (tRa + 0.15, dict(arm_fk={'R': (6.0, -14.0), 'L': (106.0, -5.0)})), (tRa + 0.25, dict(arm_fk={'R': (6.0, -14.0), 'L': (98.0, 0.0)})),
                (T1d - T0d, dict())])
KV = AT.filled([(0.0, B.base(-70.0, expr='happy', look=(-0.8, 0.1), lean=6.0)), (1.5, dict(htilt=6.0)), (2.4, dict(htilt=-4.0)), (3.4, dict(htilt=6.0)),
                (tRa, dict(htilt=0.0, th=30.0, hth=40.0, look=(0.7, 0.0), arm_fk={'R': (-95.0, 0.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'})),  # "é aqui, ó"
                (tRa + 0.8, dict(th=-70.0, hth=-70.0, look=(-0.8, 0.1), arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'})), (T1d - T0d, dict())])


def c04_over(im, tq, tf, shot, qd):
    im = antigo(im)
    d = ImageDraw.Draw(im, 'RGBA')
    if tTV - 0.1 <= tq < tPr:
        PGN.comic(im, 'CADÊ A TV?', 560, 380, 110, tq - tTV + 0.1)
    if tq >= tPr:
        stamp(im, '1ª TV DO BRASIL: SET/1950', tq, tPr, size=58, col=VERM)
    rx, ry = shot.proj(qd['f'], -2.05, 1.1, -1.6)                          # notas saindo do rádio
    for j in range(5):
        k = ((tq * 0.8) + j / 5) % 1.0
        d.text((rx + 70 * k + 25 * math.sin(k * 9 + j), ry - 30 - 260 * k), '♪♫'[j % 2], font=fnt(int(54 + 30 * k)), fill=(40, 30, 20, int(255 * (1 - k))))
    qd['ov_txt'] = ([(60, 1640, 1020, 1880)] if tq >= tPr else []) + ([(260, 260, 860, 500)] if tTV - 0.1 <= tq < tPr else [])
    return im


SH['c04'] = PGN.Shot('c04', 1, T0d, T1d, camk([(0.0, [1.2, 1.45, 3.6], [0.2, 1.1, -1.0], 50.0), (tTV + 0.3, [0.9, 1.45, 3.7], [-0.1, 1.1, -1.0], 50.0),
                                               (tRa - 0.2, [0.4, 1.45, 4.1], [-0.5, 1.1, -1.2], 54.0), (T1d - T0d, [0.1, 1.4, 3.9], [-0.65, 1.05, -1.3], 54.0)]),
                     main='elad', actors=[elad('elad', 0.1, -0.35, KD, 4), B.gente('vovo', 'vovo1', -1.35, -0.95, KV)], overlay=c04_over)
SH['c04'].luz = LZ.INTERIOR

# ============================================================ c05 "Aí cê vai fazer compra. Supermercado? Ainda não chegou. É no armazém... caderneta: o famoso FIADO." (16,99 - 25,10)
T0e, T1e = T1d, M[1]['t1']
tSu = WA('supermercado') - T0e
tAr = WA('armazém') - T0e
tAn = WA('anota') - T0e
tCa = WA('caderneta') - T0e
tFi = WA('fiado') - T0e
KE = AT.filled([(0.0, EB(th=60.0, hth=50.0, expr='happy', look=(0.6, 0.0))),
                (tSu - 0.2, dict(th=20.0, hth=10.0, look=(0.0, -0.1), expr='neutral', arm_fk={'R': (15.0, 150.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),   # mão no queixo
                (tSu + 0.6, dict(htilt=-10.0, expr='sad')), (tAr, dict(htilt=0.0, th=60.0, hth=50.0, look=(0.6, 0.0), expr='happy', arm_fk={'R': (80.0, 20.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'open', 'L': 'relax'})),
                (tAn, dict(arm_fk={'R': (6.0, -14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, look=(0.6, 0.4))),
                (tFi - 0.15, dict(squash=0.95)), (tFi + 0.05, dict(squash=1.08, head_dy=-8.0, expr='happy', mouth='O', arm_fk={'R': (-150.0, 40.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'})),
                (tFi + 0.25, dict(squash=1.0, head_dy=0.0)), (T1e - T0e, dict())])
KVd = AT.filled([(0.0, B.base(-60.0, expr='happy', look=(-0.6, 0.0), arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
                 (tAr, dict(expr='happy', htilt=8.0)),
                 (tAn - 0.1, dict(th=-30.0, hth=-10.0, look=(0.0, 0.7), htilt=0.0, arm_fk={'R': (-60.0, 70.0), 'L': (40.0, -80.0)}, hand_shape={'R': 'fist', 'L': 'open'})),   # escreve na caderneta
                 (tAn + 0.2, dict(arm_fk={'R': (-55.0, 76.0), 'L': (40.0, -80.0)})), (tAn + 0.4, dict(arm_fk={'R': (-65.0, 66.0), 'L': (40.0, -80.0)})),
                 (tAn + 0.6, dict(arm_fk={'R': (-55.0, 76.0), 'L': (40.0, -80.0)})), (tAn + 0.8, dict(arm_fk={'R': (-65.0, 66.0), 'L': (40.0, -80.0)})),
                 (tAn + 1.0, dict(arm_fk={'R': (-55.0, 76.0), 'L': (40.0, -80.0)})),
                 (tFi, dict(th=-60.0, hth=-60.0, look=(-0.6, 0.0), expr='happy', arm_fk={'R': (-150.0, 40.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'}, htilt=-8.0)),   # piscadinha
                 (tFi + 0.3, dict(blink=1.0)), (tFi + 0.45, dict(blink=0.0)), (T1e - T0e, dict())])


def caderneta(im, tq):
    """inserto: a página da caderneta, o vendeiro anotando (letra por letra)"""
    k = ease((tq - tCa + 0.1) / 0.35)
    if k <= 0: return
    d = ImageDraw.Draw(im, 'RGBA')
    x0, y0 = 150, int(lin(1900, 70, k))
    d.rounded_rectangle((x0, y0, x0 + 780, y0 + 560), 24, fill=(250, 246, 228, 255), outline=(30, 24, 20, 255), width=8)
    d.rectangle((x0, y0, x0 + 780, y0 + 90), fill=(40, 70, 140, 255))
    d.text((x0 + 390, y0 + 46), 'CADERNETA · SR. ELAD', font=fnt(42), fill=(250, 240, 210), anchor='mm')
    for i in range(6):
        d.line([(x0 + 30, y0 + 160 + i * 66), (x0 + 750, y0 + 160 + i * 66)], fill=(150, 180, 210, 255), width=3)
    linhas = ['1 kg feijão ....... 4,00', '2 kg arroz ......... 6,50', '1 lata banha ....... 9,00', '1 guaraná .......... 1,50']
    n = int(max(0.0, tq - tCa) / 0.045)
    for i, l in enumerate(linhas):
        s = l[:max(0, n - i * 24)]
        d.text((x0 + 40, y0 + 140 + i * 66), s, font=fnt(38), fill=(30, 40, 110), anchor='ls')
    if tq >= tFi:
        PGN.stamp_text(im, 'FIADO', x0 + 560, y0 + 470, 92, tq - tFi, rot=-10, color=VERM, bg=(250, 244, 226))


def c05_over(im, tq, tf, shot, qd):
    im = antigo(im)
    if tSu <= tq < tAr:
        stamp(im, 'SUPERMERCADO? NÃO TEM', tq, tSu, size=60, col=VERM)
    caderneta(im, tq)
    qd['ov_txt'] = ([(60, 1640, 1020, 1880)] if tSu <= tq < tAr else []) + ([(150, 70, 930, 630)] if tq >= tCa else [])
    return im


SH['c05'] = PGN.Shot('c05', 2, T0e, T1e, camk([(0.0, [0.0, 1.55, 6.6], [0.35, 1.2, -1.0], 52.0), (tSu, [0.1, 1.5, 5.9], [0.35, 1.15, -1.0], 52.0),
                                               (tAn, [0.35, 1.5, 5.2], [0.35, 1.1, -1.0], 50.0), (T1e - T0e, [0.4, 1.45, 4.9], [0.35, 1.1, -1.0], 50.0)]),
                     main='elad', actors=[elad('elad', -0.55, -0.35, KE, 5), B.gente('vendeiro', 'carregador', 1.35, -0.55, KVd)], overlay=c05_over)
SH['c05'].luz = LZ.INTERIOR

# ============================================================ c06 "Quer ligar pra sua mãe em outra cidade? Pede pra telefonista... e espera. Às vezes por HORAS." (25,10 - 31,98)
T0f, T1f = T1e, M[2]['t1']
tTe = WA('telefonista') - T0f
tEs = WA('espera') - T0f
tHo = WA('horas') - T0f
KF = AT.filled([(0.0, EB(th=-40.0, hth=-40.0, expr='happy', look=(-0.6, 0.0), arm_fk={'R': (-100.0, 40.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'})),
                (tTe, dict(arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
                (tEs, dict(th=10.0, hth=40.0, look=(0.6, -0.8), expr='neutral', arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),   # olha o relógio
                (tEs + 0.6, dict(head_dy=4.0)), (tEs + 0.9, dict(head_dy=0.0)), (tEs + 1.2, dict(head_dy=4.0, expr='sad')),
                (tHo - 0.1, dict(squash=0.95, head_dy=6.0)), (tHo + 0.1, dict(squash=1.1, head_dy=-10.0, expr='shock', pop=0.9, spike=1.0, look=(0.0, 0.0), hth=10.0, arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (tHo + 0.3, dict(squash=0.98, head_dy=2.0, pop=0.5)), (T1f - T0f, dict())])
KT = AT.filled([(0.0, B.base(-30.0, expr='neutral', look=(-0.6, -0.4), arm_fk={'R': (-120.0, 50.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),
                (0.5, dict(arm_fk={'R': (-110.0, 30.0), 'L': (6.0, -14.0)})), (1.0, dict(arm_fk={'R': (-130.0, 60.0), 'L': (6.0, -14.0)})),
                (tTe, dict(th=30.0, hth=40.0, look=(0.6, 0.0), expr='happy', arm_fk={'R': (-6.0, 14.0), 'L': (60.0, -100.0)}, hand_shape={'R': 'relax', 'L': 'open'})),   # "um momento..."
                (tEs, dict(th=-30.0, hth=-30.0, look=(-0.6, -0.4), expr='neutral', arm_fk={'R': (-120.0, 50.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),
                (tEs + 0.5, dict(arm_fk={'R': (-110.0, 30.0), 'L': (6.0, -14.0)})), (tEs + 1.0, dict(arm_fk={'R': (-130.0, 60.0), 'L': (6.0, -14.0)})),
                (tEs + 1.5, dict(arm_fk={'R': (-110.0, 30.0), 'L': (6.0, -14.0)})), (T1f - T0f, dict())])


def c06_over(im, tq, tf, shot, qd):
    im = antigo(im)
    h = 2.0 + (0.3 * tq if tq < tEs else 0.3 * tEs + 2.2 * (tq - tEs))      # o relógio dispara na espera
    relogio(im, 830, 330, 150, h)
    if tEs <= tq:
        d = ImageDraw.Draw(im, 'RGBA')
        PGN.comic(im, 'ALÔ?', 250, 420, 90, tq - tEs) if tq < tHo else None
    if tq >= tHo:
        stamp(im, 'HORAS', tq, tHo, size=140, col=VERM)
    qd['ov_txt'] = [(680, 180, 980, 480)] + ([(200, 1640, 880, 1880)] if tq >= tHo else [])
    return im


SH['c06'] = PGN.Shot('c06', 3, T0f, T1f, camk([(0.0, [-0.6, 1.5, 5.6], [-0.35, 1.25, -1.5], 54.0), (tTe, [-0.3, 1.5, 5.5], [-0.2, 1.25, -1.5], 54.0),
                                               (tEs, [0.2, 1.5, 5.0], [0.15, 1.25, -1.5], 52.0), (T1f - T0f, [0.45, 1.45, 4.2], [0.4, 1.2, -1.5], 50.0)]),
                     main='elad', actors=[elad('elad', 0.55, -0.2, KF, 6), B.gente('telefonista', 'irma', -0.9, -1.05, KT)], overlay=c06_over)
SH['c06'].luz = LZ.INTERIOR

# ============================================================ c07 "E aí chega o grande dia. Dezesseis de julho. Quase 200 mil pessoas no Maracanã. O Brasil só precisa de um EMPATE." (31,98 - 37,95)
T0g, T1g = T1f, WA('o', 37.5)
tDe = WA('dezesseis') - T0g
tQu = WA('quase') - T0g
tEm = WA('empate') - T0g
GERAL = [('g1', 'vizinho', -1.15, -1.25, 20.0), ('g2', 'carregador', 1.2, -1.3, -20.0), ('g3', 'menino1', -0.55, -1.9, 10.0), ('g4', 'marinheiro', 0.7, -2.0, -10.0), ('g5', 'vovo2', 1.85, -1.8, -30.0)]


def k_torcedor(th, sd, t_pulo):
    ks = [(0.0, B.base(th, expr='happy', look=(0.0, -0.2), arm_fk={'R': (-150.0, 40.0), 'L': (150.0, -40.0)}, hand_shape={'R': 'open', 'L': 'open'}))]
    for i, tp in enumerate(t_pulo):
        ks += [(tp + sd * 0.07, dict(squash=0.92, head_dy=8.0)), (tp + 0.15 + sd * 0.07, dict(squash=1.1, head_dy=-12.0)), (tp + 0.32 + sd * 0.07, dict(squash=1.0, head_dy=0.0))]
    ks.append((30.0, dict()))
    return AT.filled(ks)


KG = AT.filled([(0.0, EB(th=0.0, hth=0.0, expr='happy', look=(0.0, 0.0), arm_fk={'R': (-150.0, 40.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),
                (tDe, dict(squash=0.95)), (tDe + 0.15, dict(squash=1.08, head_dy=-8.0)), (tDe + 0.3, dict(squash=1.0, head_dy=0.0)),
                (tQu + 0.3, dict(th=-40.0, hth=-70.0, look=(-0.9, -0.4), arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, expr='shock', mouth='O', jaw=0.3)),   # olha a multidão
                (tQu + 1.2, dict(th=40.0, hth=70.0, look=(0.9, -0.4))),
                (tEm - 0.35, dict(th=0.0, hth=0.0, look=(0.0, 0.0), expr='happy', squash=0.97)),
                (tEm, dict(arm_fk={'R': (-150.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'}, squash=1.04)), (tEm + 0.1, dict(arm_fk={'R': (-158.0, 24.0), 'L': (6.0, -14.0)})),
                (tEm + 0.2, dict(arm_fk={'R': (-150.0, 30.0), 'L': (6.0, -14.0)}, squash=1.0)), (T1g - T0g, dict())])


def c07_cam(tl):
    c = camk([(0.0, [120.0, 240.0, 360.0], [0.0, 0.0, -40.0], 58.0), (tDe, [10.0, 45.0, 72.0], [0.0, 4.0, -30.0], 58.0), (tDe + 0.55, [2.0, 12.0, 8.0], [0.0, 2.0, -20.0], 56.0),       # lá do alto: o estádio lotado no meio do Rio; mergulha até a geral
              (tQu + 0.2, [0.0, 1.6, 4.6], [0.0, 1.5, -2.0], 52.0), (tQu + 0.7, [-0.4, 1.7, 4.8], [-4.0, 4.0, -30.0], 56.0),
              (tQu + 1.4, [0.4, 1.7, 4.8], [4.0, 4.0, -30.0], 56.0), (tEm - 0.3, [0.0, 1.6, 4.4], [0.0, 1.45, -2.0], 50.0), (T1g - T0g, [0.0, 1.55, 3.8], [0.0, 1.45, -2.0], 48.0)])(tl)
    c['festa'] = 1.0
    return c


def c07_over(im, tq, tf, shot, qd):
    im = antigo(im)
    if tq >= tDe:
        stamp(im, '16 DE JULHO DE 1950', tq, tDe, size=82, col=VERDE, y=300, t1=tEm)
    if tQu <= tq < tEm:
        k = ease((tq - tQu - 0.2) / 0.9)
        stamp(im, '%d MIL PESSOAS' % int(round(lin(0, 199, k))), tq, tQu, size=96, col=VERM)
    if tq >= tEm:
        stamp(im, 'EMPATE = CAMPEÃO', tq, tEm, size=88, col=VERDE)
    if tq < tDe:
        confete(im, tq, 5, 50)
    qd['ov_txt'] = ([(80, 200, 1000, 400)] if tDe <= tq < tEm else []) + ([(60, 1640, 1020, 1880)] if tq >= tQu else [])
    return im


SH['c07'] = PGN.Shot('c07', 4, T0g, T1g, c07_cam, main='elad', main_t0=tQu + 0.2,
                     actors=[elad('elad', 0.0, -0.6, KG, 7)] + [B.gente(n, s, x, z, k_torcedor(th, i, [tDe, tEm])) for i, (n, s, x, z, th) in enumerate(GERAL)], overlay=c07_over)
SH['c07'].luz = LZ.PADRAO

# ============================================================ c08 "O Brasil sai na frente... e o Uruguai vira. DOIS A UM." (37,95 - 43,88): o placar muda (o meme 4 entra por cima)
T0h, T1h = T1g, M[3]['t1']
tFr = WA('frente') - T0h
tUr = WA('uruguai') - T0h
tDo = WA('dois', 40.0) - T0h
KH = AT.filled([(0.0, EB(th=0.0, hth=0.0, expr='happy', look=(0.0, -0.3))),
                (tFr - 0.2, dict(squash=0.92, head_dy=8.0)), (tFr, dict(squash=1.14, head_dy=-16.0, expr='happy', mouth='O', jaw=0.5, arm_fk={'R': (-150.0, 40.0), 'L': (150.0, -40.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),   # GOL!
                (tFr + 0.2, dict(squash=0.96, head_dy=4.0)), (tFr + 0.4, dict(squash=1.1, head_dy=-12.0)), (tFr + 0.6, dict(squash=1.0, head_dy=0.0)),
                (tUr, dict(expr='sad', mouth='M', jaw=0.0, arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, brow_up=0.6)),
                (tDo - 0.2, dict(squash=0.96)), (tDo, dict(squash=1.06, expr='shock', mouth='O', jaw=0.5, pop=0.9, spike=1.0, arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})),  # mãos na cabeça
                (tDo + 0.3, dict(squash=1.0, pop=0.5)), (T1h - T0h, dict())])


def k_torc2(th, sd):
    return AT.filled([(0.0, B.base(th, expr='happy', look=(0.0, -0.3))),
                      (tFr + sd * 0.06, dict(squash=0.92, head_dy=8.0)), (tFr + 0.15 + sd * 0.06, dict(squash=1.12, head_dy=-14.0, arm_fk={'R': (-150.0, 40.0), 'L': (150.0, -40.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
                      (tFr + 0.35 + sd * 0.06, dict(squash=1.0, head_dy=0.0)),
                      (tUr + sd * 0.05, dict(expr='sad', arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
                      (tDo + sd * 0.05, dict(expr='shock', mouth='O', arm_fk={'R': (-100.0, -70.0), 'L': (100.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'})), (T1h - T0h, dict())])


def c08_cam(tl):
    c = camk([(0.0, [0.0, 1.55, 4.0], [0.0, 1.6, -2.0], 50.0), (tFr, [0.0, 1.5, 4.4], [0.0, 1.8, -4.0], 54.0), (tUr, [0.3, 1.6, 4.2], [0.0, 1.7, -3.0], 52.0),
              (tDo, [0.0, 1.55, 3.3], [0.0, 1.5, -2.0], 46.0), (T1h - T0h, [0.0, 1.5, 3.1], [0.0, 1.5, -2.0], 44.0)])
    c = shake(shake(c, tFr, 0.09, 0.6), tDo, 0.05, 0.5)(tl)
    c['festa'] = 1.6 if tFr <= tl < tUr else (1.0 if tl < tFr else 0.25)
    return c


def c08_over(im, tq, tf, shot, qd):
    im = antigo(im)
    if tq >= tDo:
        im = cinza(im, min(0.7, (tq - tDo) / 0.6 * 0.7))
    if tq < tFr: gb, gu, tfl = 0, 0, None
    elif tq < tUr: gb, gu, tfl = 1, 0, tFr; placar.ult = 'b'
    elif tq < tDo: gb, gu, tfl = 1, 1, tUr; placar.ult = 'u'
    else: gb, gu, tfl = 1, 2, tDo; placar.ult = 'u'
    placar(im, gb, gu, tfl, tq)
    if tFr <= tq < tUr:
        confete(im, tq - tFr, 8, 90)
        PGN.comic(im, 'GOOOL!', 540, 560, 150, tq - tFr)
    if tq >= tDo:
        stamp(im, 'DOIS A UM', tq, tDo, size=130, col=VERM)
    qd['ov_txt'] = [(110, 120, 970, 330)] + ([(140, 440, 940, 680)] if tFr <= tq < tUr else []) + ([(120, 1640, 960, 1880)] if tq >= tDo else [])
    return im


SH['c08'] = PGN.Shot('c08', 4, T0h, T1h, c08_cam, main='elad',
                     actors=[elad('elad', 0.0, -0.6, KH, 8)] + [B.gente(n, s, x, z, k_torc2(th, i)) for i, (n, s, x, z, th) in enumerate(GERAL)], overlay=c08_over)
SH['c08'].luz = LZ.PADRAO

# ============================================================ c09 "O estádio inteiro fica em silêncio. Até hoje chamam isso de Maracanaço." (43,88 - 47,63): silêncio, capim rolando
T0i, T1i = T1h, WA('se', 47.0)
tSi = WA('silêncio') - T0i
tMz = WA('maracanaço') - T0i
KI = AT.filled([(0.0, EB(th=0.0, hth=0.0, expr='sad', look=(0.0, 0.4), head_dy=10.0, squash=0.95, arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)})),
                (tSi - 0.3, dict(htilt=-6.0)), (tSi, dict(arm_fk={'R': (-120.0, -130.0), 'L': (10.0, -25.0)}, hand_shape={'R': 'open', 'L': 'relax'})), (T1i - T0i, dict())])


def k_triste(th, sd):
    return AT.filled([(0.0, B.base(th, expr='sad', look=(0.0, 0.5), head_dy=12.0, squash=0.95)), (1.5 + sd * 0.3, dict(htilt=-8.0 if sd % 2 else 8.0)), (4.0, dict())])


def c09_over(im, tq, tf, shot, qd):
    im = cinza(antigo(im), 0.7)
    placar(im, 1, 2, None, tq)
    d = ImageDraw.Draw(im, 'RGBA')
    x = lin(-150, 1250, tq / (T1i - T0i))
    if tq < 1.3:
        BR.tumbleweed(d, lin(-150, 1250, tq / 1.3), 1450 - abs(math.sin(tq * 5)) * 60, 70, tq)
    if tq >= tSi - 0.1 and tq < tMz:
        PGN.comic(im, '...', 540, 560, 160, tq - tSi + 0.1, col=(240, 240, 240))
    if tq >= tMz:
        stamp(im, 'MARACANAÇO', tq, tMz, size=130, col=VERM)
    qd['ov_txt'] = [(110, 120, 970, 330)] + ([(100, 1640, 980, 1880)] if tq >= tMz else [])
    return im


SH['c09'] = PGN.Shot('c09', 4, T0i, T1i, camk([(0.0, [0.0, 1.6, 4.0], [0.0, 1.5, -2.0], 48.0), (1.2, [0.0, 3.0, 7.0], [0.0, 2.2, -10.0], 54.0), (T1i - T0i, [40.0, 210.0, 300.0], [0.0, 0.0, -40.0], 58.0)]),
                     main='elad', hide=['bandeiras'],
                     actors=[elad('elad', 0.0, -0.6, KI, 9)] + [B.gente(n, s, x, z, k_triste(th, i)) for i, (n, s, x, z, th) in enumerate(GERAL)], overlay=c09_over)
SH['c09'].luz = LZ.PADRAO

# ============================================================ c10 CTA "Se cê soubesse o resultado... cê ia avisar a Seleção? Comenta AVISA. Porque se você acordasse..." (47,63 - fim): sala de 1950
T0j, T1j = T1i, B.TOTAL
tRe = WA('resultado') - T0j
tSe = WA('seleção') - T0j
tCm = WA('comenta') - T0j
tPq = WA('porque') - T0j
KJ = AT.filled([(0.0, EB(th=20.0, hth=10.0, expr='neutral', look=(0.3, 0.0), arm_fk={'R': (15.0, 150.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),   # pensando
                (tRe, dict(htilt=8.0, look=(0.5, -0.5))),
                (tSe - 0.3, dict(squash=0.97, htilt=0.0, look=(0.0, 0.0))), (tSe, dict(th=0.0, hth=0.0, squash=1.03, expr='happy', arm_fk={'R': (-150.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'})),   # aponta pra quem assiste
                (tSe + 0.1, dict(arm_fk={'R': (-158.0, 24.0), 'L': (6.0, -14.0)})), (tSe + 0.2, dict(arm_fk={'R': (-150.0, 30.0), 'L': (6.0, -14.0)}, squash=1.0)),
                (tCm, dict(shrug=14.0, arm_fk={'R': (-25.0, -65.0), 'L': (25.0, 65.0)}, hand_shape={'R': 'open', 'L': 'open'}, htilt=8.0)), (tCm + 0.4, dict(shrug=6.0, blink=1.0)),
                (tCm + 0.55, dict(blink=0.0)),
                (tPq, dict(shrug=0.0, htilt=0.0, arm_fk={'R': (-160.0, 20.0), 'L': (160.0, -20.0)}, hand_shape={'R': 'open', 'L': 'open'}, blink=0.4)),   # bocejo: volta a dormir (loop)
                (tPq + 1.2, dict(blink=1.0, head_dy=8.0, squash=0.95)), (T1j - T0j, dict(blink=1.0))])


def c10_over(im, tq, tf, shot, qd):
    im = antigo(im)
    if tq >= tCm - 0.05:
        stamp(im, 'COMENTA: AVISA', tq, tCm - 0.05, size=110, col=VERDE)
    if tq < tCm - 0.05:
        PGN.comic(im, '?', 820, 430, 170, tq)
    k = ease((tq - (T1j - T0j - 0.5)) / 0.5)
    if k > 0:                                                               # fecha no escuro: emenda no quarto do começo (loop)
        im = Image.blend(im, Image.new('RGB', im.size, (10, 12, 26)), 0.75 * k)
    qd['ov_txt'] = ([(100, 1630, 980, 1880)] if tq >= tCm - 0.05 else [(720, 330, 920, 530)])
    return im


SH['c10'] = PGN.Shot('c10', 1, T0j, T1j, camk([(0.0, [0.9, 1.4, 3.6], [0.1, 1.15, -1.0], 50.0), (tSe, [0.3, 1.35, 3.0], [0.0, 1.15, -1.0], 46.0),
                                               (T1j - T0j, [0.15, 1.3, 2.4], [0.0, 1.15, -1.0], 44.0)]),
                     main='elad', actors=[elad('elad', 0.0, -0.4, KJ, 10)], overlay=c10_over)
SH['c10'].luz = LZ.INTERIOR

ORDEM = ['c01', 'c02', 'c03', 'c04', 'c05', 'c06', 'c07', 'c08', 'c09', 'c10']

# operador de câmera em todo plano com o Elad (segue com atraso de operador, cabeça no terço de cima, câmera na mão)
for _k, _kw in (('c02', {}), ('c04', dict(grupo=['vovo'])), ('c05', dict(grupo=['vendeiro'])), ('c06', dict(grupo=['telefonista'])), ('c10', {}), ('c08', dict(mao=1.6)),
                ('c03', dict(desde=3.3)), ('c07', dict(desde=tQu + 0.3, mao=1.4)), ('c09', dict(max_dist=12.0))):
    SH[_k].operar('elad', **_kw)
