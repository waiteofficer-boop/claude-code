"""CABEÇA v4: crânio, depois máscara do rosto, depois pescoço. Importar DEPOIS de elad_style, corpo_v3, cabelo_v3, perfil_v3.

Regras (revisão do Waite):
  - crânio: esfera achatada dos lados; o rosto é uma máscara na frente, a mandíbula forma um ovo LARGO embaixo (não pontudo);
  - linha dos olhos no MEIO da cabeça inteira (topo do crânio ao queixo);
  - testa de pele visível (~13% da altura da cabeça) entre a franja e as sobrancelhas; a franja cai em mechas, sem touca;
  - sobrancelha na pele da testa, logo acima do aro dos óculos;
  - orelha entre a linha da sobrancelha e a base do nariz, fora dos óculos; a haste vai até ela;
  - óculos dentro da largura do rosto;
  - boca com espaço: ~20% da altura da cabeça entre o bigode e o queixo;
  - pescoço visível (~1/3 da largura da cabeça) entre o queixo e a gola; de perfil sai do tronco inclinado para a frente.
Medidas do rosto em raios da esfera ANTES do oval (vy: + para cima).
"""
import math
import elad_style as ES2
import personagem as PG
import estilos as ES
import cabelo_v3 as CB

S = PG.S
GAP = 0.24                     # pescoço visível entre o queixo e o topo do tronco, em raios

# ---- 1) proporções do crânio e posições do rosto (todo o elenco)
FACE = dict(ear_x=1.00, ear_y=0.06, ear_r=(0.18, 0.24), brow_vy=0.44, brow_u=0.46, eye_vy0=0.0, eye_u=0.42,
            nose_vy=-0.34, stache_vy=-0.50, mouth_vy=-0.58, temple_len=0.30)
ES2._DEF.update(FACE)
HEADS = {                      # sx, sy_top, sy_bot: mais largo e mais curto embaixo (ovo largo, não bolota)
    'elad': (1.04, 1.00, 1.22), 'cutlar': (0.96, 1.02, 1.30), 'griffin': (1.06, 1.00, 1.20),
    'pickett': (0.96, 1.02, 1.28), 'hornby': (1.04, 1.00, 1.24), 'kaiser': (1.06, 1.00, 1.24),
}
ES2._DEF['head'] = dict(sx=1.04, sy_top=1.00, sy_bot=1.22, jawb=0.08)
for st, (sx, st_, sb) in HEADS.items():
    c = ES2.CAST.setdefault(st, {})
    c['head'] = dict(sx=sx, sy_top=st_, sy_bot=sb, jawb=0.08)      # jawb: a mandíbula alarga a metade de baixo
    c['neck'] = sb - 0.68 + GAP
ES2.CAST['elad'].update(eye_vy=-0.06, lens_u=0.46, lens_r=(0.40, 0.36), brow_vy=0.40)
if 'teeth_vy' in ES2.CAST.get('kaiser', {}):
    ES2.CAST['kaiser']['teeth_vy'] = -0.86

# ---- 2) cabelo: linha do cabelo alta (testa de pele), mechas curtas da franja, menos volume (sem touca)
RAISE = {'elad': (0.86, 0.22, 1.07, 0.09), 'cutlar': (0.70, 0.16, 1.07, 0.06), 'griffin': (0.72, 0.20, 1.07, 0.06),
         'pickett': (0.74, 0.22, 1.10, 0.06), 'hornby': (0.74, 0.20, 1.06, 0.05)}
CB.SPEC['elad']['front'] = [(-0.85, 0.10, 0.30), (-0.42, 0.18, 0.34), (0.02, 0.14, 0.30), (0.38, 0.20, 0.36), (0.86, 0.10, 0.30)]
for st, (hl, temple, vol, dep) in RAISE.items():
    if st == 'elad':
        CB.SPEC[st].update(hl=0.92, temple=temple, vol=vol); continue
    sp = CB.SPEC[st]
    sp['hl'], sp['temple'], sp['vol'] = hl, temple, vol
    sp['front'] = [(c, min(d, dep + 0.04 * (k % 2)), w) for k, (c, d, w) in enumerate(sp['front'])]


# ---- 3) topete: mecha que nasce do redemoinho (alto, atrás) e faz o gancho para a frente
def elad_curl_v4(head_c, hth, htilt, bo, P):
    R = PG.R
    cx, cy = head_c
    a = PG.face_yaw(hth)
    sa = math.sin(a)
    dr = -1.0 if sa < -0.15 else 1.0                  # o gancho vai para o lado em que ele olha (de frente: o lado de sempre)
    sp = P.get('spike', 0.0)
    flick = 1 + 0.6 * sp + P.get('curl_up', 0.0)
    lag = P.get('curl_lag', 0.0)
    top = cy - 1.03 * R * CB.SPEC['elad']['vol']
    ox = cx - dr * 0.10 * R * abs(sa)                 # de perfil a raiz fica no alto de trás (redemoinho)
    shp = [(-0.30, 0.10), (-0.31, -0.10), (-0.20, -0.28), (0.02, -0.38), (0.26, -0.35), (0.38, -0.22), (0.36, -0.08),
           (0.27, -0.14), (0.22, -0.23), (0.08, -0.25), (-0.06, -0.16), (0.06, 0.10)]
    pts = []
    for u, v in shp:
        h = -min(0.0, v)                              # altura acima do topo (para o atraso e o arrepio)
        x = ox + dr * u * R + lag * R * 0.55 * h / 0.38
        y = top + v * R * (flick if v < 0 else 1.0)
        pts.append(PG.rot_about((x, y), head_c, htilt))
    pts = bo.wob(pts, 0.6, True)
    import sif
    grp = sif.group([ES2._rx(pts, ES2.HAIR), ES2._rx([(x + 0.04 * R, y + 0.03 * R) for x, y in pts], ES2.HAIR_DK, blend=13, invert=True)], desc='topete', blend=0)
    return [grp, ES2._ox(pts, ES2.LINE, 0.009 * S, loop=True)]


CB.elad_curl = elad_curl_v4


# ---- 4) pescoço: cilindro de pele entre o tronco e o queixo (desenhado antes da gola e do lenço)
_of_prev = ES.outfit_front


def neck_layers(body_pt, bo):
    P = ES2.CURP
    R = PG.R
    l, _ = body_pt(-math.pi / 2, 1.0)
    r, _ = body_pt(math.pi / 2, 1.0)
    base = ((l[0] + r[0]) / 2, (l[1] + r[1]) / 2)
    hc = (base[0] + P.get('head_dx', 0.0), base[1] - 0.68 * R + P.get('head_dy', 0.0))
    w = ES2.HEAD['sx'] * R / 3.0
    nb = (base[0], base[1] + 0.10 * R)
    nt = (hc[0], hc[1] + 0.60 * R)
    dx, dy = nt[0] - nb[0], nt[1] - nb[1]
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L * w, dx / L * w                  # perpendicular ao eixo do pescoço
    poly = [(nt[0] + px, nt[1] + py), (nb[0] + px * 1.10, nb[1] + py * 1.10), (nb[0] - px * 1.10, nb[1] - py * 1.10), (nt[0] - px, nt[1] - py)]
    poly = bo.wob(poly, 0.5, True)
    chin = ES2.HEAD['sy_bot'] * R
    ux, uy = -dx / L, -dy / L                         # do topo do pescoço para baixo, ao longo do eixo
    sl = chin - 0.60 * R + 0.10 * R                   # sombra do queixo: do topo até um pouco abaixo do queixo
    shd = [(nt[0] + px, nt[1] + py), (nt[0] - px, nt[1] - py), (nt[0] - px + ux * sl, nt[1] - py + uy * sl), (nt[0] + px + ux * sl, nt[1] + py + uy * sl)]
    out = [ES2._reg0(poly, ES2.SKIN, desc='pescoco'), ES2._reg0(shd, ES2.SKIN_SH, desc='pescoco_sombra'),
           ES2._out0([poly[0], poly[1]], ES2.LINE, 0.009 * S), ES2._out0([poly[3], poly[2]], ES2.LINE, 0.009 * S)]
    return out


def outfit_front_v4(kind, body_pt, bo, lw):
    out = _of_prev(kind, body_pt, bo, lw)
    if ES2.CURP.get('style') in ES2.CAST and not ES2.CURP.get('so_cabeca'):
        out = neck_layers(body_pt, bo) + out
    return out


ES.outfit_front = outfit_front_v4

# ---- 5) de perfil o pescoço sai do tronco inclinado para a frente: a cabeça vai à frente do tronco
FWD = 0.34
_draw_prev = PG.draw


def draw_v4(P, seed):
    if P.get('style') in ES2.CAST:
        ES2._set_cast(P['style'])
        hth = math.radians(P.get('hth', P['th']))
        P = dict(P, head_dx=P.get('head_dx', 0.0) + FWD * math.sin(PG.face_yaw(hth)) * PG.R)
    return _draw_prev(P, seed)


PG.draw = draw_v4


# ---- 6) mandíbula: a metade de baixo do rosto alarga (ovo LARGO embaixo, não bolota)
_xf_prev = ES2.xf


def xf_v4(pts):
    jb = ES2.HEAD.get('jawb', 0.0) if ES2.XF else 0.0
    o = _xf_prev(pts)
    if not jb:
        return o
    cx, cy = ES2.XF['c']
    R = PG.R
    return [(cx + (x - cx) * (1 + jb * math.sin(math.pi * 0.85 * min(1.0, max(0.0, (y0 - cy) / R)))), y) for (x, y), (x0, y0) in zip(o, pts)]


ES2.xf = xf_v4


# ---- 7) chapéus sentam um pouco mais alto: a testa e a sobrancelha aparecem embaixo da aba (a sobrancelha atua)
HAT_UP = {'cutlar': 0.18, 'griffin': 0.18, 'pickett': 0.18, 'hornby': 0.12, 'kaiser': 0.08}
_hat_prev = ES.hat_layers


def hat_layers_v4(kind, head_c, hth, htilt, P, bo, lw):
    dh = HAT_UP.get(P.get('style'), 0.0) * PG.R
    return _hat_prev(kind, (head_c[0], head_c[1] - dh), hth, htilt, P, bo, lw) + ES2.CURP.pop('_brows', [])


ES.hat_layers = hat_layers_v4
for st in HAT_UP:
    ES2.CAST.setdefault(st, {})['hat_clamp'] = 0.95 + HAT_UP[st]
    ES2.CAST[st]['brows_over_hat'] = True
