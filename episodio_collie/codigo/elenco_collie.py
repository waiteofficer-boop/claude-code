"""Elenco do COLLIE (Tundergarth, Escócia, 1923): o pastor Robert Nichol, a mãe (cortando turfa), a irmã de 5 anos,
o menino de 2 anos e meio, e os policiais de Annan. Mesmo padrão do elenco do canal (elenco_carne.novo)."""
import elenco_carne as EC
novo = EC.novo

# SEU ROBERT: pastor, calmo, de poucas palavras: boina de lã, paletó de tweed, barba curta grisalha, botas
novo('robert', 'griffin', 'flatcap', 'shirt', 1.02, pb=0.04, body=dict(R=0.100, TH=0.29, LL=0.24),
     c=dict(skin='#eab28c', skin_sh='#cc9068', vest='#7a6a48', vest_sh='#5e5034', leg='#4a4a3e', leg_far='#3a3a30', hair='#8a8478', hatCol='#6a6252', capW='#6a6252', cap_sh='#55503f', stripe='#55503f', brim='#55503f'),
     skin='#eab28c', skin_sh='#cc9068', sleeve='#7a6a48', sleeve_dk='#5e5034', sleeve_f=0.92, sleeve_w=1.45,
     hair='#8a8478', hair_dk='#5e5a52', hair_lt='#b0aaa0', stache='#8a8478', stache_kind='brush', beard='stubble', beard_col='#8a8478', beard_dk='#5e5a52',
     glasses=False, hairdo='cap', hat_on=True, shorts=False, sock=False, laces=False, boot='#3a2a1c', boot_dk='#22180e',
     nose=(0.21, 0.20), nose_col='#e4987a', eye=(0.30, 0.34), belt=None)
# A MÃE: saia longa escura, blusa clara, xale, coque escuro
novo('mae', 'cutlar', 'none', 'blouse', 0.94, pb=0.02, body=dict(R=0.098, TH=0.28, LL=0.23),
     c=dict(skin='#f4c4a2', skin_sh='#d8a280', vest='#e8dcc4', vest_sh='#ccbea4', leg='#3e4a5a', leg_far='#323c4a', hair='#3a2618'),
     skin='#f4c4a2', skin_sh='#d8a280', sleeve='#8a4a3a', sleeve_dk='#6a362a', sleeve_f=0.92, sleeve_w=1.55,
     hair='#3a2618', hair_dk='#22160e', hair_lt='#5a4030', stache_kind='none', beard=None, glasses=False, hairdo='cap', lashes=True,
     hat_on=False, shorts=False, sock=False, laces=False, boot='#3a2a1c', boot_dk='#22180e', nose=(0.17, 0.18), nose_col='#f0a080', eye=(0.30, 0.36), belt=None,
     style_extra=dict(hair_style='bun', lashes=True, saia_longa=True, saia='#3e4a5a', saia_dk='#323c4a', avental='#d8cdb4'))
EC.C5.BELT['mae'] = ('#d8cdb4', '#d8cdb4')
# A IRMÃ (5 anos): cabeça grande, vestidinho, tranças
novo('irma', 'cutlar', 'none', 'blouse', 0.80, pb=0.0, body=dict(R=0.112, TH=0.18, LL=0.14, LA=0.10, AW=0.020),
     c=dict(skin='#f8cfae', skin_sh='#dcac8a', vest='#c86a5a', vest_sh='#a85446', leg='#c86a5a', leg_far='#a85446', hair='#a86a3a'),
     skin='#f8cfae', skin_sh='#dcac8a', sleeve='#c86a5a', sleeve_dk='#a85446', sleeve_f=0.55, sleeve_w=1.40,
     hair='#a86a3a', hair_dk='#7a4a26', hair_lt='#c88a58', stache_kind='none', beard=None, glasses=False, hairdo='cap', lashes=True, freckles=True,
     hat_on=False, shorts=False, sock=True, laces=False, boot='#3a2a1c', boot_dk='#22180e', nose=(0.14, 0.15), nose_col='#f4a888', eye=(0.32, 0.38), belt=None,
     style_extra=dict(hair_style='bun', lashes=True, saia_longa=True, saia='#c86a5a', saia_dk='#a85446', avental='#f6efe0'))
EC.C5.BELT['irma'] = ('#f6efe0', '#f6efe0')
# O MENINO (2 anos e meio): cabeçudo, macacão, gorrinho de lã amarelo
novo('menino', 'cutlar', 'cap', 'shirt', 0.78, pb=0.06, body=dict(R=0.112, TH=0.11, LL=0.075, LA=0.056, AW=0.018),
     c=dict(skin='#f8d2b4', skin_sh='#dcb090', vest='#4a6a8a', vest_sh='#3a566e', leg='#4a6a8a', leg_far='#3a566e', hair='#c89a5a', hatCol='#e0b040', capW='#e0b040', cap='#e0b040', cap_sh='#c09030', stripe='#c89a30', brim='#c09030'),
     skin='#f8d2b4', skin_sh='#dcb090', sleeve='#e8dcc4', sleeve_dk='#ccbea4', sleeve_f=0.92, sleeve_w=1.40,
     hair='#c89a5a', hair_dk='#9a7038', hair_lt='#e8ba78', stache_kind='none', beard=None, glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#5a3a22', boot_dk='#3a2412', nose=(0.13, 0.13), nose_col='#f4a888', eye=(0.33, 0.40), belt=None)
# POLICIAL de Annan (busca): farda escura, quepe
novo('policial_annan', 'griffin', 'officer', 'army', 1.05, pb=0.05, body=dict(R=0.100, TH=0.29, LL=0.24),
     c=dict(skin='#e8b08a', skin_sh='#c88e68', vest='#1e2434', vest_sh='#141826', leg='#1e2434', leg_far='#141826', hair='#2a1e14'),
     skin='#e8b08a', skin_sh='#c88e68', sleeve='#1e2434', sleeve_dk='#141826', sleeve_f=0.92, sleeve_w=1.45,
     hair='#2a1e14', hair_dk='#140c08', hair_lt='#4a3428', stache='#2a1e14', stache_kind='brush', beard=None, glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#141418', boot_dk='#08080a', nose=(0.21, 0.20), nose_col='#dc9070', eye=(0.30, 0.34), belt=None)
# VIZINHO (busca): fazendeiro de boina e casaco marrom
novo('vizinho', 'pickett', 'flatcap', 'shirt', 1.10, pb=0.06, body=dict(R=0.100, TH=0.28, LL=0.23),
     c=dict(skin='#f0bc94', skin_sh='#d29a72', vest='#6a4a30', vest_sh='#4e3622', leg='#3e4440', leg_far='#30362f', hair='#5a3a22', hatCol='#4a5a44', capW='#4a5a44', cap_sh='#3a4a36', stripe='#3a4a36', brim='#3a4a36'),
     skin='#f0bc94', skin_sh='#d29a72', sleeve='#6a4a30', sleeve_dk='#4e3622', sleeve_f=0.92, sleeve_w=1.45,
     hair='#5a3a22', hair_dk='#3a2414', hair_lt='#7a5638', stache='#5a3a22', stache_kind='droop', beard=None, glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#3a2a1c', boot_dk='#22180e', nose=(0.22, 0.21), nose_col='#e89a76', eye=(0.30, 0.34), belt=None)
for st, bc in (('vizinho', '#3e4440'), ('robert', '#3a2a1c'), ('menino', '#3a566e'), ('policial_annan', '#141826')):
    EC.C5.BELT[st] = (bc, bc)
ELENCO = ['robert', 'mae', 'irma', 'menino', 'policial_annan', 'vizinho']

# ---- correções (Waite: "personagens estranhos"): sem fivela/braguilha em vestido, avental e macacão; sem vincos soltos nas mangas;
# mãos de criança menores
EC.C5.SEM_CINTO.update({'mae', 'irma', 'menino'})
EC.C5.SEM_VINCO.update(ELENCO)
for _n, _k in (('menino', 0.78), ('irma', 0.86)):
    EC.ES2.CAST[_n]['hand_k'] = _k
