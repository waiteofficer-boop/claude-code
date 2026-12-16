"""Waite: "deixa a cabeça do jeito antigo". Importar DEPOIS de elad_style, corpo_v3, cabelo_v3, perfil_v3 (SEM cabeca_v4/v5).
A cabeça, o rosto e o cabelo voltam a ser os de antes; ficam só:
  - pescoço curto e visível (cilindro de pele ~1/3 da cabeça) entre o queixo e a gola;
  - de costas o cabelo tem um pouco mais de volume (a cabeça de costas parecia pequena).
"""
import math
import elad_style as ES2
import personagem as PG
import estilos as ES
import cabelo_v3 as CB

S = PG.S
GAP = 0.08
ES2.CAST['elad']['head'] = dict(sx=1.06, sy_top=1.00, sy_bot=1.08)     # Waite: cabeça do Elad mais redonda
GAPS = {'elad': 0.14}
for _st, _sx in (('cutlar', 1.03), ('griffin', 1.07), ('pickett', 1.03), ('hornby', 1.05), ('kaiser', 1.08)):   # Waite: o mesmo nos outros 5
    ES2.CAST[_st]['head'] = dict(sx=_sx, sy_top=1.00, sy_bot=1.10)
    GAPS[_st] = 0.14                                                    # e um pouco mais alta (não achatada no corpo)
for st in ('elad', 'cutlar', 'griffin', 'pickett', 'hornby', 'kaiser'):
    ES2._set_cast(st)
    ES2.CAST.setdefault(st, {})['neck'] = ES2.HEAD['sy_bot'] - 0.68 + GAPS.get(st, GAP)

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
    px, py = -dy / L * w, dx / L * w
    poly = bo.wob([(nt[0] + px, nt[1] + py), (nb[0] + px * 1.10, nb[1] + py * 1.10), (nb[0] - px * 1.10, nb[1] - py * 1.10), (nt[0] - px, nt[1] - py)], 0.5, True)
    return [ES2._reg0(poly, ES2.SKIN, desc='pescoco'), ES2._out0([poly[0], poly[1]], ES2.LINE, 0.009 * S), ES2._out0([poly[3], poly[2]], ES2.LINE, 0.009 * S)]


def outfit_front_a(kind, body_pt, bo, lw):
    out = _of_prev(kind, body_pt, bo, lw)
    if ES2.CURP.get('style') in ES2.CAST and not ES2.CURP.get('so_cabeca'):
        out = neck_layers(body_pt, bo) + out
    return out


ES.outfit_front = outfit_front_a

# de costas: mais volume no cabelo (a cabeça de costas cresce um pouco); vira suave conforme gira
_cap_prev = ES2._hair_cap


def hair_cap_a(head_c, hth, htilt, bo, P):
    sp = CB.SPEC.get(ES2.CURP.get('style'))
    if not sp:
        return _cap_prev(head_c, hth, htilt, bo, P)
    k = max(0.0, -math.cos(PG.face_yaw(hth)))
    v0 = sp['vol']
    sp['vol'] = v0 + 0.10 * k
    try:
        return _cap_prev(head_c, hth, htilt, bo, P)
    finally:
        sp['vol'] = v0


ES2._hair_cap = hair_cap_a
