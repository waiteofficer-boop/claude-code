"""CORPO v5 (revisão do Waite: "o corpo também, manda desenhar direito"). Importar DEPOIS de cabeca_v4.

Referências usadas: Preston Blair, "Cartoon Animation" (cap. 1-2: volumes; cap. 4: andar); Andrew Loomis, "Figure Drawing
for All It's Worth" (proporção em cabeças, tronco e pélvis em caixa); Animation Resources, curso 100K aula 04 (construção e
proporção); Clip Studio Tips 157926 (dobras de roupa); blog John K Stuff (quadril e glúteo no andar).

  1) proporção: 4 a 6 cabeças; o quadril na metade da altura; a mão (braço esticado) no meio da coxa (resolvido em _prop.py);
  2) tronco: caixa do peito + caixa da pélvis, cintura apertada; de perfil a coluna faz S (peito à frente, lombar entra, glúteo sai);
  3) quadril e glúteo: o do corpo v3, com a perna mais grossa embaixo;
  4) perna: coxa > canela, joelho marcado (patela na frente, dobra atrás), panturrilha atrás; sapato com calcanhar, arco e bico;
  5) braço: deltoide, cotovelo, antebraço que afina até o pulso (nunca tubo); mão com 4 dedos de tamanhos diferentes + polegar;
  6) roupa: manga com peso que cai do ombro, dobras na axila, no cotovelo, na cintura, na virilha e atrás do joelho;
  7) linha: mais grossa embaixo e do lado da sombra, fina por dentro.
"""
import math, json, os
import elad_style as ES2
import personagem as PG
import corpo_v3 as CV3
import sif

S = PG.S
_reg0, _out0 = ES2._reg0, ES2._out0
H = os.path.dirname(os.path.abspath(__file__))

# ---- 1) proporções
PROP = json.load(open(os.path.join(H, 'prop_v5.json')))
PROP['griffin']['body']['R'] = 0.0975          # com a mandíbula nova a cabeça cresceu: volta a 4 cabeças
for st, d in PROP.items():
    c = ES2.CAST.setdefault(st, {})
    c['body'] = dict(d['body'])
    c['hand_k'] = (d['body']['R'] / 0.128) ** 0.5 * 1.08
    c['finger_l'] = (0.74, 0.97, 1.06, 0.92)            # mínimo, anelar, médio, indicador: 4 tamanhos

# ---- 2) tronco: cintura mais apertada, peito, lombar (o S de perfil)
for st, (wa, ch, lu) in {'elad': (0.14, 0.08, 0.30), 'cutlar': (0.14, 0.04, 0.22), 'griffin': (0.04, 0.04, 0.14),
                         'pickett': (0.16, 0.14, 0.50), 'hornby': (0.06, 0.08, 0.20), 'kaiser': (0.03, 0.05, 0.10)}.items():
    CV3.TIPO[st].update(waist=wa, chest=ch, lumbar=lu)


def _norm(a, b):
    tx, ty = b[0] - a[0], b[1] - a[1]; tl = math.hypot(tx, ty) or 1.0
    return tx / tl, ty / tl, -ty / tl, tx / tl


def _at(pts, s):
    d = CV3.arclen(pts); L = d[-1] or 1.0
    i = min(range(len(pts)), key=lambda j: abs(d[j] / L - s))
    a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
    return pts[i], _norm(a, b)


# ---- 5) braço: deltoide -> cotovelo -> antebraço -> pulso; manga com peso e dobras
ARM = [(0.0, 1.30), (0.10, 1.42), (0.22, 1.10), (0.32, 1.08), (0.46, 0.86), (0.52, 0.76), (0.60, 1.16), (0.70, 1.10), (0.88, 0.70), (1.0, 0.58)]


def arm_layers(pts, k):
    ES2.ARMDIR[k] = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    base = PG.ARM_W / 2.0 * 1.30
    half = lambda s: base * CV3.interp(ARM, s)
    poly = CV3.smooth(CV3.taper(pts, half), 2)
    sf = ES2.CC.get('sleeve_f', 0.40)
    lw = 0.0100 * S
    o = CV3.wline(poly, lw) + sif.group([_reg0(poly, ES2.SKIN), _reg0([(x - 0.010 * S, y - 0.004 * S) for x, y in poly], (0, 0, 0, 0.14), blend=13, invert=True)], desc='braco_v5')
    # lado de dentro da dobra do cotovelo
    (ex, ey), (tx, ty, nx, ny) = _at(pts, 0.50)
    sh, el, hd = pts[0], pts[len(pts) // 2], pts[-1]
    cr = (el[0] - sh[0]) * (hd[1] - el[1]) - (el[1] - sh[1]) * (hd[0] - el[0])
    ins = 1.0 if cr > 0 else -1.0                         # normal (nx, ny) * ins aponta para dentro da dobra
    if sf < 0.5:                                          # pele: vinco curto no lado de dentro do cotovelo
        w = half(0.50)
        o += _out0([(ex + nx * ins * w * 0.95, ey + ny * ins * w * 0.95), (ex + nx * ins * w * 0.35 + tx * w * 0.35, ey + ny * ins * w * 0.35 + ty * w * 0.35)], ES2.SKIN_SH, 0.0045 * S)
    # manga: cai do ombro, mais larga que o braço, alarga na barra (peso do tecido)
    sp = ES2._cut(pts, sf)
    flare = 0.30 if sf < 0.6 else 0.08
    sh_half = lambda s: half(s * sf) * 1.28 * (1 + flare * s * s) + 0.004 * S
    spoly = CV3.smooth(CV3.taper(sp, sh_half), 2)
    o += CV3.wline(spoly, lw) + sif.group([_reg0(spoly, ES2.TEAL), _reg0([(x - 0.012 * S, y - 0.004 * S) for x, y in spoly], ES2.TEAL_DK, blend=13, invert=True, amount=0.7)], desc='manga_v5')
    (hx, hy), (tx2, ty2, nx2, ny2) = _at(sp, 0.985)
    hw = sh_half(1.0)
    o += _out0([(hx - nx2 * hw * 0.92, hy - ny2 * hw * 0.92), (hx + nx2 * hw * 0.92, hy + ny2 * hw * 0.92)], ES2.CC.get('cuff_gold') or ES2.TEAL_DK, 0.010 * S)  # barra
    # dobras: axila (puxam do sovaco para o ombro) e cotovelo (lado de dentro), em tom escuro (não preto)
    fold = ES2.TEAL_DK
    (ax, ay), (tx3, ty3, nx3, ny3) = _at(sp, 0.22)
    w3 = sh_half(0.22)
    for j, f in enumerate((0.85, 0.55)):
        a0 = (ax + nx3 * ins * w3 * f, ay + ny3 * ins * w3 * f)
        o += _out0([a0, (a0[0] - tx3 * w3 * (0.9 - 0.3 * j) - nx3 * ins * w3 * 0.35, a0[1] - ty3 * w3 * (0.9 - 0.3 * j) - ny3 * ins * w3 * 0.35)], fold, 0.0040 * S)
    if sf > 0.55:
        s0 = 0.50 / sf
        (cx, cy), (tx4, ty4, nx4, ny4) = _at(sp, min(0.95, s0))
        w4 = sh_half(min(0.95, s0))
        for j, off in enumerate((-0.55, 0.0, 0.55)):
            b0 = (cx + tx4 * w4 * off + nx4 * ins * w4 * 0.92, cy + ty4 * w4 * off + ny4 * ins * w4 * 0.92)
            o += _out0([b0, (b0[0] - nx4 * ins * w4 * (0.55 - 0.15 * abs(off)) + tx4 * w4 * 0.25, b0[1] - ny4 * ins * w4 * (0.55 - 0.15 * abs(off)) + ty4 * w4 * 0.25)], fold, 0.0042 * S)
    if ES2.CC.get('cuff_gold'):
        o += _out0([(hx - nx2 * hw * 0.92 - tx2 * 0.010 * S, hy - ny2 * hw * 0.92 - ty2 * 0.010 * S), (hx + nx2 * hw * 0.92 - tx2 * 0.010 * S, hy + ny2 * hw * 0.92 - ty2 * 0.010 * S)], ES2.CC['cuff_gold'], 0.006 * S)
    return o


# ---- 4) perna: coxa grossa -> joelho (patela na frente) -> panturrilha atrás -> tornozelo fino
def leg_shape_v5(pts, color, pants):
    T = CV3.T
    W = PG.LEG_W / 2.0 * T('legw', 1.22) * 1.18
    th_k, ca_k, gk = T('thigh', 1.0), T('calf', 1.0), T('glute', 1.0)
    if pants:
        half = lambda s: W * 1.42 * CV3.interp([(0, 1.30 * th_k), (0.24, 1.16 * th_k), (0.44, 0.97), (0.51, 0.90), (0.58, 0.96), (0.72, 1.00 * ca_k), (0.88, 0.90), (1.0, 0.96)], s)
        bb = [(0, 1.35 * W * gk), (0.16, 0.85 * W * gk), (0.36, 0.20 * W), (0.48, 0), (0.62, 0.05 * W), (0.72, 0.14 * W * ca_k), (0.86, 0.04 * W), (1, 0)]
        fb = [(0, -0.30 * W * th_k), (0.22, -0.20 * W * th_k), (0.44, -0.02 * W), (0.50, 0.08 * W), (0.57, 0), (1, 0)]
    else:
        half = lambda s: W * CV3.interp([(0, 1.62 * th_k), (0.20, 1.46 * th_k), (0.40, 1.08), (0.50, 0.80), (0.56, 0.86), (0.66, 1.24 * ca_k), (0.76, 1.12 * ca_k), (0.90, 0.66), (1.0, 0.58)], s)
        bb = [(0, 0.9 * W * gk), (0.18, 0.45 * W), (0.40, 0.0), (0.56, 0.0), (0.66, 0.60 * W * ca_k), (0.78, 0.30 * W * ca_k), (0.92, 0.0), (1, 0)]
        fb = [(0, 0.10 * W * th_k), (0.22, 0.20 * W * th_k), (0.42, 0.0), (0.50, 0.16 * W), (0.58, 0.0), (1, 0)]
    return CV3.smooth(CV3.taper(pts, half, bb, fb), 2)


CV3.leg_shape = leg_shape_v5
_ll_prev = CV3.leg_layers


def leg_layers_v5(pts, color, desc):
    o = _ll_prev(pts, color, desc)
    pants = not ES2.CC.get('shorts', True)
    st, ct = CV3.view()
    fs = CV3.face_sx()
    (kx, ky), (tx, ty, nx, ny) = _at(pts, 0.50)
    W = PG.LEG_W / 2.0 * CV3.T('legw', 1.22) * 1.18 * (1.30 if pants else 0.86)
    bsg = 1.0 if nx * (-fs) > 0 else -1.0                 # normal * bsg aponta para TRÁS da perna
    if abs(st) > 0.3:
        if pants:                                         # dobras atrás do joelho (tecido amassa na dobra)
            for j, off in enumerate((-0.6, 0.3)):
                a0 = (kx + nx * bsg * W * 0.95 + tx * W * off, ky + ny * bsg * W * 0.95 + ty * W * off)
                o += _out0([a0, (a0[0] - nx * bsg * W * 0.55 + tx * W * 0.35, a0[1] - ny * bsg * W * 0.55 + ty * W * 0.35)], ES2.LINE, 0.0040 * S)
        else:                                             # pele: vinco atrás do joelho + patela na frente
            a0 = (kx + nx * bsg * W * 0.95, ky + ny * bsg * W * 0.95)
            o += _out0([a0, (a0[0] - nx * bsg * W * 0.45 + tx * W * 0.25, a0[1] - ny * bsg * W * 0.45 + ty * W * 0.25)], ES2.SKIN_SH, 0.0045 * S)
    elif not pants:                                       # de frente/costas: a patela (arco curto)
        if ct > 0:
            o += _out0([(kx - W * 0.45, ky - W * 0.10), (kx, ky + W * 0.30), (kx + W * 0.45, ky - W * 0.10)], ES2.SKIN_SH, 0.0045 * S)
        else:                                             # de costas: dobra atrás do joelho
            o += _out0([(kx - W * 0.50, ky), (kx + W * 0.50, ky + W * 0.05)], ES2.SKIN_SH, 0.0045 * S)
    return o


CV3.leg_layers = leg_layers_v5

# ---- 6) cintura: o tecido amassa dos lados onde o tronco aperta
_ol_prev = PG.outline


def outline(pts, color, width_px, loop=False, widths=None, blend=0, amount=1.0, desc='outline'):
    if desc.startswith('braco_') and ES2.CURP.get('style') in PROP:
        return arm_layers(pts, desc[-1])
    if (desc == 'outline' and not loop and color == ES2.LINE and ES2.CURP.get('style') in PROP
            and PG.LEG_W * 1.70 < width_px < PG.LEG_W * 1.75 + 0.035 * S):
        return ''                                         # contorno grosso da bermuda do kit (largura antiga da perna): vira mancha preta
    o = _ol_prev(pts, color, width_px, loop, widths, blend, amount, desc)
    if desc == 'colete_contorno' and 'b' in CV3.TORSO and ES2.CURP.get('style') in PROP:
        y0, y1, cx = CV3.TORSO['b']
        p2 = CV3.torso_def(pts)
        yw = y1 - 0.30 * (y1 - y0)
        near = [p for p in p2 if abs(p[1] - yw) < 0.03 * (y1 - y0) + 2]
        if near:
            for xe in (min(p[0] for p in near), max(p[0] for p in near)):
                sg = 1 if xe < cx else -1
                for j, dy in enumerate((-0.018, 0.012)):
                    a0 = (xe + sg * 0.004 * S, yw + dy * S)
                    o += _out0([a0, (a0[0] + sg * 0.020 * S, a0[1] + 0.004 * S), (a0[0] + sg * 0.030 * S, a0[1] + 0.010 * S)], ES2.LINE, 0.0035 * S)
    return o


PG.outline = outline


# ---- 4) sapato: calcanhar, arco e bico (de perfil); sola marcada
def _shoe_local(prof):
    toe = 0.028 * S + 0.052 * S * prof
    heel = 0.024 * S
    h = 0.032 * S
    pts = [(-heel, 0.0), (-heel + 0.020 * S, 0.0), (-heel + 0.026 * S, 0.006 * S), (toe - 0.040 * S, 0.005 * S), (toe - 0.034 * S, 0.0),
           (toe - 0.008 * S, 0.0), (toe, 0.008 * S), (toe - 0.004 * S, 0.018 * S), (toe - 0.016 * S, 0.024 * S), (0.012 * S, h * 1.02),
           (0.010 * S, h * 1.25), (-heel * 0.80, h * 1.22), (-heel - 0.003 * S, h * 0.70), (-heel - 0.002 * S, h * 0.25)]
    return pts, toe, heel


PG._shoe_local = _shoe_local
