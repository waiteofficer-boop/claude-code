"""Elenco do JACK (Woolwich, ~1899-1912): o carteiro Haddock (farda azul-marinho do correio, debrum vermelho, quepe, bolsa de cartas),
dois colegas carteiros e a dona do Jack (Charlton). Mesmo padrão do elenco do canal."""
import elenco_carne as EC
import elad_style as ES2
novo = EC.novo
FARDA = dict(vest='#23305e', vest_sh='#18214a', leg='#23305e', leg_far='#18214a')

# SEU HADDOCK: carteiro, magro e simpático, bigodão castanho, quepe e farda azul com debrum vermelho
novo('haddock', 'pickett', 'kepi', 'army', 0.92, pb=0.02,
     body=dict(R=0.100, TH=0.30, LL=0.24),
     tipo=dict(glute=0.95, thigh=0.92, calf=0.95, waist=0.10, chest=0.06, lumbar=0.20),
     c=dict(skin='#f4bf9a', skin_sh='#d89c76', hair='#6a4426', **FARDA),
     skin='#f4bf9a', skin_sh='#d89c76', sleeve='#23305e', sleeve_dk='#18214a', sleeve_f=0.92, sleeve_w=1.45,
     hair='#6a4426', hair_dk='#45291a', hair_lt='#94673e', stache='#6a4426', stache_kind='walrus', beard=None, glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#1c1a1c', boot_dk='#0e0d0e',
     nose=(0.21, 0.21), nose_col='#ee9e7a', eye=(0.30, 0.35), belt=None, cuff_gold='#c8323b')
EC.CB.SPEC['haddock'] = dict(EC.CB.SPEC['hornby'])
# dois colegas carteiros (mesma farda, rostos diferentes)
novo('carteiro2', 'griffin', 'kepi', 'army', 1.20, pb=0.12, body=dict(R=0.102, TH=0.27, LL=0.20),
     c=dict(skin='#e8a67e', skin_sh='#c8865e', hair='#2a1a12', **FARDA),
     skin='#e8a67e', skin_sh='#c8865e', sleeve='#23305e', sleeve_dk='#18214a', sleeve_f=0.92, sleeve_w=1.45,
     hair='#2a1a12', hair_dk='#140c08', hair_lt='#4a3428', stache='#2a1a12', stache_kind='brush', beard='stubble', glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#1c1a1c', boot_dk='#0e0d0e', nose=(0.23, 0.20), nose_col='#d88a66', eye=(0.30, 0.34), belt=None, cuff_gold='#c8323b')
novo('carteiro3', 'cutlar', 'kepi', 'army', 0.80, pb=0.0, body=dict(R=0.096, TH=0.31, LL=0.26),
     c=dict(skin='#f6caa8', skin_sh='#dca886', hair='#d0a050', **FARDA),
     skin='#f6caa8', skin_sh='#dca886', sleeve='#23305e', sleeve_dk='#18214a', sleeve_f=0.92, sleeve_w=1.45,
     hair='#d0a050', hair_dk='#9a7030', hair_lt='#f0c880', stache_kind='none', beard=None, glasses=False, hairdo='cap', freckles=True,
     hat_on=True, shorts=False, sock=False, laces=False, boot='#1c1a1c', boot_dk='#0e0d0e', nose=(0.18, 0.22), nose_col='#f0a080', eye=(0.30, 0.37), belt=None, cuff_gold='#c8323b')
for st in ('haddock', 'carteiro2', 'carteiro3'):
    EC.C5.BELT[st] = ('#1a1a1e', '#c8a040')
    if st not in EC.C5.FARDA: EC.C5.FARDA = tuple(EC.C5.FARDA) + (st,)
# a dona do Jack (Charlton): senhora de avental, coque grisalho
novo('dona_jack', 'cutlar', 'none', 'blouse', 0.98, pb=0.05, body=dict(R=0.098, TH=0.28, LL=0.22),
     c=dict(skin='#f6c8a8', skin_sh='#dca686', vest='#f0e6d0', vest_sh='#d4c8ae', leg='#6a7a5a', leg_far='#56644a', hair='#b0aaa4'),
     skin='#f6c8a8', skin_sh='#dca686', sleeve='#f0e6d0', sleeve_dk='#d4c8ae', sleeve_f=0.55, sleeve_w=1.55,
     hair='#b0aaa4', hair_dk='#86807a', hair_lt='#d0cac4', stache_kind='none', beard=None, glasses=True, hairdo='cap', lashes=True,
     hat_on=False, shorts=False, sock=False, laces=False, boot='#4a3020', boot_dk='#2e1c10', nose=(0.16, 0.18), nose_col='#f0a080', eye=(0.30, 0.36), belt=None,
     style_extra=dict(hair_style='bun', lashes=True, saia_longa=True, saia='#6a7a5a', saia_dk='#56644a', avental='#fbf6ea'))
EC.C5.BELT['dona_jack'] = ('#fbf6ea', '#fbf6ea')
ELENCO = ['haddock', 'carteiro2', 'carteiro3', 'dona_jack']
