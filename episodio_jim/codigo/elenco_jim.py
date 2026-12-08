"""Elenco de O CACHORRO QUE MORREU EM 1896 E CONTINUA TRABALHANDO (Station Jim, Slough, 1894-1896).
O carregador (sem nome nas fontes) e o guarda de Paddington. Mesmo padrão do elenco do canal (elenco_carne.novo)."""
import elenco_carne as EC
import elenco_collie                 # correções do elenco (sem fivela em vestido, sem vincos soltos)
novo = EC.novo

# O CARREGADOR da GWR: troncudo, bigode de morsa, boné da GWR, colete, mangas arregaçadas, mãos grandes
novo('carregador', 'griffin', 'flatcap', 'vest', 1.55, pb=0.26, body=dict(R=0.104, TH=0.28, LL=0.21, AW=0.032),
     c=dict(skin='#f0b890', skin_sh='#d29670', vest='#3a322c', vest_sh='#28221e', leg='#2e3240', leg_far='#232632', hair='#9a948a', hatCol='#262c3e', capW='#2a3044', cap_sh='#1c2030', stripe='#1c2030', brim='#1a1e2c'),
     skin='#f0b890', skin_sh='#d29670', sleeve='#efe6d2', sleeve_dk='#d2c6ac', sleeve_f=0.50, sleeve_w=1.55,
     hair='#9a948a', hair_dk='#6e6a62', hair_lt='#c4beb4', stache='#8a6a50', stache_kind='walrus', beard=None, beard_col='#8a6a50', beard_dk='#5e4634',
     glasses=False, hairdo='cap', hat_on=True, shorts=False, sock=False, laces=False, boot='#1e1814', boot_dk='#100c0a',
     nose=(0.22, 0.20), nose_col='#e8926c', eye=(0.30, 0.34), belt=None)
EC.ES2.CAST['carregador']['hand_k'] = EC.ES2.CAST['carregador']['hand_k'] * 1.30          # mãos grandes
# rosto próprio (prova 2): mais velho e largo, rosto QUADRADO, olhos pequenos e simpáticos, bochecha vermelha, bigodão de morsa igual em todas as vistas
EC.ES2.CAST['carregador'].update(head=dict(sx=1.22, sy_top=0.90, sy_bot=1.02), eye=(0.15, 0.16), eye_u=0.36, eye_vy0=0.02, stache_sc=1.30,
                                 brow='#8a8478', brow_w=1.35, brow_vy=0.30, nose=(0.24, 0.20), nose_col='#e0785a', hair='#9a948a', stache='#8a6a50')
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
# rosto próprio do guarda: COMPRIDO e fino, sobrancelha baixa e franzida, boca de linha reta (cara fechada)
EC.ES2.CAST['guarda'].update(head=dict(sx=0.80, sy_top=1.10, sy_bot=1.50), eye=(0.14, 0.17), eye_u=0.34, brow='#1a1210', brow_w=1.6, brow_vy=0.24,
                             nose=(0.13, 0.26), mouth_vy=-0.78, stache_vy=-0.62)
# FIGURANTES de 1890: a dama de chapéu de plumas, dois meninos de suspensório e boné de jornaleiro, passageiros de cartola e de touca
novo('dama', 'cutlar', 'bowler', 'blouse', 0.86, pb=0.0, body=dict(R=0.096, TH=0.29, LL=0.25),
     c=dict(skin='#f6caa8', skin_sh='#daa886', vest='#6a3a5a', vest_sh='#4e2a42', leg='#6a3a5a', leg_far='#4e2a42', hair='#5a3420', hatCol='#3a2a3a'),
     skin='#f6caa8', skin_sh='#daa886', sleeve='#6a3a5a', sleeve_dk='#4e2a42', sleeve_f=0.92, sleeve_w=1.45,
     hair='#5a3420', hair_dk='#3a2010', hair_lt='#7a5038', stache_kind='none', beard=None, glasses=False, hairdo='cap', lashes=True,
     hat_on=True, shorts=False, sock=False, laces=False, boot='#2a1a1a', boot_dk='#160c0c', nose=(0.14, 0.17), nose_col='#f0a080', eye=(0.22, 0.26), belt=None,
     style_extra=dict(hair_style='bun', lashes=True, saia_longa=True, saia='#6a3a5a', saia_dk='#4e2a42', avental=None, plumas=True))
for _i, (_n, _cap, _cam) in enumerate((('menino1', '#6a5a48', '#e8dcc4'), ('menino2', '#4a4e5a', '#c8d4dc'))):
    novo(_n, 'cutlar', 'flatcap', 'farm', 0.80, pb=0.0, body=dict(R=0.110, TH=0.16, LL=0.13, LA=0.085, AW=0.018),
         c=dict(skin='#f6caa8', skin_sh='#daa886', vest=_cam, vest_sh='#bcb09a', leg='#4a3e34', leg_far='#3a3028', hair='#7a4a2a', hatCol=_cap, capW=_cap, cap_sh='#3a342c', stripe='#3a342c', brim='#2a2420'),
         skin='#f6caa8', skin_sh='#daa886', sleeve=_cam, sleeve_dk='#bcb09a', sleeve_f=0.92, sleeve_w=1.35,
         hair='#7a4a2a', hair_dk='#4a2a14', hair_lt='#9a6a44', stache_kind='none', beard=None, glasses=False, hairdo='cap', freckles=(_i == 0),
         hat_on=True, shorts=False, sock=True, laces=False, boot='#3a2a1c', boot_dk='#22180e', nose=(0.13, 0.13), nose_col='#f4a888', eye=(0.26, 0.30), belt=None)
    EC.ES2.CAST[_n]['hand_k'] = 0.80
novo('cartola', 'griffin', 'tophat', 'suit', 1.05, pb=0.08, body=dict(R=0.100, TH=0.29, LL=0.24),
     c=dict(skin='#f0c0a0', skin_sh='#d29e7e', vest='#2a2a32', vest_sh='#1a1a22', leg='#3a3a44', leg_far='#2a2a34', hair='#b0aaa0', hatCol='#1a1a1e'),
     skin='#f0c0a0', skin_sh='#d29e7e', sleeve='#2a2a32', sleeve_dk='#1a1a22', sleeve_f=0.92, sleeve_w=1.40,
     hair='#b0aaa0', hair_dk='#7a746c', hair_lt='#d8d2ca', stache='#b0aaa0', stache_kind='droop', beard='chops', beard_col='#b0aaa0', glasses=False, hairdo='cap',
     hat_on=True, shorts=False, sock=False, laces=False, boot='#141416', boot_dk='#08080a', nose=(0.20, 0.20), nose_col='#e89a7a', eye=(0.20, 0.22), belt=None)
novo('touca', 'cutlar', 'none', 'blouse', 0.88, pb=0.0, body=dict(R=0.098, TH=0.28, LL=0.24),
     c=dict(skin='#f4c8a6', skin_sh='#d8a684', vest='#3e5a4a', vest_sh='#2e4438', leg='#3e5a4a', leg_far='#2e4438', hair='#8a8a8a'),
     skin='#f4c8a6', skin_sh='#d8a684', sleeve='#3e5a4a', sleeve_dk='#2e4438', sleeve_f=0.92, sleeve_w=1.45,
     hair='#8a8a8a', hair_dk='#5a5a5a', hair_lt='#b0b0b0', stache_kind='none', beard=None, glasses=True, hairdo='cap', lashes=True,
     hat_on=False, shorts=False, sock=False, laces=False, boot='#2a1a1a', boot_dk='#160c0c', nose=(0.15, 0.16), nose_col='#f0a080', eye=(0.22, 0.26), belt=None,
     style_extra=dict(hair_style='bun', lashes=True, saia_longa=True, saia='#3e5a4a', saia_dk='#2e4438', avental=None, touca=True))
EC.C5.SEM_CINTO.update({'dama', 'touca', 'menino1', 'menino2'})
EC.C5.SEM_VINCO.update({'dama', 'touca', 'menino1', 'menino2', 'cartola'})
for _n in ('dama', 'touca'):
    EC.C5.BELT[_n] = (__import__('estilos').STYLE[_n]['c']['vest'], __import__('estilos').STYLE[_n]['c']['vest'])
ELENCO = ['carregador', 'guarda']
for _n, _hd, _ey in (('dama', dict(sx=0.92, sy_top=1.02, sy_bot=1.30), (0.15, 0.20)), ('touca', dict(sx=1.10, sy_top=0.96, sy_bot=1.10), (0.13, 0.15)),
                     ('cartola', dict(sx=0.95, sy_top=1.00, sy_bot=1.42), (0.13, 0.14)), ('menino1', dict(sx=1.06, sy_top=1.02, sy_bot=1.06), (0.20, 0.24)),
                     ('menino2', dict(sx=0.98, sy_top=1.05, sy_bot=1.14), (0.17, 0.21))):
    EC.ES2.CAST[_n].update(head=_hd, eye=_ey, eye_u=0.34)
EC.ES2.CAST['cartola'].update(brow='#d8d2ca', brow_w=1.4)
EC.ES2.CAST['menino2'].update(brow='#4a2a14', brow_w=1.2)
FIGURANTES = ['dama', 'menino1', 'menino2', 'cartola', 'touca']


# ---- acessórios desenhados por cima (post) ou por trás (pre) da figura: plumas no chapéu da dama, touca da senhora, apito do guarda
import math as _m
import personagem as _PG


def _R():
    return EC.ES2.R_()


def plumas(lim, P, tl):
    """chapéu-coco da dama vira chapéu de plumas: fita e 3 plumas curvas que balançam"""
    hx, hy = lim['head']; R = _R()
    top = hy - 1.30 * R
    sw = 0.06 * R * _m.sin(tl * 5.0)
    out = [_PG.outline([(hx - 0.62 * R, top + 0.30 * R), (hx + 0.62 * R, top + 0.30 * R)], '#c8a0c8', 0.12 * R)]
    for j, (dx, L, col) in enumerate(((-0.30, 1.05, '#f4ece8'), (-0.05, 1.25, '#d8b8e0'), (0.22, 0.95, '#b48ac0'))):
        b = (hx + dx * R, top + 0.10 * R)
        tip = (b[0] - (0.55 + 0.1 * j) * R + sw, b[1] - L * R)
        mid = ((b[0] + tip[0]) / 2 + 0.25 * R, (b[1] + tip[1]) / 2)
        lf = [b, (mid[0] + 0.16 * R, mid[1]), tip, (mid[0] - 0.12 * R, mid[1] + 0.10 * R)]
        out += [_PG.region(lf, col), _PG.outline(lf + [lf[0]], '#1c1514', 0.035 * R), _PG.outline([b, mid, tip], '#8a6a8a', 0.020 * R)]
    return out


def touca_tras(lim, P, tl):
    hx, hy = lim['head']; R = _R()
    e = _PG.ellipse(hx, hy - 0.10 * R, 1.30 * R, 1.30 * R, 40)
    return [_PG.region(e, '#2e3a34'), _PG.outline(e + [e[0]], '#1c1514', 0.04 * R)]


def touca_frente(lim, P, tl):
    hx, hy = lim['head']; R = _R()
    aba = [(hx + 1.25 * R * _m.cos(a), hy - 0.10 * R - 1.25 * R * _m.sin(a)) for a in [_m.pi * (0.05 + 0.9 * i / 20) for i in range(21)]]
    laco = [(hx - 0.20 * R, hy + 1.05 * R), (hx, hy + 0.95 * R), (hx + 0.20 * R, hy + 1.05 * R), (hx, hy + 1.00 * R)]
    return [_PG.outline(aba, '#1c1514', 0.30 * R), _PG.outline(aba, '#3e5a4a', 0.22 * R),
            _PG.region(laco, '#b03a3a'), _PG.outline(laco + [laco[0]], '#1c1514', 0.03 * R)]


def apito(lim, P, tl, mao='R'):
    """apito de metal preso no bolso por uma corrente (na mão quando apita)"""
    m = 260.0
    h = lim[mao]['hand'] if P.get('apita') else (lim['R']['sh'][0] * 0.6 + lim['L']['sh'][0] * 0.4, lim['R']['sh'][1] + 0.16 * m)
    cx, cy = h
    body = _PG.ellipse(cx, cy, 0.035 * m, 0.020 * m, 16)
    out = [_PG.region(body, '#c8c8cc'), _PG.outline(body + [body[0]], '#1c1514', 3.0)]
    if not P.get('apita'):
        out.append(_PG.outline([(cx + 0.03 * m, cy), (cx + 0.10 * m, cy + 0.10 * m)], '#d8b048', 3.0))
    return out


def bolsinha(lim, P, tl, mao='R'):
    hx, hy = lim[mao]['hand']; R = _R()
    alca = [(hx - 0.10 * R, hy), (hx, hy - 0.15 * R), (hx + 0.10 * R, hy)]
    b = [(hx - 0.28 * R, hy + 0.10 * R), (hx + 0.28 * R, hy + 0.10 * R), (hx + 0.22 * R, hy + 0.55 * R), (hx - 0.22 * R, hy + 0.55 * R)]
    return [_PG.outline(alca, '#1c1514', 0.05 * R), _PG.region(b, '#3a2030'), _PG.outline(b + [b[0]], '#1c1514', 0.04 * R),
            _PG.region(_PG.ellipse(hx, hy + 0.14 * R, 0.05 * R, 0.05 * R, 10), '#d8b048')] + plumas(lim, P, tl)


def cesta(lim, P, tl, mao='L'):
    hx, hy = lim[mao]['hand']; R = _R() * 2.0
    alca = [(hx - 0.30 * R, hy + 0.25 * R)] + [(hx + 0.30 * R * _m.cos(a), hy + 0.25 * R - 0.40 * R * _m.sin(a)) for a in [_m.pi * i / 10 for i in range(11)]][::-1]
    b = [(hx - 0.42 * R, hy + 0.22 * R), (hx + 0.42 * R, hy + 0.22 * R), (hx + 0.32 * R, hy + 0.75 * R), (hx - 0.32 * R, hy + 0.75 * R)]
    o = [_PG.outline(alca, '#1c1514', 0.07 * R), _PG.outline(alca, '#a07a44', 0.04 * R), _PG.region(b, '#b88a50'), _PG.outline(b + [b[0]], '#1c1514', 0.04 * R)]
    for j in range(1, 4):
        y = hy + 0.22 * R + j * 0.13 * R
        o.append(_PG.outline([(hx - 0.40 * R + 0.02 * j * R, y), (hx + 0.40 * R - 0.02 * j * R, y)], '#7a5a30', 0.02 * R))
    o.append(_PG.region([(hx - 0.30 * R, hy + 0.22 * R), (hx + 0.30 * R, hy + 0.22 * R), (hx, hy + 0.05 * R)], '#f2ece0'))
    return o


def sobrecasaca(lim, P, tl):
    """aba da sobrecasaca até o joelho, por trás das pernas; colarinho alto branco; bengala na mão direita"""
    R = _R()
    hpR, hpL = lim['R']['hp'], lim['L']['hp']; knR, knL = lim['R']['kn'], lim['L']['kn']
    xs = [hpR[0], hpL[0], knR[0], knL[0]]
    x0, x1 = min(xs) - 0.95 * R, max(xs) + 0.95 * R
    y0 = min(hpR[1], hpL[1]) - 0.60 * R; y1 = max(knR[1], knL[1]) + 0.25 * R
    aba = [(x0 + 0.10 * R, y0), (x1 - 0.10 * R, y0), (x1, y1), ((x0 + x1) / 2 + 0.05 * R, y1 - 0.05 * R), (x0, y1)]
    return [_PG.region(aba, '#2c2c3a'), _PG.outline(aba + [aba[0]], '#1c1514', 0.045 * R),
            _PG.outline([((x0 + x1) / 2, y0 + 0.10 * R), ((x0 + x1) / 2 + 0.03 * R, y1 - 0.08 * R)], '#0e0e14', 0.03 * R)]


def colarinho_bengala(lim, P, tl):
    R = _R(); hx, hy = lim['head']
    col = [(hx - 0.42 * R, hy + 1.42 * R), (hx + 0.42 * R, hy + 1.42 * R), (hx + 0.34 * R, hy + 1.68 * R), (hx - 0.34 * R, hy + 1.68 * R)]
    h = lim['R']['hand']; G_ = max(lim['R']['foot'][1], lim['L']['foot'][1])
    o = [_PG.region(col, '#f4f0e6'), _PG.outline(col + [col[0]], '#1c1514', 0.035 * R),
         _PG.outline([(h[0], h[1] - 0.10 * R), (h[0] + 0.15 * R, G_)], '#1c1514', 0.12 * R), _PG.outline([(h[0], h[1] - 0.10 * R), (h[0] + 0.15 * R, G_)], '#5a3a22', 0.07 * R),
         _PG.region(_PG.ellipse(h[0], h[1] - 0.12 * R, 0.10 * R, 0.07 * R, 12), '#d8b048')]
    return o


PROPS = dict(dama=dict(post=bolsinha), touca=dict(pre=touca_tras, post=lambda lim, P, tl: touca_frente(lim, P, tl) + cesta(lim, P, tl)), guarda=dict(post=apito),
             cartola=dict(pre=sobrecasaca, post=colarinho_bengala))
# poses próprias: onde vai cada mão (fração entre ombro e quadril; 'lado' = palma virada pra coxa)
POSE_MAOS = dict(dama=dict(R=('cintura_frente', 'fist'), L=('lado', 'lado')), touca=dict(L=('frente', 'fist'), R=('lado', 'lado')),
                 guarda=dict(R=('costas', 'fist'), L=('costas', 'fist')), cartola=dict(R=('bengala', 'fist'), L=('lado', 'lado')))
