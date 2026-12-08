"""Elenco de O CACHORRO QUE MORREU EM 1896 E CONTINUA TRABALHANDO (Station Jim, Slough, 1894-1896).
O carregador (sem nome nas fontes) e o guarda de Paddington. Mesmo padrão do elenco do canal (elenco_carne.novo)."""
import elenco_carne as EC
import elenco_collie                 # correções do elenco (sem fivela em vestido, sem vincos soltos)
novo = EC.novo

# O CARREGADOR da GWR: troncudo, bigode de morsa, boné da GWR, colete, mangas arregaçadas, mãos grandes
novo('carregador', 'griffin', 'officer', 'vest', 1.20, pb=0.10, body=dict(R=0.104, TH=0.28, LL=0.22),
     c=dict(skin='#f0b890', skin_sh='#d29670', vest='#3a322c', vest_sh='#28221e', leg='#2e3240', leg_far='#232632', hair='#6a4426', hatCol='#262c3e'),
     skin='#f0b890', skin_sh='#d29670', sleeve='#efe6d2', sleeve_dk='#d2c6ac', sleeve_f=0.50, sleeve_w=1.55,
     hair='#6a4426', hair_dk='#45291a', hair_lt='#94673e', stache='#6a4426', stache_kind='walrus', beard=None, beard_col='#6a4426', beard_dk='#45291a',
     glasses=False, hairdo='cap', hat_on=True, shorts=False, sock=False, laces=False, boot='#1e1814', boot_dk='#100c0a',
     nose=(0.22, 0.20), nose_col='#e8926c', eye=(0.30, 0.34), belt=None)
EC.ES2.CAST['carregador']['hand_k'] = EC.ES2.CAST['carregador']['hand_k'] * 1.30          # mãos grandes
# O GUARDA de Paddington: alto e magro, farda azul-escura, quepe, apito, cara fechada
novo('guarda', 'cutlar', 'officer', 'suit', 0.74, pb=0.0, body=dict(R=0.090, TH=0.35, LL=0.32),
     tipo=dict(glute=0.75, thigh=0.80, calf=0.85, waist=0.12, chest=0.00, lumbar=0.08),
     c=dict(skin='#eec0a0', skin_sh='#d09e7e', vest='#1e2440', vest_sh='#141a30', leg='#1e2440', leg_far='#141a30', hair='#2a1e14', hatCol='#1e2440'),
     skin='#eec0a0', skin_sh='#d09e7e', sleeve='#1e2440', sleeve_dk='#141a30', sleeve_f=0.92, sleeve_w=1.35,
     hair='#2a1e14', hair_dk='#140c08', hair_lt='#4a3428', stache='#2a1e14', stache_kind='brush', beard=None, glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#121216', boot_dk='#08080a', nose=(0.16, 0.24), nose_col='#e0957a', eye=(0.30, 0.36), belt=None, cuff_gold='#d8b048')
for st, bc in (('carregador', '#2e3240'), ('guarda', '#141a30')):
    EC.C5.BELT[st] = (bc, '#d8b048')
EC.C5.SEM_VINCO.update({'carregador', 'guarda'})
ELENCO = ['carregador', 'guarda']
