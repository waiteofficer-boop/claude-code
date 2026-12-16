"""E SE VOCÊ ACORDASSE NO BRASIL DE 1926? Planos sobre a narração (vo_1926/palavras_final.json, com as pausas dos memes).
Cenários (br1926_cen.html): 0 quarto hoje (noite) | 1 quarto 1926 | 2 armazém | 3 rua de 1926 (bonde, cartaz da eleição) | 4 pharmacia.
Regra de apontar (09/12): antecipação, olhos/cabeça, tronco/quadril, pé, braço por último com overshoot; volta pro interlocutor com overshoot."""
import math
import bn_base as B
from bn_base import BR
import plano_gen as PGN
import atua as AT
import luz as LZ
from PIL import Image, ImageDraw

G = PGN.G
W = B.W
ease = PGN.ease
camk, stamp, lab, elad, lin, fnt = BR.camk, BR.stamp, BR.lab, BR.elad, BR.lin, BR.fnt
M = B.MEMES_T
SH = {}
SEPIA = None


def antigo(im, k=0.28):
    """1926: um toque de foto antiga por cima (quente, levemente desbotado)"""
    import numpy as np
    a = np.asarray(im, np.float32)
    g = a @ np.array([0.30, 0.59, 0.11], np.float32)
    s = np.stack([g * 1.06 + 14, g * 0.97 + 6, g * 0.82], -1)
    return Image.fromarray(np.uint8(np.clip(a * (1 - k) + s * k, 0, 255)))


# ============================================================ b01 "E se você dormisse hoje..." (0-1,45): o mesmo quarto de 2026 do episódio anterior
T0a, T1a = 0.0, 1.45
SH['b01'] = PGN.Shot('b01', 0, T0a, T1a, camk([(0.0, [0.1, 1.45, 2.4], [-1.05, 0.85, -1.5], 50.0), (T1a, [0.0, 1.35, 2.0], [-1.1, 0.85, -1.5], 50.0)]),
                     actors=[elad('elad', -0.55, -1.45, BR.KA, 1, YW=-0.12, ang=lambda tl: 90.0, pivo=(540.0, G - 330.0), no_foot=True)], overlay=BR.s01_over)
SH['b01'].luz = dict(LZ.NOITE, sol=(0.8, -0.5))

# ============================================================ b02 "...e acordasse no Brasil de MIL NOVECENTOS E VINTE E SEIS?" (1,45-4,62): quarto de 1926
T0b, T1b = 1.45, 4.62
tC = W('mil') - T0b
KB = AT.filled([
    (0.00, B.elad_base(th=20.0, hth=14.0, expr='happy', blink=1.0, squash=0.92, head_dy=10.0, arm_fk={'R': (20.0, 60.0), 'L': (20.0, 60.0)})),
    (0.12, dict(blink=0.0, squash=1.12, head_dy=-14.0, expr='shock', pop=0.9, spike=1.0, brow_up=1.0, arm_fk={'R': (-60.0, -35.0), 'L': (60.0, 35.0)}, hand_shape={'R': 'open', 'L': 'open'})),
    (0.24, dict(squash=0.96, head_dy=4.0, pop=0.6)), (0.36, dict(squash=1.02, head_dy=-2.0, pop=0.4, spike=0.6)),
    (tC - 0.40, dict(squash=1.0, head_dy=0.0, pop=0.2, spike=0.3, look=(0.0, 0.0))),
    (tC - 0.25, dict(squash=0.97, head_dy=3.0)),                                                                 # antecipa
    (tC - 0.12, dict(look=(0.9, -0.3), hth=60.0)),                                                              # olhos e cabeça
    (tC + 0.05, dict(th=55.0, squash=1.0, head_dy=0.0, expr='shock', mouth='O', jaw=0.4)),                       # tronco e quadril
    (tC + 0.35, dict(arm_fk={'R': (-150.0, 30.0), 'L': (60.0, 35.0)}, hand_shape={'R': 'point', 'L': 'open'})),  # braço
    (tC + 0.45, dict(arm_fk={'R': (-158.0, 24.0), 'L': (60.0, 35.0)})),                                         # passa do ponto
    (tC + 0.55, dict(arm_fk={'R': (-150.0, 30.0), 'L': (60.0, 35.0)})),
    (T1b - T0b, dict())])


def b02_over(im, tq, tf, shot, qd):
    im = antigo(im)
    stamp(im, '1926', tq, tC + 0.6, size=170, col=(140, 40, 30))
    qd['ov_txt'] = [(240, 1640, 840, 1880)] if tq >= tC + 0.6 else []
    return im


SH['b02'] = PGN.Shot('b02', 1, T0b, T1b, camk([(0.0, [0.10, 1.30, 3.0], [-0.05, 1.05, -1.0], 46.0), (tC - 0.1, [0.10, 1.30, 2.9], [-0.05, 1.05, -1.0], 46.0),
                                               (tC + 0.35, [0.75, 1.45, 3.3], [0.85, 1.35, -1.5], 50.0), (T1b - T0b, [0.75, 1.45, 3.2], [0.85, 1.35, -1.5], 50.0)]),
                     main='elad', actors=[elad('elad', -0.05, -0.55, KB, 2)], overlay=b02_over)
SH['b02'].luz = LZ.INTERIOR

# ============================================================ b03 "Primeira coisa: cadê seu celular? Nem TV existia. Só rádio... e olhe lá." (4,62-8,75)
T0c, T1c = 4.62, W('aí')
tCel = W('cadê') - T0c
tTV = W('tv') - T0c
tRad = W('rádio') - T0c
KC = AT.filled([
    (0.0, B.elad_base(th=20.0, hth=10.0, expr='neutral', look=(0.0, 0.4))),
    (tCel - 0.2, dict(look=(0.0, 0.9), head_dy=8.0, arm_fk={'R': (-25.0, 60.0), 'L': (25.0, -60.0)}, hand_shape={'R': 'open', 'L': 'open'})),     # apalpa os bolsos
    (tCel + 0.15, dict(arm_fk={'R': (-35.0, 50.0), 'L': (35.0, -50.0)})), (tCel + 0.35, dict(arm_fk={'R': (-25.0, 60.0), 'L': (25.0, -60.0)})),
    (tCel + 0.6, dict(look=(0.0, 0.0), head_dy=0.0, expr='shock', shrug=14.0, arm_fk={'R': (-75.0, 40.0), 'L': (75.0, -40.0)})),
    (tTV + 0.3, dict(shrug=6.0)),
    (tRad - 0.35, dict(squash=0.97)), (tRad - 0.25, dict(look=(-0.9, 0.0), hth=-50.0)), (tRad - 0.05, dict(th=-50.0, squash=1.0, expr='happy')),     # vira pro rádio (corpo todo)
    (tRad + 0.25, dict(arm_fk={'R': (6.0, -14.0), 'L': (95.0, 0.0)}, hand_shape={'R': 'relax', 'L': 'point'})),
    (tRad + 0.35, dict(arm_fk={'R': (6.0, -14.0), 'L': (102.0, -4.0)})), (tRad + 0.45, dict(arm_fk={'R': (6.0, -14.0), 'L': (95.0, 0.0)})),
    (T1c - T0c - 0.35, dict(th=-40.0)), (T1c - T0c - 0.15, dict(th=25.0, hth=30.0, look=(0.2, 0.0))), (T1c - T0c, dict(th=20.0, hth=15.0))])          # volta com overshoot


def b03_over(im, tq, tf, shot, qd):
    im = antigo(im)
    d = ImageDraw.Draw(im, 'RGBA')
    if tCel - 0.1 <= tq < tTV:
        PGN.comic(im, '?!', 760, 420, 150, tq - tCel + 0.1)
    if tq >= tTV:
        stamp(im, 'TV? SÓ EM 1950', tq, tTV, size=110, col=(140, 40, 30))
    if tq >= tRad + 0.1:                                                     # notas saindo do rádio (chiado de rádio AM)
        rx, ry = shot.proj(qd['f'], -2.0, 1.2, -1.9)
        for j in range(4):
            k = ((tq * 0.9) + j / 4) % 1.0
            d.text((rx + 60 * k + 20 * math.sin(k * 9), ry - 40 - 220 * k), '♪', font=fnt(int(50 + 30 * k)), fill=(60, 40, 30, int(255 * (1 - k))))
    qd['ov_txt'] = ([(140, 1640, 940, 1880)] if tq >= tTV else [])
    return im


SH['b03'] = PGN.Shot('b03', 1, T0c, T1c, camk([(0.0, [0.2, 1.35, 3.0], [0.0, 1.05, -1.0], 46.0), (tRad - 0.3, [0.1, 1.35, 3.1], [-0.2, 1.05, -1.0], 46.0),
                                               (tRad + 0.25, [-0.55, 1.4, 3.6], [-0.95, 1.05, -1.4], 52.0), (T1c - T0c, [-0.55, 1.4, 3.5], [-0.95, 1.05, -1.4], 52.0)]),
                     main='elad', actors=[elad('elad', 0.0, -0.45, KC, 3)], overlay=b03_over)
SH['b03'].luz = LZ.INTERIOR

# ============================================================ b04 "Aí você vai comprar uma Coca. NÃO TEM. ... quinze anos depois." (8,75-15,50): armazém (o meme 1 entra por cima)
T0d, T1d = W('aí'), M[0]['t1']
tCo = W('coca') - T0d
tNT = W('não') - T0d
KD = AT.filled([(0.0, B.elad_base(th=60.0, hth=50.0, expr='happy', look=(0.6, 0.0))),
                (tCo - 0.3, dict(arm_fk={'R': (80.0, 20.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'open', 'L': 'relax'}, squash=1.02)),       # pede
                (tNT + 0.1, dict(arm_fk={'R': (6.0, -14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, expr='sad', squash=0.95, head_dy=8.0, brow_up=0.5)),
                (tNT + 0.8, dict(expr='shock', mouth='O', jaw=0.4, squash=1.0, head_dy=0.0)), (T1d - T0d, dict())])
KV = AT.filled([(0.0, B.base(-60.0, expr='happy', look=(-0.6, 0.0), arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
                (tNT - 0.1, dict(expr='neutral')), (tNT + 0.05, dict(htilt=-12.0, expr='sad')), (tNT + 0.2, dict(htilt=12.0)), (tNT + 0.35, dict(htilt=-12.0)), (tNT + 0.5, dict(htilt=8.0)),
                (tNT + 0.65, dict(htilt=0.0)), (T1d - T0d, dict())])


def b04_over(im, tq, tf, shot, qd):
    im = antigo(im)
    t = tq + T0d
    if t >= W('coca-cola') - 0.05 if False else tq >= W('quinze') - T0d - 0.1:
        stamp(im, 'COCA? SÓ EM 1942', tq, W('quinze') - T0d - 0.1, size=105, col=(140, 40, 30))
    qd['ov_txt'] = ([(120, 1640, 960, 1880)] if tq >= W('quinze') - T0d - 0.1 else [])
    return im


SH['b04'] = PGN.Shot('b04', 2, T0d, T1d, camk([(0.0, [0.4, 1.55, 6.2], [0.4, 1.15, -1.0], 52.0), (tNT, [0.4, 1.5, 5.4], [0.42, 1.15, -1.0], 52.0), (T1d - T0d, [0.4, 1.5, 5.2], [0.42, 1.15, -1.0], 52.0)]),
                     main='elad', actors=[elad('elad', -0.55, -0.35, KD, 4), B.gente('vendeiro', 'carregador', 1.35, -0.55, KV)], overlay=b04_over)
SH['b04'].luz = LZ.INTERIOR

# ============================================================ b05 "Copa do Mundo? Também não. A primeira só ia acontecer em 1930." (15,50-19,73): rua, meninos com bola, bonde passando
T0e, T1e = M[0]['t1'], W('e', 6) if False else 19.73
KM1 = AT.filled([(0.0, B.base(70.0, expr='happy', look=(0.6, 0.0), arm_fk={'R': (30.0, 30.0), 'L': (-30.0, -30.0)})), (0.6, dict(squash=0.95, head_dy=6.0)), (0.9, dict(squash=1.05, head_dy=-6.0)),
                 (1.5, dict(squash=1.0, head_dy=0.0)), (4.23, dict())])
KM2 = AT.filled([(0.0, B.base(-70.0, expr='happy', look=(-0.6, 0.0), arm_fk={'R': (-30.0, -30.0), 'L': (30.0, 30.0)})), (1.2, dict(squash=0.95, head_dy=6.0)), (1.5, dict(squash=1.05, head_dy=-6.0)),
                 (2.0, dict(squash=1.0, head_dy=0.0)), (4.23, dict())])
KE5 = AT.filled([(0.0, B.elad_base(th=10.0, hth=0.0, expr='neutral', look=(0.0, 0.0), arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
                 (W('também') - T0e, dict(htilt=-10.0, expr='sad')), (W('também') - T0e + 0.3, dict(htilt=8.0)), (W('também') - T0e + 0.6, dict(htilt=0.0)), (4.23, dict())])


def b05_cam(tl):
    c = camk([(0.0, [0.0, 1.6, 6.8], [0.0, 1.25, -3.0], 52.0), (4.23, [0.0, 1.55, 6.2], [0.0, 1.2, -3.0], 52.0)])(tl)
    c['bonde'] = lin(-16.0, 4.0, tl / 4.23)
    return c


def b05_over(im, tq, tf, shot, qd):
    im = antigo(im)
    d = ImageDraw.Draw(im, 'RGBA')
    k = (tq % 1.2) / 1.2                                                     # bola de couro chutada de um menino pro outro
    x0, x1 = -0.85, 0.85
    bx = lin(x0, x1, k) if int(tq / 1.2) % 2 == 0 else lin(x1, x0, k)
    by = 0.12 + 0.9 * math.sin(math.pi * k)
    sx, sy = shot.proj(qd['f'], bx, by, 0.6)
    d.ellipse((sx - 26, sy - 26, sx + 26, sy + 26), fill=(150, 90, 50, 255), outline=(28, 21, 20, 255), width=5)
    d.line([(sx - 20, sy - 8), (sx + 20, sy + 8)], fill=(28, 21, 20, 255), width=3)
    t = tq + T0e
    if t >= W('primeira', 1) - 0.1:
        stamp(im, '1ª COPA: 1930', tq, W('primeira', 1) - T0e - 0.1, size=120, col=(140, 40, 30))
    qd['ov_txt'] = ([(140, 1640, 940, 1880)] if t >= W('primeira', 1) - 0.1 else [])
    return im


SH['b05'] = PGN.Shot('b05', 3, T0e, T1e, b05_cam, main='elad',
                     actors=[elad('elad', -0.15, -1.6, KE5, 5), B.gente('m1', 'menino1', -1.0, 0.6, KM1), B.gente('m2', 'menino2', 1.0, 0.6, KM2)], overlay=b05_over)
SH['b05'].luz = LZ.PADRAO

# ============================================================ b06 "E se você é mulher... nem VOTAR você podia. Isso só mudou em 32." (19,73-25,76): o cartaz da eleição (o meme 2 entra por cima)
T0f, T1f = 19.73, M[1]['t1']
tVo = W('votar') - T0f
tIs = W('isso') - T0f
# o Elad aponta o cartaz (na parede da esquerda): antecipa, olhos/cabeça, tronco/quadril, pé, braço com overshoot; volta pra câmera com overshoot
KF = AT.filled([(0.0, B.elad_base(th=10.0, hth=0.0, expr='neutral', look=(0.0, 0.0))),
                (tVo - 0.55, dict(squash=0.96, head_dy=4.0, arm_fk={'R': (-4.0, 12.0), 'L': (-20.0, 40.0)})),
                (tVo - 0.42, dict(look=(-1.0, -0.2), hth=-60.0)),
                (tVo - 0.25, dict(th=-65.0, squash=1.0, head_dy=0.0)),
                (tVo - 0.08, dict(arm_fk={'R': (-4.0, 12.0), 'L': (100.0, 4.0)}, hand_shape={'R': 'lado', 'L': 'point'}, expr='shock')),
                (tVo + 0.04, dict(arm_fk={'R': (-4.0, 12.0), 'L': (108.0, -2.0)})), (tVo + 0.16, dict(arm_fk={'R': (-4.0, 12.0), 'L': (100.0, 4.0)})),
                (tIs - 0.2, dict(arm_fk={'R': (-4.0, 12.0), 'L': (100.0, 4.0)})),
                (tIs, dict(look=(0.4, 0.0), hth=20.0, arm_fk={'R': (-4.0, 12.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'lado', 'L': 'relax'})),
                (tIs + 0.15, dict(th=22.0, hth=26.0)), (tIs + 0.3, dict(th=10.0, hth=5.0, look=(0.0, 0.0))), (T1f - T0f, dict())])
KW1 = AT.filled([(0.0, B.base(-40.0, expr='neutral', look=(-0.7, -0.2), arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
                 (tVo, dict(expr='angry', brow_up=0.0, squash=1.04, head_dy=-4.0)), (tVo + 0.3, dict(squash=1.0, head_dy=0.0)), (T1f - T0f, dict())])
KW2 = AT.filled([(0.0, B.base(-20.0, expr='neutral', look=(-0.6, -0.3))), (tVo + 0.1, dict(expr='angry', arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist', 'L': 'fist'})), (T1f - T0f, dict())])


def b06_over(im, tq, tf, shot, qd):
    im = antigo(im)
    if tq >= tIs:
        stamp(im, 'VOTO FEMININO: 1932', tq, tIs, size=78, col=(140, 40, 30))
    qd['ov_txt'] = ([(80, 1640, 1000, 1880)] if tq >= tIs else [])
    return im


SH['b06'] = PGN.Shot('b06', 3, T0f, T1f, camk([(0.0, [-0.7, 1.55, 4.3], [-1.75, 1.3, -1.4], 56.0), (tVo, [-0.75, 1.55, 4.0], [-1.85, 1.35, -1.6], 56.0), (T1f - T0f, [-0.75, 1.5, 3.9], [-1.8, 1.3, -1.5], 56.0)]),
                     main='elad', actors=[elad('elad', -0.95, 0.45, KF, 6), B.gente('dama', 'dama', -2.05, -0.05, KW1), B.gente('touca', 'touca', -1.5, -0.45, KW2)], overlay=b06_over)
SH['b06'].luz = LZ.PADRAO


# ============================================================ b07 "O Brasil inteiro tinha uns 30 e poucos milhões... Menos que o estado de SP hoje." (25,76-30,27): inserto de barras
T0g, T1g = M[1]['t1'], W('pior') - 0.25


def b07_over(im, tq, tf, shot, qd):
    t = tq + T0g
    pap = Image.new('RGB', im.size, (244, 236, 218)); d = ImageDraw.Draw(pap, 'RGBA')
    for y in range(0, 1920, 64):
        d.line([(0, y), (1080, y)], fill=(215, 205, 185, 255), width=2)
    base = 1250
    k1 = ease((t - W('trinta', 2) + 0.2) / 0.5)
    k2 = ease((t - W('menos') + 0.1) / 0.5)
    for x, val, k, cor, a, b in ((300, 31, k1, (140, 40, 30), 'BRASIL', '1926'), (780, 44, k2, (40, 110, 180), 'ESTADO DE SP', 'HOJE')):
        h = 18 * val * k
        if k > 0:
            d.rounded_rectangle((x - 130, base - h, x + 130, base), 18, fill=cor + (255,), outline=(28, 21, 20, 255), width=8)
            d.text((x, base - h - 70), ('%d mi' % int(round(val * k))) if (val == 44 or k < 1) else '30 e poucos', font=fnt(80 if val == 44 or k < 1 else 58), fill=(28, 21, 20), anchor='mm')
        d.text((x, base + 70), a, font=fnt(52), fill=(28, 21, 20), anchor='mm'); d.text((x, base + 140), b, font=fnt(52), fill=(90, 80, 70), anchor='mm')
    d.line([(120, base), (960, base)], fill=(28, 21, 20, 255), width=8)
    qd['ov_txt'] = [(100, 500, 980, 1640)]
    return pap


SH['b07'] = PGN.Shot('b07', 3, T0g, T1g, camk([(0.0, [0, 1.5, 6], [0, 1.2, -4], 46.0), (T1g - T0g, [0, 1.5, 6], [0, 1.2, -4], 46.0)]), overlay=b07_over)

# ============================================================ b08 "E o pior: não existia antibiótico. ... podia te MATAR." (30,02-37,19): pharmacia (o meme 3 entra por cima)
T0h, T1h = T1g, M[2]['t1']
tAn = W('antibiótico') - T0h
tMa = W('matar') - T0h
KH = AT.filled([(0.0, B.elad_base(th=50.0, hth=40.0, expr='sad', look=(0.5, 0.0), arm_fk={'R': (30.0, 110.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),
                (0.6, dict(squash=0.94, head_dy=10.0, htilt=6.0)), (0.75, dict(squash=1.02, head_dy=-4.0, htilt=-4.0)), (0.9, dict(squash=0.95, head_dy=8.0)),   # tosse
                (1.05, dict(squash=1.0, head_dy=0.0, htilt=0.0)), (tAn + 0.2, dict(expr='shock', mouth='O', jaw=0.4, look=(0.6, -0.1))),
                (tMa - 0.1, dict(squash=0.96)), (tMa + 0.05, dict(squash=1.12, head_dy=-12.0, pop=0.9, spike=1.0, arm_fk={'R': (-60.0, -35.0), 'L': (60.0, 35.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (tMa + 0.2, dict(squash=0.98, head_dy=2.0, pop=0.5)), (T1h - T0h, dict())])
KP = AT.filled([(0.0, B.base(-55.0, expr='neutral', look=(-0.6, 0.0))), (tAn - 0.1, dict(expr='sad', shrug=14.0, arm_fk={'R': (-70.0, 60.0), 'L': (70.0, -60.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (tAn + 0.8, dict(shrug=6.0)), (T1h - T0h, dict())])


def b08_over(im, tq, tf, shot, qd):
    im = antigo(im)
    d = ImageDraw.Draw(im, 'RGBA')
    for c0 in (0.6, 0.9):                                                    # tosse (nuvenzinha)
        if c0 <= tq < c0 + 0.3 and 'elad' in qd['actors']:
            hx, hy = PGN.Shot.to_screen(shot, qd['f'], qd['actors']['elad'], qd['actors']['elad']['head'])
            k = (tq - c0) / 0.3
            for j in range(3):
                d.ellipse((hx + 120 + 60 * k + j * 22 - 20, hy + 40 - j * 12 - 20, hx + 120 + 60 * k + j * 22 + 20, hy + 40 - j * 12 + 20), fill=(240, 240, 240, int(220 * (1 - k))))
            PGN.comic(im, 'COF!', int(hx + 230), int(hy - 60), 80, tq - c0)
    if tq >= tAn - 0.05:
        stamp(im, 'SEM ANTIBIÓTICO', tq, tAn - 0.05, size=100, col=(140, 40, 30))
    qd['ov_txt'] = ([(60, 1640, 1020, 1880)] if tq >= tAn - 0.05 else [])
    return im


SH['b08'] = PGN.Shot('b08', 4, T0h, T1h, camk([(0.0, [0.35, 1.55, 6.2], [0.35, 1.15, -1.0], 52.0), (tMa, [0.3, 1.5, 5.3], [0.3, 1.15, -1.0], 52.0), (T1h - T0h, [0.3, 1.5, 5.2], [0.3, 1.15, -1.0], 52.0)]),
                     main='elad', actors=[elad('elad', -0.55, -0.35, KH, 8), B.gente('farmaceutico', 'cartola', 1.25, -0.6, KP)], overlay=b08_over)
SH['b08'].luz = LZ.INTERIOR

# ============================================================ b09 "A expectativa de vida não chegava nem a 45. ... quase na METADE da vida." (37,19-47,06): quarto de 1926 (o meme 4 entra por cima)
T0i, T1i = M[2]['t1'], M[3]['t1']
tVi = W('vinte', 1) - T0i
tMe = W('metade') - T0i
KI = AT.filled([(0.0, B.elad_base(th=15.0, hth=10.0, expr='neutral', look=(0.0, -0.6))),
                (tVi - 0.2, dict(look=(0.0, 0.0), expr='happy', arm_fk={'R': (-150.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'})),     # "você tem 20 anos"
                (tVi + 0.8, dict(arm_fk={'R': (-4.0, 12.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'lado', 'L': 'relax'})),
                (tMe - 0.15, dict(squash=0.94, head_dy=8.0)), (tMe + 0.05, dict(squash=1.12, head_dy=-14.0, expr='shock', pop=0.95, spike=1.0, arm_fk={'R': (-60.0, -35.0), 'L': (60.0, 35.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (tMe + 0.2, dict(squash=0.97, head_dy=3.0, pop=0.6)), (T1i - T0i, dict(squash=1.0, pop=0.3))])


def b09_over(im, tq, tf, shot, qd):
    im = antigo(im)
    t = tq + T0i
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((150, 110, 930, 360), 40, fill=(250, 244, 226, 240), outline=(28, 21, 20, 255), width=8)
    if t < W('ou'):
        d.text((540, 170), 'EXPECTATIVA DE VIDA', font=fnt(46), fill=(60, 50, 50), anchor='mm')
        d.text((540, 275), 'MENOS DE 45', font=fnt(84), fill=(140, 40, 30), anchor='mm')
    else:
        d.text((540, 165), 'SUA VIDA EM 1926', font=fnt(46), fill=(60, 50, 50), anchor='mm')
        k = ease((t - W('metade') + 0.1) / 0.5) if t >= W('metade') - 0.1 else 0.0
        frac = lin(20 / 45 * 0.6, 20 / 45, k) if t >= W('vinte', 1) else 0.0
        d.rounded_rectangle((230, 225, 850, 325), 20, fill=(230, 222, 204, 255), outline=(28, 21, 20, 255), width=6)
        if frac > 0:
            d.rounded_rectangle((236, 231, 236 + int(608 * frac), 319), 16, fill=(200, 60, 40, 255))
        d.line([(540, 210), (540, 340)], fill=(28, 21, 20, 255), width=6)
        if t >= W('metade'):
            stamp(im, 'METADE!', tq, tMe, size=150, col=(140, 40, 30))
    qd['ov_txt'] = [(150, 110, 930, 360)] + ([(200, 1640, 880, 1880)] if t >= W('metade') else [])
    return im


SH['b09'] = PGN.Shot('b09', 1, T0i, T1i, camk([(0.0, [0.3, 1.45, 3.6], [0.0, 1.2, -1.0], 48.0), (tMe, [0.2, 1.4, 3.3], [0.0, 1.15, -1.0], 48.0), (T1i - T0i, [0.2, 1.4, 3.2], [0.0, 1.15, -1.0], 48.0)]),
                     main='elad', actors=[elad('elad', 0.0, -0.4, KI, 9)], overlay=b09_over)
SH['b09'].luz = LZ.INTERIOR

# ============================================================ b10 CTA "Comenta 1926 se você voltaria." (47,06-50,55)
T0j, T1j = M[3]['t1'], B.TOTAL
tVt = W('voltaria') - T0j
KJ = AT.filled([(0.0, B.elad_base(th=10.0, hth=0.0, expr='happy', look=(0.0, 0.0))),
                (0.35, dict(arm_fk={'R': (6.0, -14.0), 'L': (-95.0, 0.0)}, hand_shape={'R': 'relax', 'L': 'point'})),
                (tVt, dict(shrug=14.0, arm_fk={'R': (-70.0, 60.0), 'L': (70.0, -60.0)}, hand_shape={'R': 'open', 'L': 'open'}, htilt=8.0)), (tVt + 0.4, dict(shrug=6.0, blink=1.0)),
                (tVt + 0.6, dict(blink=0.0)), (T1j - T0j, dict())])


def b10_over(im, tq, tf, shot, qd):
    im = antigo(im)
    stamp(im, 'COMENTA 1926', tq, 0.15, size=120, col=(140, 40, 30))
    qd['ov_txt'] = [(100, 1630, 980, 1880)]
    return im


SH['b10'] = PGN.Shot('b10', 1, T0j, T1j, camk([(0.0, [0.2, 1.3, 2.4], [0.05, 1.1, -1.0], 46.0), (T1j - T0j, [0.15, 1.3, 2.1], [0.05, 1.15, -1.0], 46.0)]),
                     main='elad', actors=[elad('elad', 0.0, -0.4, KJ, 10)], overlay=b10_over)
SH['b10'].luz = LZ.INTERIOR

ORDEM = ['b01', 'b02', 'b03', 'b04', 'b05', 'b06', 'b07', 'b08', 'b09', 'b10']
