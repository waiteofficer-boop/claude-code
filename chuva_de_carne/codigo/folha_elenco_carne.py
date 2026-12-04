"""Folha de modelo do elenco da CHUVA DE CARNE (Kentucky, 1876): silhuetas, 4 vistas, pose de atitude, expressões, urubu."""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style as ES2
import corpo_v3, cabelo_v3, perfil_v3, cabeca_antiga, corpo_v5, elenco_carne, pose_v3
import sif, personagem as PG, animacao as A, render_rapido as RR, urubu
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f = lambda n: ImageFont.truetype(FT, n); fr = lambda n: ImageFont.truetype(FR, n)
rr = RR.Renderer(os.path.join(H, 'cache_ec'), os.path.join(H, 'synfig_tmp'))
S, G = PG.S, A.G
BODY = {k: ES2.CAST[k].get('body', {}) for k in ES2.CAST}


def anchors(st, lean=0.0):
    b = dict(R=0.128, TH=0.27, LL=0.17); b.update(BODY.get(st, {}))
    hip = A.HIP0 * b['LL'] / 0.17 * S
    hy = G - hip
    sh = hy + 0.018 * S - 0.80 * b['TH'] * S
    W = ES2.ES.STYLE[st].get('W', 1.0)
    head = hy + 0.018 * S - b['TH'] * S - 0.68 * b['R'] * S - 0.42 * b['R'] * S
    return dict(hy=hy, sh=sh, sw=0.097 * S * W * 0.86, head=head, R=b['R'] * S, W=W)


def body(st, th, seed=7, **k):
    P = pose_v3.stand(st, th)
    P.update(k)
    lay, _ = PG.draw(P, seed)
    return rr.render(sif.canvas([sif.group(lay, dx_px=540.0)]))


def atitude(st):
    a = anchors(st)
    hy, sh, sw, hd, R = a['hy'], a['sh'], a['sw'], a['head'], a['R']
    if st == 'crouch':        # dono da fazenda: polegares no cinto, peito para fora, olha o céu desconfiado
        return dict(th=20, hands_abs=True, hands={'R': (-sw * 1.05, hy - 0.03 * S), 'L': (sw * 1.05, hy - 0.03 * S)},
                    feet={'R': (-0.08 * S, G), 'L': (0.08 * S, G)}, hip_tilt=4, sh_tilt=-3, lean=-5, htilt=-6, expr='suspicious',
                    lid=(0.45, 0.6, 0.25), brow_k=1.4, brow_ang=0.6, look=(0.2, -0.9), hand_shape={'R': 'fist', 'L': 'fist'})
    if st == 'sra_crouch':    # fazendo sabão: mão na cintura, a outra faz aba nos olhos e olha para cima
        return dict(th=25, hands_abs=True, hands={'R': (-0.02 * S, hd + 0.05 * R), 'L': (sw * 1.3, hy - 0.03 * S)},
                    feet={'R': (-0.05 * S, G), 'L': (0.05 * S, G)}, hip_tilt=8, sh_tilt=-5, lean=-3, htilt=-10, expr='suspicious',
                    look=(0.1, -1.0), brow_ang=-0.3, hand_shape={'R': 'open', 'L': 'fist'})
    if st == 'provador_g':    # o gourmet: beijo de chef com os dedos, olho fechado de prazer
        return dict(th=20, hands_abs=True, hands={'R': (-0.02 * S, hd + 0.75 * R), 'L': (sw * 1.4, hy - 0.04 * S)},
                    feet={'R': (-0.07 * S, G), 'L': (0.07 * S, G)}, hip_tilt=4, lean=-6, htilt=-8, expr='happy', eye_arc='up',
                    teeth='grin', brow_ang=-0.4, fx=['sparkle'], hand_shape={'R': 'point', 'L': 'fist'})
    if st == 'provador_m':    # o sommelier: queixo para cima, mão erguida com o mindinho, nariz empinado
        return dict(th=30, hands_abs=True, hands={'R': (-sw * 0.9, sh - 0.05 * S), 'L': (sw * 1.3, hy - 0.02 * S)},
                    feet={'R': (-0.05 * S, G), 'L': (0.06 * S, G)}, hip_tilt=6, sh_tilt=-4, lean=-8, htilt=-12, expr='smug',
                    lid=(0.45, -0.2, 0.15), teeth='smirk', look=(0.3, -0.2), hand_shape={'R': 'relax', 'L': 'fist'})
    return {}


NOJO = dict(expr='sad', faceTint='#c9e6a0', lid=(0.35, -0.4, 0.1), brow_k=1.4, brow_ang=-0.8, teeth='grit', grit_curve=0.08, xf=dict(sx=1.04, sy_top=0.96, sy_bot=1.0))
OLHAO = dict(expr='shock', mouth='O', pop=0.85, jaw=0.6, xf=dict(sy_top=1.12, sy_bot=1.18, sx=0.92))
EXPR = {
    'crouch': [('neutro', {}), ('desconfiado', dict(expr='suspicious', lid=(0.45, 0.6, 0.25), brow_k=1.4, brow_ang=0.6, look=(0.3, -0.8))),
               ('TAKE de olhão', OLHAO), ('ECA!', NOJO)],
    'sra_crouch': [('neutro', {}), ('olhando o céu', dict(look=(0.0, -1.0), brow_up=0.25, mouth='O', jaw=0.2)),
                   ('TAKE de olhão', OLHAO), ('ECA!', NOJO)],
    'provador_g': [('neutro', {}), ('DELÍCIA', dict(expr='happy', eye_arc='up', teeth='grin', brow_ang=-0.4, fx=['sparkle'], xf=dict(sy_top=1.06, sy_bot=1.04, sx=0.97))),
                   ('mastigando', dict(expr='suspicious', lid=(0.40, 0.2, 0.2), look=(-0.6, -0.4), mouth='A', jaw=0.4)),
                   ('ENJOADO', NOJO)],
    'provador_m': [('neutro', {}), ('sommelier', dict(expr='smug', lid=(0.45, -0.2, 0.15), teeth='smirk', htilt=-10, look=(0.3, -0.3))),
                   ('pensando', dict(lid=(0.32, -0.3, 0.0), look=(0.4, -0.8), brow_ang=-0.5, brow_k=1.3, htilt=-6)),
                   ('ENJOADO', NOJO)],
}
NOMES = {'crouch': ('ALLEN CROUCH', 'dono da fazenda em Bath County: troncudo, barba cheia, camisa vermelha, chapéu de feltro'),
         'sra_crouch': ('DONA CROUCH', 'a esposa, fazendo sabão no quintal: coque, vestido longo de chita e avental'),
         'provador_g': ('O PROVADOR GORDO', 'o "gourmet" que provou a carne: redondo, chapéu-coco, bigode de morsa'),
         'provador_m': ('O PROVADOR MAGRO', 'o "sommelier": comprido, cartola, cavanhaque, nariz empinado')}
ORD = ['crouch', 'sra_crouch', 'provador_g', 'provador_m']
VIEWS = [0, 35, 90, 180]
R_ = {}
for st in ORD:
    for th in VIEWS:
        R_[(st, th)] = body(st, th)
    at = atitude(st); th = at.pop('th')
    R_[(st, 'at')] = body(st, th, hth=th, **at)
    for n, k in EXPR[st]:
        R_[(st, n)] = body(st, 20, hth=20, **k)
PV = [('frente', dict(th=0)), ('3/4', dict(th=35)), ('perfil', dict(th=90)), ('costas', dict(th=180)),
      ('voando', dict(th=15, voo=1, asa=0.5)), ('enjoado (segura!)', dict(th=90, enjoo=1.0, asa_boca=True)),
      ('vomita pra fugir', dict(th=90, vomito=1.0, enjoo=0.4)), ('culpado', dict(th=10, culpado=True))]
PP = [(n, rr.render(sif.canvas([sif.group(urubu.draw(v))]))) for n, v in PV]
ELAD_AT = body('elad', 25, hth=25, hip_tilt=7, sh_tilt=-4, lean=-2.5, feet={'R': (-0.08 * S, G), 'L': (0.046 * S, G)})
print(rr.finish())


def load(p):
    return Image.open(p).convert('RGBA')


def fig(p, h, head=False, scale=None):
    im = load(p); bb = im.getbbox()
    if head:
        im = im.crop((bb[0] - 30, bb[1] - 10, bb[2] + 30, bb[1] + int((bb[3] - bb[1]) * 0.50)))
    else:
        im = im.crop(bb)
    s = scale if scale else h / im.height
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))


def sil(p, s):
    im = load(p); bb = im.getbbox(); im = im.crop(bb)
    a = np.array(im)[:, :, 3]
    o = np.zeros((a.shape[0], a.shape[1], 4), np.uint8); o[:, :, 3] = (a > 40) * 255
    im = Image.fromarray(o, 'RGBA')
    return im.resize((int(im.width * s), int(im.height * s)))


W = 2400; BG = (246, 241, 232); RED = (160, 40, 30); DK = (30, 22, 20); MU = (90, 70, 60)
rows = []
SC = 0.52                     # mesma escala para todos (a altura real de cada um aparece)
# 1. silhuetas
Sx = Image.new('RGB', (W, 1000), BG); d = ImageDraw.Draw(Sx)
d.text((40, 30), 'A CHUVA DE CARNE (Kentucky, 1876) · folha de modelo do elenco', font=f(48), fill=DK)
d.text((40, 100), 'Mesmo padrão do elenco do canal: silhueta própria, 4 vistas, pose de atitude, expressões desenhadas, urubu na mesma escala.', font=fr(26), fill=MU)
d.text((40, 160), '1. Silhuetas em preto, na mesma escala, na pose de atitude (Elad junto para comparar)', font=f(32), fill=RED)
x = 40
items = [('elad', ELAD_AT)] + [(st, R_[(st, 'at')]) for st in ORD]
base = 930
for st, p in items:
    im = sil(p, SC); Sx.paste(im, (x, base - im.height), im)
    d.text((x, base + 12), {'elad':'ELAD','crouch':'CROUCH','sra_crouch':'DONA CROUCH','provador_g':'PROVADOR GORDO','provador_m':'PROVADOR MAGRO'}[st], font=f(22), fill=DK)
    x += im.width + 60
rows.append(Sx)
for i, st in enumerate(ORD):
    nm, desc = NOMES[st]
    Sx = Image.new('RGB', (W, 1560), BG); d = ImageDraw.Draw(Sx)
    d.text((40, 10), '%d. %s' % (i + 2, nm), font=f(34), fill=RED); d.text((40, 58), desc, font=fr(24), fill=MU)
    x = 40; base = 840
    for th, l in zip(VIEWS, ['frente', '3/4', 'perfil', 'costas']):
        im = fig(R_[(st, th)], 0, scale=SC); Sx.paste(im, (x, base - im.height), im); d.text((x, base + 10), l, font=fr(22), fill=DK); x += im.width + 30
    d.line([x, 110, x, 880], fill=(200, 190, 175), width=3); x += 30
    im = fig(R_[(st, 'at')], 0, scale=SC); Sx.paste(im, (x, base - im.height), im); d.text((x, base + 10), 'pose de atitude', font=f(22), fill=DK)
    x += im.width + 30
    d.text((40, 900), 'expressões desenhadas (olho, pálpebra, sobrancelha, boca com dentes, squash na cabeça):', font=fr(24), fill=MU)
    xx = 40
    for n, _ in EXPR[st]:
        im = fig(R_[(st, n)], 0, head=True, scale=0.92)
        Sx.paste(im, (xx, 945), im); d.text((xx + 10, 945 + im.height + 6), n, font=f(24), fill=DK); xx += im.width + 40
    rows.append(Sx)
Sx = Image.new('RGB', (W, 760), BG); d = ImageDraw.Draw(Sx)
d.text((40, 10), '6. O URUBU (urubu-de-cabeça-vermelha): mesma cabeça careca, bico de marfim e asa com as penas prateadas em todas as vistas', font=f(28), fill=RED)
x = 40; base = 680
for n, p in PP:
    im = fig(p, 0, scale=0.74); Sx.paste(im, (x, base - im.height), im); d.text((x, base + 10), n, font=fr(22), fill=DK); x += max(im.width, 180) + 22
rows.append(Sx)
Hh = sum(r.height for r in rows); O = Image.new('RGB', (W, Hh), BG); y = 0
for r in rows:
    O.paste(r, (0, y)); y += r.height
O.save(os.path.join(H, 'folha_elenco_carne.jpg'), quality=86); print(O.size)
