"""Elenco das ABÓBORAS DIFAMADORAS (Clamart, 1875). Importar DEPOIS de corpo_v5. Mesmo padrão do elenco do canal."""
import elenco_carne as EC
import elad_style as ES2

novo = EC.novo

# 1) SEU BERNARD: horticultor de Clamart, baixinho e redondo, bigode grosso, chapéu de palha, bata azul de camponês francês
novo('bernard', 'griffin', 'palha', 'shirt', 1.22, pb=0.10,
     body=dict(R=0.104, TH=0.27, LL=0.20),
     tipo=dict(glute=1.15, thigh=1.10, calf=1.00, waist=0.02, chest=0.04, lumbar=0.10, sag=0.12),
     c=dict(skin='#f2b690', skin_sh='#d6946c', vest='#3d6fb8', vest_sh='#2c548e', leg='#7a6a52', leg_far='#625440', hair='#3a2a22'),
     skin='#f2b690', skin_sh='#d6946c', sleeve='#3d6fb8', sleeve_dk='#2c548e', sleeve_f=0.92, sleeve_w=1.45,
     hair='#3a2a22', hair_dk='#22170f', hair_lt='#5e4636', stache='#3a2a22', stache_kind='walrus', beard='stubble', glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#6a4a2a', boot_dk='#4a3018',
     nose=(0.24, 0.21), nose_col='#ee9a76', eye=(0.30, 0.34), belt=None, cap_dy=0.0)

# 2) A TESTEMUNHA "PRESTATIVA": magrelo, cabelo de cachinhos, camisa amarela, cara de inocente (orelhas de abano no nariz grande)
novo('testemunha', 'cutlar', 'none', 'shirt', 0.80, pb=0.0,
     body=dict(R=0.100, TH=0.30, LL=0.25),
     tipo=dict(glute=0.80, thigh=0.85, calf=0.88, waist=0.10, chest=0.00, lumbar=0.12),
     c=dict(skin='#f7caa6', skin_sh='#dda884', vest='#f2c33a', vest_sh='#d0a020', leg='#5a5a6a', leg_far='#484856', hair='#c86a2a'),
     skin='#f7caa6', skin_sh='#dda884', sleeve='#f2c33a', sleeve_dk='#d0a020', sleeve_f=0.92, sleeve_w=1.40,
     hair='#c86a2a', hair_dk='#8e4614', hair_lt='#ea944e', stache_kind='none', beard=None, glasses=False, hairdo='cap', freckles=True,
     hat_on=False, shorts=False, sock=False, laces=False, boot='#4a3428', boot_dk='#2e1e16',
     nose=(0.20, 0.22), nose_col='#f3a080', eye=(0.30, 0.37), belt=None)
EC.CB.SPEC['testemunha'] = dict(EC.CB.SPEC['pickett'], curls=True, hl=0.40, nape=-0.36, vol=1.20)

# 3) O JUIZ: velho, careca com coroa de cabelo branco, toga preta (beca), cara séria, óculos
novo('juiz', 'griffin', 'none', 'suit', 1.20, pb=0.12,
     body=dict(R=0.106, TH=0.28, LL=0.20),
     tipo=dict(glute=1.00, thigh=1.00, calf=0.95, waist=0.00, chest=0.02, lumbar=0.05, sag=0.20),
     c=dict(skin='#ffd6c0', skin_sh='#ecb49a', vest='#1e1c22', vest_sh='#121014', leg='#1e1c22', leg_far='#141216', hair='#8e8e96'),
     skin='#ffd6c0', skin_sh='#ecb49a', sleeve='#1e1c22', sleeve_dk='#3a3640', sleeve_f=0.95, sleeve_w=1.6,
     hair='#8e8e96', hair_dk='#66666e', hair_lt='#b4b4bc', stache='#9a9aa2', stache_kind='brush', beard=None, glasses=False, hairdo='cap', fringe=-0.65, fringe_amp=0.3,
     hat_on=False, shorts=False, sock=False, laces=False, boot='#141216', boot_dk='#0a090b',
     nose=(0.22, 0.20), nose_col='#f2a88e', eye=(0.28, 0.33), belt=None)

# 4) O ADVOGADO DE DEFESA: comprido e empertigado, beca preta, cabelo lambido, bigode fino encerado
novo('advogado', 'pickett', 'none', 'suit', 0.84, pb=-0.02,
     body=dict(R=0.096, TH=0.31, LL=0.26),
     tipo=dict(glute=0.95, thigh=0.90, calf=0.95, waist=0.12, chest=0.10, lumbar=0.40),
     c=dict(skin='#f0c09a', skin_sh='#d49e78', vest='#22202a', vest_sh='#16141c', leg='#22202a', leg_far='#16141c', hair='#1a1414'),
     skin='#f0c09a', skin_sh='#d49e78', sleeve='#22202a', sleeve_dk='#3a3644', sleeve_f=0.95, sleeve_w=1.6,
     hair='#1a1414', hair_dk='#0a0808', hair_lt='#3a3030', stache='#1a1414', stache_kind='droop', beard=None, glasses=False, hairdo='cap',
     hat_on=False, shorts=False, sock=False, laces=False, boot='#141216', boot_dk='#0a090b',
     nose=(0.16, 0.24), nose_col='#e89a76', eye=(0.30, 0.36), belt=None, fringe=-0.6, fringe_amp=0.3)
EC.CB.SPEC['advogado'] = dict(EC.CB.SPEC['hornby'])
EC.CB.SPEC['juiz'] = dict(EC.CB.SPEC['hornby'], hl=0.30, vol=1.06)          # pouco cabelo, grisalho, penteado para trás                   # cabelo lambido (não cacheado)
for st in ('juiz', 'advogado'):                                        # beca preta até o tornozelo (vestido longo preto) + cinto preto escondido
    EC.C5.BELT[st] = ('#1e1c22', '#1e1c22')
    ES2.ES.STYLE[st].update(saia_longa=True, saia='#1e1c22', saia_dk='#3a3644')

ELENCO = ['bernard', 'testemunha', 'juiz', 'advogado']
