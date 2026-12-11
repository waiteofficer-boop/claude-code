"""E SE VOCÊ ACORDASSE NO BRASIL DE 2100? Planos sobre a narração (vo_2100/palavras_final.json, com as pausas dos memes).
O Elad faz o papel de VOCÊ. Cenários (br2100_cen.html): 0 quarto hoje (noite) | 1 quarto 2100 | 2 rua vazia | 3 praça + banco | 4 praia de Santos."""
import math
import br_base as B
import plano_gen as PGN
import atua as AT
import luz as LZ
from PIL import Image, ImageDraw, ImageFont

G = PGN.G
W = B.W
ease = PGN.ease
SH = {}
M = B.MEMES_T
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def fnt(s): return ImageFont.truetype(FT, s)


def lin(a, b, k): return a + (b - a) * max(0.0, min(1.0, k))
def lerpv(a, b, k): return [lin(x, y, k) for x, y in zip(a, b)]


def camk(keys):
    """câmera por chaves (t, pos, look, fov): viagem com ease entre chaves"""
    def c(tl):
        for (t0, p0, l0, f0), (t1, p1, l1, f1) in zip(keys, keys[1:]):
            if tl < t1:
                k = ease((tl - t0) / (t1 - t0))
                return dict(pos=lerpv(p0, p1, k), look=lerpv(l0, l1, k), fov=lin(f0, f1, k))
        t, p, l, f = keys[-1]
        return dict(pos=p, look=l, fov=f)
    return c


def stamp(im, txt, t, t0, size=120, rot=-5, col=(196, 40, 40), y=1760, t1=None):
    if t >= t0 and (t1 is None or t < t1):
        PGN.stamp_text(im, txt, 540, y, size, t - t0, rot=rot, color=col, bg=(250, 244, 226))


def lab(im, txt, t, t0, x=540, y=200, size=52, t1=None):
    if t >= t0 and (t1 is None or t < t1):
        PGN.label(im, txt, x, y, size, int((t - t0) / 0.04))


def elad(name, XW, ZW, fk, seed, style='elad', **k):
    d = dict(name=name, style=style, XW=XW, ZW=ZW, fk=fk, feet=dict(R=(480.0, G), L=(590.0, G)), seed=seed)
    if style == 'elad_velho':
        d['post'] = B.E21.bengala
    d.update(k); return d


def tumbleweed(d, x, y, r, t):
    """bola de capim seco rolando (rua vazia)"""
    a = t * 6.0
    d.ellipse((x - r, y - r, x + r, y + r), outline=(120, 90, 50, 255), width=6)
    for j in range(7):
        b = a + j * 0.9
        d.arc((x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8), math.degrees(b), math.degrees(b) + 120, fill=(150, 112, 60, 255), width=5)


# ============================================================ s01 "E se você dormisse hoje..." (0-1,40): quarto de 2026, noite
T0a, T1a = 0.0, 1.40
KA = AT.filled([(0.0, B.elad_base(th=90.0, hth=80.0, expr='happy', blink=1.0, arm_fk={'R': (10.0, 30.0), 'L': (10.0, 30.0)})), (1.40, dict(head_dy=2.0))])


def s01_over(im, tq, tf, shot, qd):
    d = ImageDraw.Draw(im, 'RGBA')
    # cobertor por cima do corpo (no 3D: em cima do colchão)
    pts = [shot.proj(qd['f'], x, 0.74, z) for x, z in ((-0.42, -0.78), (0.88, -0.78), (0.88, -2.22), (-0.42, -2.22))]
    d.polygon([tuple(p) for p in pts], fill=(74, 106, 168, 255), outline=(28, 21, 20, 255))
    for j in range(3):
        a = shot.proj(qd['f'], -0.30 + 0.38 * j, 0.745, -0.80); b = shot.proj(qd['f'], -0.20 + 0.38 * j, 0.745, -2.15)
        d.line([a, b], fill=(58, 88, 146, 255), width=6)
    hx, hy = shot.proj(qd['f'], -0.95, 1.15, -1.5)
    for j in range(3):                                           # Z z z
        k = ((tq * 1.2) + j / 3) % 1.0
        f1 = fnt(int(40 + 30 * k))
        d.text((hx + 40 + 70 * k, hy - 90 - 160 * k), 'Z', font=f1, fill=(240, 240, 255, int(255 * (1 - k))), stroke_width=4, stroke_fill=(20, 20, 40, int(255 * (1 - k))))
    lab(im, 'HOJE', tq, 0.15, y=200)
    qd['ov_txt'] = [(380, 150, 700, 260)]
    return im


SH['s01'] = PGN.Shot('s01', 0, T0a, T1a, camk([(0.0, [0.1, 1.45, 2.4], [-1.05, 0.85, -1.5], 50.0), (1.40, [0.0, 1.35, 2.0], [-1.1, 0.85, -1.5], 50.0)]),
                     actors=[elad('elad', -0.55, -1.45, KA, 1, YW=-0.12, ang=lambda tl: 90.0, pivo=(540.0, G - 330.0), no_foot=True)], overlay=s01_over)
SH['s01'].luz = dict(LZ.NOITE, sol=(0.8, -0.5))

# ============================================================ s02 "...e acordasse no Brasil de DOIS MIL E CEM?" (1,40-3,85): quarto de 2100
T0b, T1b = 1.40, 3.85
tC = W('dois') - T0b
KB = AT.filled([
    (0.00, B.elad_base(th=20.0, hth=14.0, expr='happy', blink=1.0, squash=0.92, head_dy=10.0, arm_fk={'R': (20.0, 60.0), 'L': (20.0, 60.0)})),
    (0.12, dict(blink=0.0, squash=1.12, head_dy=-14.0, expr='shock', pop=0.9, spike=1.0, brow_up=1.0, arm_fk={'R': (-60.0, -35.0), 'L': (60.0, 35.0)}, hand_shape={'R': 'open', 'L': 'open'})),
    (0.24, dict(squash=0.96, head_dy=4.0, pop=0.6)), (0.36, dict(squash=1.02, head_dy=-2.0, pop=0.4, spike=0.6)),
    (tC - 0.30, dict(squash=1.0, head_dy=0.0, pop=0.2, spike=0.3, look=(0.0, 0.0))),
    (tC - 0.05, dict(th=60.0, hth=75.0, look=(0.9, -0.3), expr='shock', mouth='O', jaw=0.4)),                  # olha o calendário
    (tC + 0.55, dict(th=30.0, hth=10.0, look=(0.0, 0.0), pop=0.8, arm_fk={'R': (-150.0, 30.0), 'L': (60.0, 35.0)}, hand_shape={'R': 'point', 'L': 'open'})),   # aponta: 2100?!
    (2.45, dict()),
])


def s02_over(im, tq, tf, shot, qd):
    stamp(im, '2100', tq, tC + 0.05, size=170, col=(40, 120, 200))
    qd['ov_txt'] = [(240, 1640, 840, 1880)] if tq >= tC else []
    return im


SH['s02'] = PGN.Shot('s02', 1, T0b, T1b, camk([(0.0, [0.10, 1.30, 3.0], [-0.05, 1.05, -1.0], 46.0), (tC - 0.1, [0.10, 1.30, 2.9], [-0.05, 1.05, -1.0], 46.0),
                                               (tC + 0.25, [0.9, 1.55, 2.2], [1.3, 1.55, -2.4], 46.0), (2.45, [0.9, 1.55, 2.1], [1.3, 1.55, -2.4], 46.0)]),
                     main='elad', actors=[elad('elad', -0.05, -0.55, KB, 2)], overlay=s02_over)
SH['s02'].luz = LZ.PADRAO

# ============================================================ s03 "Primeira coisa estranha: cadê todo mundo?" (3,85-8,28): rua vazia (o meme 1 entra por cima)
T0c, T1c = 3.85, M[0]['t1'] + 0.08
EXC, XWC = B.andar('elad', 20.0, -0.3, dirx=0.25)
tCd = W('cadê') - T0c
KC = AT.filled([
    (0.0, B.elad_base(th=20.0, hth=0.0, expr='neutral', look=(-0.8, 0.0))),
    (tCd - 0.6, dict(hth=-50.0, look=(-1.0, 0.0), brow_up=0.6)), (tCd - 0.1, dict(hth=50.0, look=(1.0, 0.0))),
    (tCd + 0.25, dict(hth=10.0, look=(0.0, 0.0), expr='shock', arm_fk={'R': (-75.0, 40.0), 'L': (75.0, -40.0)}, hand_shape={'R': 'open', 'L': 'open'}, shrug=12.0, squash=0.97)),
    (tCd + 0.9, dict(shrug=6.0, squash=1.0)), (T1c - T0c, dict()),
])


def s03_xw(tl):
    return XWC(min(tl, tCd - 0.7))


def s03_over(im, tq, tf, shot, qd):
    d = ImageDraw.Draw(im, 'RGBA')
    k = (tq - 0.5) / 3.0
    if 0 <= k <= 1:
        gx, gy = shot.proj(qd['f'], lin(4.0, -4.0, k), 0.35, -2.5)
        tumbleweed(d, gx, gy - 30 * abs(math.sin(tq * 5)), 60, tq)
    lab(im, 'ANO 2100', tq, 0.1, y=200)
    qd['ov_txt'] = [(330, 150, 750, 260)]
    return im


SH['s03'] = PGN.Shot('s03', 2, T0c, T1c, camk([(0.0, [0.4, 1.8, 7.5], [0.0, 1.5, -3.0], 46.0), (2.0, [0.1, 1.45, 4.6], [-0.1, 1.15, 0.0], 46.0), (4.43, [0.05, 1.40, 4.3], [-0.1, 1.1, 0.0], 46.0)]),
                     main='elad', actors=[elad('elad', s03_xw, 0.2, KC, 3, extra=lambda tl, e: (EXC(tl, e) if tl < tCd - 0.7 else {}))], overlay=s03_over)
SH['s03'].luz = LZ.PADRAO

# ============================================================ s04 "O Brasil ia ter uns 40 milhões de pessoas a MENOS." (8,28-11,13): rua de cima (grua) + contador
T0d, T1d = T1c, W('é')
KD = AT.filled([(0.0, B.elad_base(th=10.0, hth=0.0, expr='shock', look=(0.0, -0.6), arm_fk={'R': (-20.0, 30.0), 'L': (20.0, -30.0)})), (T1d - T0d, dict())])


def s04_over(im, tq, tf, shot, qd):
    d = ImageDraw.Draw(im, 'RGBA')
    t = tq + T0d
    k = ease((t - W('quarenta')) / (W('menos') - W('quarenta') + 0.3))
    n = int(round(lin(203, 163, k)))
    if t >= W('brasil', 1) - 0.1:
        d.rounded_rectangle((170, 260, 910, 560), 40, fill=(250, 244, 226, 240), outline=(28, 21, 20, 255), width=8)
        d.text((540, 330), 'POPULAÇÃO DO BRASIL', font=fnt(44), fill=(60, 50, 50), anchor='mm')
        d.text((540, 450), '%d mi' % n, font=fnt(150), fill=(200, 40, 40) if k > 0.5 else (40, 40, 40), anchor='mm', stroke_width=4, stroke_fill=(250, 244, 226))
    if t >= W('menos'):
        stamp(im, '-40 MILHÕES', tq, W('menos') - T0d, size=110)
    qd['ov_txt'] = [(170, 260, 910, 560)] + ([(120, 1640, 960, 1880)] if t >= W('menos') else [])
    return im


SH['s04'] = PGN.Shot('s04', 2, T0d, T1d, camk([(0.0, [0.0, 2.2, 6.5], [0.0, 1.0, -2.0], 46.0), (2.85, [0.0, 7.0, 7.2], [0.0, 0.0, -1.2], 46.0)]),
                     actors=[elad('elad', -0.12, 0.2, KD, 4)], overlay=s04_over)
SH['s04'].luz = LZ.PADRAO


# ============================================================ s05 "É como se sumisse uma São Paulo inteira." (11,13-13,15): mapa do Brasil (inserto de papel)
T0e, T1e = W('é'), W('aí')
def mapa_br(d, cx, cy, s, sp_k, t):
    """mapa do Brasil simplificado (silhueta de papel) com o estado de SP que some num POP"""
    BR = [(0.08, 0.18), (0.30, 0.05), (0.52, 0.08), (0.62, 0.0), (0.80, 0.14), (1.0, 0.30), (0.96, 0.44), (0.84, 0.58), (0.70, 0.70),
          (0.62, 0.86), (0.50, 1.0), (0.40, 0.88), (0.44, 0.74), (0.34, 0.62), (0.22, 0.56), (0.10, 0.48), (0.0, 0.34)]
    P = [(cx + (x - 0.5) * s, cy + (y - 0.5) * s * 1.05) for x, y in BR]
    d.polygon(P, fill=(120, 190, 110, 255), outline=(28, 21, 20, 255), width=8)
    SP = [(0.50, 0.70), (0.62, 0.68), (0.66, 0.74), (0.60, 0.80), (0.52, 0.80), (0.47, 0.75)]
    c0 = (sum(x for x, _ in SP) / len(SP), sum(y for _, y in SP) / len(SP))
    if sp_k < 1.0:
        g = 1.0 + 0.25 * math.sin(min(1.0, sp_k * 2) * math.pi) if sp_k > 0 else 1.0
        g *= (1.0 - max(0.0, sp_k - 0.5) * 2)
        Q = [(cx + ((c0[0] + (x - c0[0]) * g) - 0.5) * s, cy + ((c0[1] + (y - c0[1]) * g) - 0.5) * s * 1.05) for x, y in SP]
        if g > 0.02:
            d.polygon(Q, fill=(230, 80, 70, 255), outline=(28, 21, 20, 255), width=6)
    else:
        Q = [(cx + (x - 0.5) * s, cy + (y - 0.5) * s * 1.05) for x, y in SP]
        d.polygon(Q, fill=(244, 238, 226, 255), outline=(28, 21, 20, 255))
        for j in range(8):                                                     # buraco tracejado
            a = j * math.pi / 4 + t
            px, py = cx + (c0[0] - 0.5) * s + math.cos(a) * 0.09 * s, cy + (c0[1] - 0.5) * s * 1.05 + math.sin(a) * 0.06 * s
            d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(28, 21, 20, 255))
    return (cx + (c0[0] - 0.5) * s, cy + (c0[1] - 0.5) * s * 1.05)


def s05_over(im, tq, tf, shot, qd):
    t = tq + T0e
    pap = Image.new('RGB', im.size, (244, 236, 218)); d = ImageDraw.Draw(pap, 'RGBA')
    for y in range(0, 1920, 64):
        d.line([(0, y), (1080, y)], fill=(215, 205, 185, 255), width=2)
    z = 1.0 + 0.06 * ease(tq / 2.0)
    k = (t - W('sumisse') - 0.15) / 0.45
    sx, sy = mapa_br(d, 540, 900, 860 * z, max(0.0, min(1.0, k)) if k > 0 else 0.0, tq)
    if k >= 0.5:
        PGN.comic(pap, 'PUF!', int(sx + 140), int(sy - 120), 120, t - W('sumisse') - 0.35)
    d.text((540, 330), 'SÃO PAULO = 44 MI', font=fnt(64), fill=(200, 40, 40, 255), anchor='mm', stroke_width=6, stroke_fill=(250, 244, 226, 255))
    qd['ov_txt'] = [(120, 280, 960, 390)]
    return pap


SH['s05'] = PGN.Shot('s05', 2, T0e, T1e, camk([(0.0, [0, 1.5, 6], [0, 1.2, -4], 46.0), (2.02, [0, 1.5, 6], [0, 1.2, -4], 46.0)]), overlay=s05_over)

# ============================================================ s06 "Aí você sai na rua... e só vê VOVÔ." (13,15-15,11): praça cheia de idosos
T0f, T1f = W('aí'), M[1]['t1'] + 0.06
EXF, XWF = B.andar('elad', 90.0, -2.6)
tV = W('vovô') - T0f
VOVOS = [('vovo1', 'vovo1', 0.3, -2.1, -20.0), ('vova1', 'vova1', 0.95, -2.3, -35.0), ('vovo2', 'vovo2', 1.6, -2.0, -15.0), ('vova2', 'vova2', 2.2, -2.4, -40.0)]


def k_vovo(th, sd):
    return AT.filled([(0.0, B.base(th, expr='happy', look=(-0.5, 0.0), arm_fk={'R': (10.0, 25.0), 'L': (-10.0, -25.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),
                      (0.8 + sd, dict(head_dy=3.0)), (1.6 + sd, dict(head_dy=0.0)), (tV + 0.05, dict(look=(-1.0, 0.0), brow_up=0.6, expr='happy')), (3.4, dict())])


KF = AT.filled([(0.0, B.elad_base(th=90.0, hth=80.0, expr='neutral')), (1.0, dict()), (1.25, dict(th=40.0, hth=60.0, look=(0.9, 0.0))),
                (tV - 0.1, dict(expr='shock', mouth='O', jaw=0.4, squash=1.05, head_dy=-6.0, brow_up=1.0)), (3.4, dict())])


def s06_over(im, tq, tf, shot, qd):
    stamp(im, 'VOVÔS', tq, tV, size=140, col=(200, 120, 30))
    qd['ov_txt'] = [(200, 1630, 880, 1880)] if tq >= tV else []
    return im


SH['s06'] = PGN.Shot('s06', 3, T0f, T1f, camk([(0.0, [-1.2, 1.5, 5.2], [-1.2, 1.15, -1.0], 46.0), (1.2, [0.55, 1.5, 5.2], [0.6, 1.15, -1.2], 50.0), (3.4, [0.6, 1.45, 5.0], [0.62, 1.15, -1.2], 50.0)]),
                     main='elad', actors=[elad('elad', lambda tl: XWF(min(tl, 1.0)), -0.6, KF, 6, extra=lambda tl, e: (EXF(tl, e) if tl < 1.0 else {}))] +
                     [B.gente(n, st, x, z, k_vovo(th, 0.2 * i)) for i, (n, st, x, z, th) in enumerate(VOVOS)], overlay=s06_over)
SH['s06'].luz = LZ.PADRAO

# ============================================================ s07 "Pra cada criança, 3 idosos. Parquinho vazio." (16,46-19,55)
T0g, T1g = T1f, W('fila') - 0.05
tP = W('parquinho') - T0g
KG = AT.filled([(0.0, B.base(20.0, expr='neutral', look=(0.0, -0.3), arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)})), (tP - 0.3, dict()), (tP + 0.4, dict(expr='sad', look=(-0.6, 0.2))), (3.2, dict())])
TRIO = [('t1', 'vovo1', -0.55, -1.8, 30.0), ('t2', 'vova1', 0.05, -2.1, 10.0), ('t3', 'vovo2', 0.65, -1.8, -30.0)]


def s07_over(im, tq, tf, shot, qd):
    t = tq + T0g
    d = ImageDraw.Draw(im, 'RGBA')
    if W('três') - 0.1 <= t < W('parquinho') - 0.1:
        d.rounded_rectangle((260, 230, 820, 470), 40, fill=(250, 244, 226, 240), outline=(28, 21, 20, 255), width=8)
        d.text((540, 350), '1 : 3', font=fnt(170), fill=(200, 40, 40), anchor='mm')
    if tq >= tP:
        k = (tq - tP) / 1.2
        gx, gy = shot.proj(qd['f'], lin(-2.0, -6.0, k), 0.35, -2.2)
        tumbleweed(d, gx, gy - 25 * abs(math.sin(tq * 5)), 55, tq)
        lab(im, 'PARQUINHO VAZIO', tq, tP, y=200)
    qd['ov_txt'] = [(260, 230, 820, 470)] if W('três') - 0.1 <= t < W('parquinho') - 0.1 else ([(200, 150, 880, 260)] if tq >= tP else [])
    return im


SH['s07'] = PGN.Shot('s07', 3, T0g, T1g, camk([(0.0, [0.05, 1.35, 3.6], [0.05, 1.05, -1.8], 46.0), (tP - 0.1, [0.0, 1.35, 3.5], [0.05, 1.05, -1.8], 46.0),
                                               (tP + 0.35, [-3.2, 1.6, 2.6], [-4.0, 1.0, -2.8], 46.0), (3.2, [-3.3, 1.6, 2.5], [-4.1, 1.0, -2.8], 46.0)]),
                     actors=[B.gente('crianca', 'crianca', 0.05, -1.2, KG, on=lambda tl: tl < tP + 0.4)] +
                     [B.gente(n, st, x, z, k_vovo(th, 0.15 * i), on=lambda tl: tl < tP + 0.4) for i, (n, st, x, z, th) in enumerate(TRIO)], overlay=s07_over)
SH['s07'].luz = LZ.PADRAO

# ============================================================ s08 "Fila do banco lotada." (19,53-22,07): fila na frente do banco (o meme 3 entra por cima)
T0h, T1h = T1g, M[2]['t1'] + 0.09
FILA = [('f%d' % i, ['vovo1', 'vova1', 'vovo2', 'vova2', 'vovo1', 'vova2'][i], 5.6 - 0.62 * i, -4.6 + 0.05 * (i % 2), 90.0) for i in range(6)]
KH = AT.filled([(0.0, B.elad_base(th=90.0, hth=60.0, expr='sad', look=(0.6, 0.0), arm_fk={'R': (-62.0, 84.0), 'L': (62.0, -84.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
                (0.6, dict(squash=0.97, head_dy=4.0)), (1.2, dict(squash=1.0, head_dy=0.0)), (T1h - T0h, dict())])


def s08_over(im, tq, tf, shot, qd):
    lab(im, 'FILA DO BANCO', tq, 0.1, y=200)
    qd['ov_txt'] = [(220, 150, 860, 260)]
    return im


SH['s08'] = PGN.Shot('s08', 3, T0h, T1h, camk([(0.0, [3.3, 1.85, 1.6], [3.5, 1.55, -4.6], 46.0), (2.5, [2.9, 1.8, 1.3], [3.1, 1.5, -4.6], 46.0)]), hide=['bancoA', 'bancoB'],
                     main='elad', actors=[elad('elad', 5.6 - 0.62 * 6, -4.6, KH, 8)] + [B.gente(n, st, x, z, k_vovo(th, 0.1 * i)) for i, (n, st, x, z, th) in enumerate(FILA)], overlay=s08_over)
SH['s08'].luz = LZ.PADRAO

# ============================================================ s09 "Aí você vai pra praia... e o mar subiu MEIO metro." (22,07-24,67): praia, a água chega no pé
T0i, T1i = T1h, M[3]['t1']
tMar0, tMar1 = W('mar') - T0i, W('metro') - T0i
KI = AT.filled([(0.0, B.elad_base(th=10.0, hth=0.0, expr='happy', look=(0.0, 0.0), arm_fk={'R': (-150.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'open', 'L': 'relax'})),
                (tMar0, dict(look=(0.0, 0.8), expr='neutral', arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)})),
                (tMar1, dict(expr='shock', squash=1.08, head_dy=-8.0, pop=0.6, arm_fk={'R': (-75.0, 40.0), 'L': (75.0, -40.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (T1i - T0i, dict(squash=1.0, head_dy=0.0, pop=0.3))])


def s09_cam(tl):
    c = camk([(0.0, [0.0, 1.9, -6.5], [0.0, 1.1, 3.0], 46.0), (T1i - T0i, [0.0, 1.6, -5.3], [0.0, 1.0, 3.0], 46.0)])(tl)
    c['mar'] = 0.5 * ease((tl - tMar0) / (tMar1 - tMar0 + 0.2)) if tl > tMar0 else 0.0
    return c


def s09_over(im, tq, tf, shot, qd):
    t = tq + T0i
    if t >= W('meio') - 0.1:
        stamp(im, '+50 cm', tq, W('meio') - T0i - 0.1, size=140, col=(40, 120, 200))
    qd['ov_txt'] = [(200, 1630, 880, 1880)] if t >= W('meio') - 0.1 else []
    return im


SH['s09'] = PGN.Shot('s09', 4, T0i, T1i, s09_cam, main='elad', actors=[elad('elad', 0.1, -0.35, KI, 9)], overlay=s09_over)
SH['s09'].luz = LZ.PADRAO

# ============================================================ s10 "Em Santos, no pior cenário, até 70 cm. Aquela faixa de areia? Sumiu um pedaço." (26,02-30,99)
T0j, T1j = M[3]['t1'], W('e', 1) if False else 30.99
t70 = W('setenta') - T0j
tSu = W('sumiu') - T0j
EXJ, XWJ = B.andar('elad', -160.0, 1.2, dirx=0)


def s10_cam(tl):
    c = camk([(0.0, [-1.5, 2.2, -7.0], [0.0, 2.2, 6.0], 46.0), (1.2, [-0.5, 1.7, -5.6], [0.0, 1.1, 3.0], 46.0), (4.97, [0.3, 1.6, -5.0], [0.0, 1.0, 3.0], 46.0)])(tl)
    c['mar'] = lin(0.5, 1.0, ease((tl - 0.8) / (t70 + 0.6)))
    return c


KJ = AT.filled([(0.0, B.elad_base(th=10.0, hth=0.0, expr='shock', look=(0.0, 0.6), arm_fk={'R': (-75.0, 40.0), 'L': (75.0, -40.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                (1.0, dict(squash=1.0)), (t70, dict(lean=-6.0, look=(0.0, 1.0), expr='shock', mouth='O', jaw=0.5)),
                (tSu - 0.2, dict(lean=0.0, expr='sad', look=(0.0, 0.3), arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
                (tSu + 0.3, dict(shrug=14.0, arm_fk={'R': (-70.0, 60.0), 'L': (70.0, -60.0)}, hand_shape={'R': 'open', 'L': 'open'})), (4.97, dict(shrug=8.0))])


def s10_xw(tl):
    return lin(0.1, 0.1, 0.0)


def s10_zw(tl):
    return 1.2


def s10_over(im, tq, tf, shot, qd):
    lab(im, 'SANTOS (SP)', tq, 0.2, y=200)
    if tq >= t70 - 0.1:
        stamp(im, 'ATÉ +70 cm', tq, t70 - 0.1, size=130, col=(40, 120, 200), t1=tSu - 0.1)
    if tq >= tSu:
        stamp(im, 'SUMIU!', tq, tSu, size=150)
    qd['ov_txt'] = [(240, 150, 840, 260)] + ([(160, 1630, 920, 1880)] if tq >= t70 - 0.1 else [])
    return im


SH['s10'] = PGN.Shot('s10', 4, T0j, T1j, s10_cam, main='elad', actors=[elad('elad', 0.1, 1.3, KJ, 10)], overlay=s10_over)
SH['s10'].luz = LZ.PADRAO

# ============================================================ s11 "E o mais doido? Se você tem 20 anos hoje... em 2100 você teria 94." (30,99-36,82): quarto de 2100, contador de idade e o Elad envelhece
T0k, T1k = 30.99, M[4]['t1'] + 0.07
tV9 = W('noventa') - T0k
K11 = AT.filled([(0.0, B.elad_base(th=20.0, hth=14.0, expr='happy', look=(0.0, 0.0), arm_fk={'R': (-150.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'})),
                 (1.0, dict(arm_fk={'R': (-6.0, 14.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
                 (tV9 - 0.2, dict(squash=0.95, head_dy=6.0)), (tV9 + 0.1, dict(squash=0.94, lean=10.0, head_dy=12.0, expr='shock', pop=0.7, arm_fk={'R': (30.0, 60.0), 'L': (-30.0, -60.0)})),
                 (T1k - T0k, dict())])


def s11_over(im, tq, tf, shot, qd):
    t = tq + T0k
    d = ImageDraw.Draw(im, 'RGBA')
    if t >= W('vinte') - 0.05:
        k = ease((t - W('noventa') + 0.1) / 0.6) if t >= W('noventa') - 0.1 else 0.0
        n = int(round(lin(20, 94, k)))
        d.rounded_rectangle((300, 230, 780, 500), 40, fill=(250, 244, 226, 240), outline=(28, 21, 20, 255), width=8)
        d.text((540, 300), 'SUA IDADE', font=fnt(48), fill=(60, 50, 50), anchor='mm')
        d.text((540, 410), '%d' % n, font=fnt(150), fill=(200, 40, 40) if n > 50 else (40, 40, 40), anchor='mm')
    if tV9 - 0.05 <= tq < tV9 + 0.45:                            # fumaça do envelhecimento (PUF)
        hx, hy = PGN.Shot.to_screen(shot, qd['f'], qd['actors']['elad'], qd['actors']['elad']['head']) if 'elad' in qd['actors'] else (540, 900)
        k = (tq - tV9 + 0.05) / 0.5
        for j in range(9):
            a = j * 0.7
            r = 60 + 140 * k
            d.ellipse((hx + math.cos(a) * r * 1.4 - 70, hy + 200 + math.sin(a) * r - 70, hx + math.cos(a) * r * 1.4 + 70, hy + 200 + math.sin(a) * r + 70), fill=(240, 240, 240, int(230 * (1 - k))))
    qd['ov_txt'] = [(300, 230, 780, 500)] if t >= W('vinte') - 0.05 else []
    return im


SH['s11'] = PGN.Shot('s11', 1, T0k, T1k, camk([(0.0, [0.3, 1.35, 3.4], [0.0, 1.05, -1.0], 46.0), (tV9, [0.2, 1.3, 3.0], [0.0, 1.0, -1.0], 46.0), (T1k - T0k, [0.2, 1.3, 2.9], [0.0, 1.0, -1.0], 46.0)]),
                     main='elad', actors=[elad('elad', 0.0, -0.4, K11, 11, on=lambda tl: tl < tV9 + 0.15),
                                          elad('velho', 0.0, -0.4, AT.filled([(0.0, B.elad_base(th=20.0, hth=14.0, expr='shock', lean=12.0, head_dy=12.0, squash=0.95, look=(0.0, 0.0),
                                               arm_fk={'R': (20.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})), (T1k - T0k, dict())]), 12, style='elad_velho',
                                               on=lambda tl: tl >= tV9 + 0.15)], overlay=s11_over)
SH['s11'].luz = LZ.PADRAO

# ============================================================ s12 "Ou seja: talvez você nem precise de máquina do tempo. É só esperar." (36,82-39,87): o Elad velho, sabido
T0l, T1l = T1k, W('comenta')
tE = W('esperar') - T0l
KL = AT.filled([(0.0, B.elad_base(th=30.0, hth=20.0, expr='smug', lean=12.0, head_dy=10.0, squash=0.95, look=(0.6, 0.0), arm_fk={'R': (20.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),
                (1.2, dict(look=(0.0, 0.0), htilt=-6.0, arm_fk={'R': (20.0, 30.0), 'L': (-60.0, 80.0)}, hand_shape={'R': 'fist', 'L': 'open'})),
                (tE - 0.1, dict(htilt=6.0, expr='happy', eye_arc='up', arm_fk={'R': (20.0, 30.0), 'L': (-20.0, 30.0)})), (T1l - T0l, dict())])


def s12_over(im, tq, tf, shot, qd):
    stamp(im, 'É SÓ ESPERAR', tq, tE, size=110, col=(40, 120, 200))
    qd['ov_txt'] = [(140, 1630, 940, 1880)] if tq >= tE else []
    return im


SH['s12'] = PGN.Shot('s12', 1, T0l, T1l, camk([(0.0, [0.5, 1.3, 2.6], [0.1, 1.05, -1.0], 46.0), (T1l - T0l, [0.35, 1.3, 2.3], [0.05, 1.05, -1.0], 46.0)]),
                     main='velho', actors=[elad('velho', 0.0, -0.4, KL, 12, style='elad_velho')], overlay=s12_over)
SH['s12'].luz = LZ.PADRAO

# ============================================================ s13 CTA "Comenta DOIS MIL E CEM se você quer chegar lá." (39,87-42,89): o velho aponta pra você e pisca; volta a dormir (loop)
T0m, T1m = T1l, B.TOTAL
tCem = W('cem', 2) - T0m
KM = AT.filled([(0.0, B.elad_base(th=10.0, hth=0.0, expr='happy', lean=10.0, head_dy=10.0, squash=0.95, look=(0.0, 0.0), arm_fk={'R': (20.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),
                (0.35, dict(arm_fk={'R': (20.0, 30.0), 'L': (-95.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'point'})),
                (tCem, dict(blink=1.0, htilt=8.0)), (tCem + 0.25, dict(blink=0.0, htilt=4.0)), (T1m - T0m, dict())])


def s13_over(im, tq, tf, shot, qd):
    stamp(im, 'COMENTA 2100', tq, 0.15, size=120, col=(200, 40, 40))
    qd['ov_txt'] = [(100, 1630, 980, 1880)]
    return im


SH['s13'] = PGN.Shot('s13', 1, T0m, T1m, camk([(0.0, [0.2, 1.3, 2.2], [0.05, 1.15, -1.0], 46.0), (T1m - T0m, [0.15, 1.3, 1.9], [0.05, 1.2, -1.0], 46.0)]),
                     main='velho', actors=[elad('velho', 0.0, -0.4, KM, 13, style='elad_velho')], overlay=s13_over)
SH['s13'].luz = LZ.PADRAO

ORDEM = ['s01', 's02', 's03', 's04', 's05', 's06', 's07', 's08', 's09', 's10', 's11', 's12', 's13']
