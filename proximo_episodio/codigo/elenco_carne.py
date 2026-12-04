"""Elenco da CHUVA DE CARNE (Kentucky, 1876). Importar DEPOIS de corpo_v5 (mesma cadeia dos planos).
Cada personagem novo nasce de um modelo aprovado (corpo, cabelo, cabeça), só com silhueta, cores e rosto próprios."""
import copy
import elad_style as ES2
import corpo_v3 as CV3, cabelo_v3 as CB, cabeca_antiga as CA, corpo_v5 as C5
import personagem as PG

ES, _cast = ES2.ES, ES2._cast


def novo(nome, base, hat, outfit, W, c, pb=0.0, body=None, tipo=None, hairspec=None, cab=1.05, beltcols=None, style_extra=None, **cc):
    _cast(nome, hat, outfit, W, c, pb=pb, **cc)
    if style_extra:
        ES.STYLE[nome].update(style_extra)
    b = dict(C5.PROP[base]['body']); b.update(body or {})
    C5.PROP[nome] = dict(body=b, med=dict(C5.PROP[base].get('med', {})))
    ES2.CAST[nome]['body'] = dict(b)
    ES2.CAST[nome]['hand_k'] = b['R'] / 0.108 * 1.17
    ES2.CAST[nome]['finger_l'] = (0.74, 0.97, 1.06, 0.92)
    CV3.TIPO[nome] = dict(CV3.TIPO[base]); CV3.TIPO[nome].update(tipo or {})
    if base in CB.SPEC:
        CB.SPEC[nome] = copy.deepcopy(CB.SPEC[base]); CB.SPEC[nome].update(hairspec or {})
    ES2.CAST[nome]['head'] = dict(sx=cab, sy_top=1.00, sy_bot=1.10)
    ES2._set_cast(nome)
    ES2.CAST[nome]['neck'] = ES2.HEAD['sy_bot'] - 0.68 + 0.14
    C5.BELT[nome] = beltcols or C5.BELT.get(base, ('#3a2a1e', '#c8a040'))


# 1) ALLEN CROUCH: fazendeiro de Kentucky, troncudo, barba cheia, chapéu de feltro, camisa xadrez vermelha
novo('crouch', 'griffin', 'feltro', 'plaid', 1.18, pb=0.08,
     body=dict(R=0.098, TH=0.30, LL=0.24),
     tipo=dict(glute=1.10, thigh=1.10, calf=1.00, waist=0.04, chest=0.06, lumbar=0.12, sag=0.06),
     c=dict(skin='#f0b48c', skin_sh='#d4936a', vest='#c8402e', vest_sh='#9e2e20', leg='#4a5a78', leg_far='#3a4862', hair='#6a4426', hatCol='#7a5a3a'),
     skin='#f0b48c', skin_sh='#d4936a', sleeve='#c8402e', sleeve_dk='#9e2e20', sleeve_f=0.92, sleeve_w=1.45,
     hair='#6a4426', hair_dk='#45291a', hair_lt='#94673e', stache='#6a4426', stache_kind='brush', beard='full', beard_col='#6a4426', beard_dk='#45291a',
     glasses=False, hairdo='cap', hat_on=True, shorts=False, sock=False, laces=False, boot='#5a3a22', boot_dk='#3a2412',
     nose=(0.22, 0.19), nose_col='#ec9a74', eye=(0.30, 0.34), belt=None, cap_dy=0.0)

# 2) DONA CROUCH: fazendo sabão, coque, vestido longo de chita azul, avental, mangas arregaçadas
novo('sra_crouch', 'cutlar', 'none', 'blouse', 0.86, pb=0.0,
     body=dict(R=0.096, TH=0.29, LL=0.25),
     tipo=dict(glute=1.05, thigh=0.90, calf=0.90, waist=0.16, chest=0.04, lumbar=0.20),
     c=dict(skin='#f6c6a4', skin_sh='#dea482', vest='#f4ecd8', vest_sh='#d8ccb0', leg='#4f74b0', leg_far='#3e5e92', hair='#8a3a1e'),
     skin='#f6c6a4', skin_sh='#dea482', sleeve='#f4ecd8', sleeve_dk='#d8ccb0', sleeve_f=0.55, sleeve_w=1.55,
     hair='#8a3a1e', hair_dk='#5e2410', hair_lt='#b45a32', stache_kind='none', beard=None, glasses=False, hairdo='cap', lashes=True,
     hat_on=False, shorts=False, sock=False, laces=False, boot='#4a3020', boot_dk='#2e1c10',
     nose=(0.15, 0.17), nose_col='#f0a080', eye=(0.30, 0.36), belt=None,
     style_extra=dict(hair_style='bun', lashes=True, saia='#4f74b0', saia_flor='#dfe8f6'))

# 3) PROVADOR GORDO: o "gourmet" — redondo, chapéu-coco, colete, bigode de morsa
novo('provador_g', 'griffin', 'bowler', 'suit', 1.40, pb=0.20,
     body=dict(R=0.104, TH=0.25, LL=0.19),
     tipo=dict(glute=1.40, thigh=1.25, calf=1.10, waist=0.00, chest=0.00, lumbar=0.04, sag=0.22),
     c=dict(skin='#ffcfb4', skin_sh='#eaa98c', vest='#6a4a7a', vest_sh='#4e3460', leg='#5a5048', leg_far='#463e38', hair='#2a2220', hatCol='#2a2422'),
     skin='#ffcfb4', skin_sh='#eaa98c', sleeve='#6a4a7a', sleeve_dk='#4e3460', sleeve_f=0.92, sleeve_w=1.45,
     hair='#2a2220', hair_dk='#141010', hair_lt='#4a3e3a', stache='#2a2220', stache_kind='walrus', beard=None, glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#2a1e18', boot_dk='#160f0b',
     nose=(0.24, 0.20), nose_col='#ff9c88', eye=(0.29, 0.33), belt=None, cap_dy=0.0)

# 4) PROVADOR MAGRO: comprido, cartola, cavanhaque, nariz fino — o "sommelier"
novo('provador_m', 'cutlar', 'tophat', 'shirt', 0.78, pb=0.0,
     body=dict(R=0.092, TH=0.33, LL=0.29),
     tipo=dict(glute=0.75, thigh=0.80, calf=0.85, waist=0.12, chest=0.00, lumbar=0.08),
     c=dict(skin='#f2c09a', skin_sh='#d69f78', vest='#e8e2cc', vest_sh='#c8c0a6', leg='#2e3a2e', leg_far='#232c23', hair='#b0a8a0', hatCol='#1e1c1e'),
     skin='#f2c09a', skin_sh='#d69f78', sleeve='#2e4a3a', sleeve_dk='#1e3428', sleeve_f=0.92, sleeve_w=1.40,
     hair='#b0a8a0', hair_dk='#7a726c', hair_lt='#d8d2ca', stache='#b0a8a0', stache_kind='droop', beard='goatee', beard_col='#b0a8a0',
     glasses=False, hairdo='cap', hat_on=True, shorts=False, sock=False, laces=False, boot='#1a1416', boot_dk='#0c090a',
     nose=(0.14, 0.24), nose_col='#e89a76', eye=(0.30, 0.37), belt=None, cap_dy=0.0)

ELENCO = ['crouch', 'sra_crouch', 'provador_g', 'provador_m']


# ---- vestido longo de 1876 (até o tornozelo) + avental branco: só para quem tem 'saia_longa'
import math
import estilos as E
from sif import region, outline
from personagem import ellipse
S = PG.S
_saia0 = E.saia_layers


def saia_layers(sty, limbs, bo, lw):
    if not sty.get('saia_longa'):
        return _saia0(sty, limbs, bo, lw)
    cor = sty['saia']
    hp = [limbs[k]['hp'] for k in 'RL']; an = [limbs[k]['ankle'] for k in 'RL']
    yt = min(h[1] for h in hp) - 0.035 * S
    yb = max(a[1] for a in an) - 0.012 * S
    if yb - yt < 0.12 * S:
        return []
    x0, x1 = min(h[0] for h in hp) - 0.055 * S, max(h[0] for h in hp) + 0.055 * S
    b0 = min(x0, min(a[0] for a in an) - 0.05 * S) - 0.055 * S
    b1 = max(x1, max(a[0] for a in an) + 0.05 * S) + 0.055 * S
    sw = sum(a[0] for a in an) / 2 - sum(h[0] for h in hp) / 2          # o vestido acompanha o passo
    b0 += sw * 0.5; b1 += sw * 0.5
    L, R_ = [], []
    for i in range(9):
        v = i / 8.0; e = v ** 1.4
        L.append((x0 + (b0 - x0) * e, yt + (yb - yt) * v)); R_.append((x1 + (b1 - x1) * e, yt + (yb - yt) * v))
    hem = [(b1 + (b0 - b1) * u / 8.0, yb + 0.012 * S * math.sin(math.pi * u / 2.0) ** 2) for u in range(1, 8)]
    pts = bo.wob([L[0]] + R_ + hem + L[::-1][:-1], 0.8, True)
    out = [region(pts, cor, desc='saia')]
    for u in (0.30, 0.55, 0.78):                                       # pregas do tecido
        out.append(outline([(x0 + (x1 - x0) * u, yt + 0.06 * S), (b0 + (b1 - b0) * (u + (u - 0.5) * 0.25), yb - 0.01 * S)], sty.get('saia_dk', '#3a5a90'), 0.004 * S))
    if sty.get('saia_flor'):
        for i in range(22):
            u, v = ((i * 7) % 11) / 10.0, 0.08 + ((i * 5) % 9) / 9.5
            xa, xb = x0 + (b0 - x0) * v ** 1.4, x1 + (b1 - x1) * v ** 1.4
            out.append(region(ellipse(xa + (xb - xa) * u, yt + (yb - yt) * v, 0.008 * S, 0.008 * S, 10), sty['saia_flor']))
    out.append(outline(pts, PG.C['line'], lw, loop=True, desc='saia_contorno'))
    th = ES2.CURP.get('th', 0.0)
    ct = math.cos(math.radians(th))
    if ct > 0.15 and sty.get('avental'):                               # avental branco na frente (some de costas)
        st_ = math.sin(math.radians(th)); cx = (x0 + x1) / 2 + st_ * 0.03 * S
        hw0, hw1 = (x1 - x0) * 0.36 * ct, (b1 - b0) * 0.30 * ct
        ay = yt + (yb - yt) * 0.78
        ap = bo.wob([(cx - hw0, yt + 0.01 * S), (cx + hw0, yt + 0.01 * S), (cx + hw1, ay), (cx - hw1, ay)], 0.6, True)
        out += [region(ap, sty['avental']), outline(ap, PG.C['line'], lw * 0.7, loop=True, desc='avental')]
        bol = [(cx - hw1 * 0.5, yt + (ay - yt) * 0.45), (cx + hw1 * 0.5, yt + (ay - yt) * 0.45)]
        out.append(outline(bol, PG.C['line'], 0.004 * S, desc='avental_bolso'))
    return out


E.saia_layers = saia_layers
ES.STYLE['sra_crouch'].update(saia_longa=True, saia='#4f74b0', saia_dk='#3a5a90', saia_flor='#dfe8f6', avental='#fbf6ea')
C5.BELT['sra_crouch'] = ('#fbf6ea', '#fbf6ea')
ES2.CAST['provador_m'].update(sleeve='#e8e2cc', sleeve_dk='#c8c0a6')
