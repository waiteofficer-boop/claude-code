"""Elenco de E SE VOCÊ ACORDASSE NO BRASIL DE 2100? Os vovôs e as vovós de 2100 (roupa de hoje, cabelo branco, bengala),
uma criança (só uma: pra cada criança, três idosos) e o Elad VELHO do final (94 anos)."""
import elenco_jim as EJ                 # registra o padrão do elenco (novo, bolsinha, corpo_v5 etc.)
import plano_gen as PGN
import personagem as _PG
EC = EJ.EC
novo = EC.novo


def _R():
    return EJ._R()


def bengala(lim, P, tl, lado='R'):
    """bengala de madeira com castão, da mão até o chão"""
    R = _R()
    h = lim[lado]['hand']; G_ = max(lim['R']['foot'][1], lim['L']['foot'][1])
    a, b = (h[0], h[1] - 0.10 * R), (h[0] + 0.12 * R, G_)
    return [_PG.outline([a, b], '#1c1514', 0.12 * R), _PG.outline([a, b], '#7a4a26', 0.07 * R),
            _PG.region(_PG.ellipse(h[0] - 0.04 * R, h[1] - 0.14 * R, 0.13 * R, 0.07 * R, 12), '#5a3418'),
            _PG.outline(_PG.ellipse(h[0] - 0.04 * R, h[1] - 0.14 * R, 0.13 * R, 0.07 * R, 12), '#1c1514', 0.03 * R)]


BRANCO, BRANCO_DK, BRANCO_LT = '#eeeae4', '#c4beb6', '#ffffff'
# VOVÔ 1: troncudo, careca com coroa branca, óculos, bigodão branco, camisa xadrez e bengala
novo('vovo1', 'griffin', 'none', 'plaid', 1.20, pb=0.20, body=dict(R=0.100, TH=0.27, LL=0.21),
     c=dict(skin='#f2c2a0', skin_sh='#d4a080', vest='#8a5a5a', vest_sh='#6a4242', leg='#6a6a72', leg_far='#55555c', hair=BRANCO),
     skin='#f2c2a0', skin_sh='#d4a080', sleeve='#8a5a5a', sleeve_dk='#6a4242', sleeve_f=0.92, sleeve_w=1.45,
     hair=BRANCO, hair_dk=BRANCO_DK, hair_lt=BRANCO_LT, stache=BRANCO, stache_kind='walrus', beard=None, glasses=True, hairdo='bald',
     hat_on=False, shorts=False, sock=False, laces=False, boot='#5a3a26', boot_dk='#3a2416', nose=(0.22, 0.21), nose_col='#ea9a7c', eye=(0.18, 0.20), belt=None)
EC.ES2.CAST['vovo1'].update(brow=BRANCO, brow_w=1.4, stache_sc=1.2)
# VOVÔ 2: magro e alto, boina, bigode branco, colete de lã e bengala
novo('vovo2', 'cutlar', 'flatcap', 'vest', 0.86, pb=0.0, body=dict(R=0.094, TH=0.30, LL=0.25),
     c=dict(skin='#e8b48e', skin_sh='#c8926c', vest='#5a6a4a', vest_sh='#44523a', leg='#4a4a56', leg_far='#3a3a44', hair=BRANCO, hatCol='#3a3a44', capW='#4a4a56', cap_sh='#2a2a34', stripe='#2a2a34', brim='#22222a'),
     skin='#e8b48e', skin_sh='#c8926c', sleeve='#e8e2d2', sleeve_dk='#cfc6b2', sleeve_f=0.92, sleeve_w=1.35,
     hair=BRANCO, hair_dk=BRANCO_DK, hair_lt=BRANCO_LT, stache=BRANCO, stache_kind='brush', beard=None, glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#2a2420', boot_dk='#161210', nose=(0.20, 0.24), nose_col='#de8a6a', eye=(0.18, 0.21), belt=None)
EC.ES2.CAST['vovo2'].update(brow=BRANCO, brow_w=1.3)
# VOVÓ 1: coque branco, óculos, casaquinho lilás, saia
novo('vova1', 'cutlar', 'none', 'blouse', 0.92, pb=0.0, body=dict(R=0.098, TH=0.28, LL=0.23),
     c=dict(skin='#f4caa8', skin_sh='#d8a888', vest='#8a6aa8', vest_sh='#6a4e88', leg='#8a6aa8', leg_far='#6a4e88', hair=BRANCO),
     skin='#f4caa8', skin_sh='#d8a888', sleeve='#8a6aa8', sleeve_dk='#6a4e88', sleeve_f=0.92, sleeve_w=1.45,
     hair=BRANCO, hair_dk=BRANCO_DK, hair_lt=BRANCO_LT, stache_kind='none', beard=None, glasses=True, hairdo='cap', lashes=True,
     hat_on=False, shorts=False, sock=False, laces=False, boot='#6a4a3a', boot_dk='#4a3226', nose=(0.15, 0.16), nose_col='#f0a080', eye=(0.20, 0.24), belt=None,
     style_extra=dict(hair_style='bun', lashes=True, saia_longa=True, saia='#5a5a7a', saia_dk='#44445e', avental=None))
# VOVÓ 2: cabelo cinza curto, vestido rosa, bolsinha
novo('vova2', 'cutlar', 'none', 'blouse', 1.0, pb=0.06, body=dict(R=0.100, TH=0.27, LL=0.22),
     c=dict(skin='#d9a27c', skin_sh='#b8825e', vest='#e07a8a', vest_sh='#c25a6c', leg='#e07a8a', leg_far='#c25a6c', hair='#b8b8b8'),
     skin='#d9a27c', skin_sh='#b8825e', sleeve='#e07a8a', sleeve_dk='#c25a6c', sleeve_f=0.92, sleeve_w=1.45,
     hair='#b8b8b8', hair_dk='#8a8a8a', hair_lt='#dcdcdc', stache_kind='none', beard=None, glasses=False, hairdo='cap', lashes=True,
     hat_on=False, shorts=False, sock=False, laces=False, boot='#3a2a2a', boot_dk='#201616', nose=(0.16, 0.17), nose_col='#c8785a', eye=(0.20, 0.24), belt=None,
     style_extra=dict(hair_style='bun', lashes=True, saia_longa=True, saia='#e07a8a', saia_dk='#c25a6c', avental=None))
# CRIANÇA (a única): camiseta amarela, bermuda
novo('crianca', 'cutlar', 'none', 'farm', 0.80, pb=0.0, body=dict(R=0.110, TH=0.16, LL=0.13, LA=0.085, AW=0.018),
     c=dict(skin='#e8b48e', skin_sh='#c8926c', vest='#f2c94c', vest_sh='#d4a82e', leg='#3a6ab0', leg_far='#2e5490', hair='#3a2414'),
     skin='#e8b48e', skin_sh='#c8926c', sleeve='#f2c94c', sleeve_dk='#d4a82e', sleeve_f=0.50, sleeve_w=1.35,
     hair='#3a2414', hair_dk='#22140a', hair_lt='#5a3a22', stache_kind='none', beard=None, glasses=False, hairdo='cap',
     hat_on=False, shorts=True, sock=True, laces=False, boot='#e84a3a', boot_dk='#b8322a', nose=(0.13, 0.13), nose_col='#de8a6a', eye=(0.22, 0.26), belt=None)
EC.C5.SEM_CINTO.update({'vova1', 'vova2', 'crianca'})
EC.ES2.CAST['crianca'].update(head=dict(sx=1.06, sy_top=1.02, sy_bot=1.06), eye=(0.22, 0.26), eye_u=0.34)
for _n, _hd, _ey in (('vovo1', dict(sx=1.12, sy_top=0.96, sy_bot=1.12), (0.15, 0.17)), ('vovo2', dict(sx=0.92, sy_top=1.04, sy_bot=1.36), (0.14, 0.16)),
                     ('vova1', dict(sx=0.98, sy_top=1.00, sy_bot=1.20), (0.16, 0.19)), ('vova2', dict(sx=1.06, sy_top=0.98, sy_bot=1.14), (0.16, 0.19))):
    EC.ES2.CAST[_n].update(head=_hd, eye=_ey, eye_u=0.34)
EC.ES2.CAST['vova1'].update(brow=BRANCO, brow_w=1.1); EC.ES2.CAST['vova2'].update(brow='#8a8a8a', brow_w=1.1)
# o ELAD com 94 anos: mesmo Elad, cabelo e bigode brancos, bengala
PGN.clone_style('elad', 'elad_velho', hair=BRANCO, hair_dk=BRANCO_DK, hair_lt=BRANCO_LT, stache=BRANCO, stache_col=BRANCO, brow=BRANCO)
PROPS = dict(vovo1=dict(post=bengala), vovo2=dict(post=bengala), elad_velho=dict(post=bengala))
EJ.EL_PROPS = getattr(EJ, 'EL_PROPS', None)
EJ.PROPS.update(PROPS)
ELENCO = ['vovo1', 'vovo2', 'vova1', 'vova2', 'crianca', 'elad_velho']
