"""Folha de modelo do elenco da CHUVA DE CARNE (Kentucky, 1876): silhuetas, 4 vistas, pose de atitude, expressões, urubu."""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style as ES2
import corpo_v3, cabelo_v3, perfil_v3, cabeca_antiga, corpo_v5, elenco_carne, elenco_abobora, pose_v3
import sif, personagem as PG, animacao as A, render_rapido as RR, abobora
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
    if st == 'bernard':       # furioso com a horta: punhos na cintura, bufando
        return dict(th=20, hands_abs=True, hands={'R': (-sw * 1.5, hy - 0.035 * S), 'L': (sw * 1.5, hy - 0.035 * S)},
                    feet={'R': (-0.08 * S, G), 'L': (0.08 * S, G)}, hip_tilt=4, lean=-4, htilt=4, expr='angry', faceTint='#ffa08c',
                    lid=(0.48, 1.2, 0.30), brow_k=1.7, brow_ang=1.3, teeth='grit', fx=['smoke'], hand_shape={'R': 'fist', 'L': 'fist'})
    if st == 'testemunha':    # "fui EU!": mão levantada, sorriso orgulhoso e inocente
        return dict(th=25, hands_abs=True, hands={'R': (-sw * 1.1, sh - 0.22 * S), 'L': (sw * 1.2, hy - 0.03 * S)},
                    feet={'R': (-0.05 * S, G), 'L': (0.05 * S, G)}, hip_tilt=6, lean=-4, htilt=-8, expr='happy', eye_arc='up', teeth='grin',
                    fx=['sparkle'], hand_shape={'R': 'open', 'L': 'fist'})
    if st == 'juiz':          # o juiz decide: dedo erguido, óculos na ponta do nariz (olho por cima)
        return dict(th=20, hands_abs=True, hands={'R': (-sw * 1.2, sh - 0.20 * S), 'L': (0.03 * S, hy - 0.07 * S)},
                    feet={'R': (-0.06 * S, G), 'L': (0.06 * S, G)}, lean=4, htilt=-6, expr='smug', lid=(0.45, -0.2, 0.15), brow_k=1.3,
                    hand_shape={'R': 'point', 'L': 'open'})
    if st == 'advogado':      # "ABÓBORA NÃO É JORNAL!": braço aberto em protesto, queixo erguido
        return dict(th=30, hands_abs=True, hands={'R': (-sw * 2.2, sh - 0.05 * S), 'L': (sw * 1.3, hy - 0.02 * S)},
                    feet={'R': (-0.07 * S, G), 'L': (0.06 * S, G)}, hip_tilt=6, lean=-8, htilt=-10, expr='angry', mouth='BIG', teeth='shout',
                    hand_shape={'R': 'open', 'L': 'fist'})
    return {}


OLHAO = dict(expr='shock', mouth='O', pop=0.85, jaw=0.6, xf=dict(sy_top=1.12, sy_bot=1.18, sx=0.92))
EXPR = {
    'bernard': [('neutro', {}), ('feliz (abóbora madura!)', dict(expr='happy', eye_arc='up', teeth='grin', brow_ang=-0.4)), ('TAKE de olhão', OLHAO),
                ('FURIOSO', dict(expr='angry', faceTint='#ff9f8c', lid=(0.50, 1.3, 0.32), brow_k=1.8, brow_ang=1.4, teeth='grit', fx=['smoke', 'vein'], xf=dict(sx=1.10, sy_top=0.92, sy_bot=0.92)))],
    'testemunha': [('neutro', {}), ('prestativo', dict(expr='happy', eye_arc='up', teeth='grin', fx=['sparkle'])), ('pensando', dict(lid=(0.32, -0.3, 0.0), look=(0.4, -0.8), brow_ang=-0.5)),
                   ('TAKE: "fui eu?!"', OLHAO)],
    'juiz': [('neutro', {}), ('sério', dict(expr='suspicious', lid=(0.45, 0.6, 0.25), brow_k=1.4, brow_ang=0.6)), ('TAKE de olhão', OLHAO), ('DECIDIU', dict(expr='smug', eye_arc='up', brow_ang=-0.4, fx=['sparkle']))],
    'advogado': [('neutro', {}), ('convencido', dict(expr='smug', lid=(0.45, -0.2, 0.15), teeth='smirk', htilt=-8)), ('PROTESTO!', dict(expr='angry', teeth='shout', brow_k=1.6, brow_ang=1.2)),
                 ('perdeu', dict(expr='sad', lid=(0.18, -0.9, 0.0), brow_ang=-1.0, fx=['sweat']))],
}
NOMES = {'bernard': ('SEU BERNARD', 'horticultor de Clamart: baixinho e redondo, bigode de morsa, chapéu de palha, bata azul'),
         'testemunha': ('A TESTEMUNHA "PRESTATIVA"', 'magrelo de cachinhos ruivos, sardas, camisa amarela: quer ajudar e se entrega'),
         'juiz': ('O JUIZ', 'velho, cabelo grisalho ralo penteado para trás, beca preta até o chão'),
         'advogado': ('O ADVOGADO DE DEFESA', 'comprido e empertigado, cabelo lambido, bigode caído, beca preta')}
ORD = ['bernard', 'testemunha', 'juiz', 'advogado']
VIEWS = [0, 35, 90, 180]
R_ = {}
for st in ORD:
    for th in VIEWS:
        R_[(st, th)] = body(st, th)
    at = atitude(st); th = at.pop('th')
    R_[(st, 'at')] = body(st, th, hth=th, **at)
    for n, k in EXPR[st]:
        R_[(st, n)] = body(st, 20, hth=20, **k)
PV = [('recém-riscada', dict(cresce=0.15, txt=1.0)), ('crescendo', dict(cresce=0.55, txt=1.0, estica=0.4)), ('madura: o xingamento esticou', dict(cresce=1.0, txt=1.0, estica=0.9)),
      ('a abóbora "xinga"', dict(cresce=1.0, txt=1.0, boca=0.8)), ('lendo a si mesma (é jornal!)', dict(cresce=1.0, txt=1.0, oculos=True))]
PP = [(n, rr.render(sif.canvas([sif.group(abobora.draw(v))]))) for n, v in PV]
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
d.text((40, 30), 'AS ABÓBORAS DIFAMADORAS (Clamart, 1875) · folha de modelo do elenco', font=f(48), fill=DK)
d.text((40, 100), 'Mesmo padrão do elenco do canal: silhueta própria, 4 vistas, pose de atitude, expressões desenhadas, a abóbora com o xingamento que cresce junto.', font=fr(26), fill=MU)
d.text((40, 160), '1. Silhuetas em preto, na mesma escala, na pose de atitude (Elad junto para comparar)', font=f(32), fill=RED)
x = 40
items = [('elad', ELAD_AT)] + [(st, R_[(st, 'at')]) for st in ORD]
base = 930
for st, p in items:
    im = sil(p, SC); Sx.paste(im, (x, base - im.height), im)
    d.text((x, base + 12), {'elad':'ELAD','bernard':'SEU BERNARD','testemunha':'TESTEMUNHA','juiz':'JUIZ','advogado':'ADVOGADO'}[st], font=f(22), fill=DK)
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
d.text((40, 10), '6. A ABÓBORA: o xingamento "#@!%" (o jornal não diz qual era) é riscado quando ela é pequena e estica junto quando ela cresce', font=f(28), fill=RED)
x = 40; base = 680
for n, p in PP:
    im = fig(p, 0, scale=0.9); Sx.paste(im, (x, base - im.height), im); d.text((x, base + 10), n, font=fr(22), fill=DK); x += max(im.width, 180) + 22
rows.append(Sx)
Hh = sum(r.height for r in rows); O = Image.new('RGB', (W, Hh), BG); y = 0
for r in rows:
    O.paste(r, (0, y)); y += r.height
O.save(os.path.join(H, 'folha_elenco_abobora.jpg'), quality=86); print(O.size)
