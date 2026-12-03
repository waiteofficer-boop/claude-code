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
PROP['elad']['body']['R'] = 0.108            # Waite: cabeça do Elad um pouco maior (a redonda)
PROP['griffin']['body']['R'] = 0.0975          # com a mandíbula nova a cabeça cresceu: volta a 4 cabeças
for st, d in PROP.items():
    c = ES2.CAST.setdefault(st, {})
    c['body'] = dict(d['body'])
    c['hand_k'] = (d['body']['R'] / 0.128) ** 0.5 * 1.08
    c['finger_l'] = (0.74, 0.97, 1.06, 0.92)            # mínimo, anelar, médio, indicador: 4 tamanhos

PG.SH_V = 0.835                 # Waite: ombro um pouquinho mais para cima

# ---- 2) tronco: cintura mais apertada, peito, lombar (o S de perfil)
for st, (wa, ch, lu) in {'elad': (0.14, 0.08, 0.50), 'cutlar': (0.14, 0.04, 0.42), 'griffin': (0.04, 0.04, 0.30),
                         'pickett': (0.16, 0.14, 0.60), 'hornby': (0.06, 0.08, 0.36), 'kaiser': (0.03, 0.05, 0.26)}.items():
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
    # manga: nasce em cima do ombro (tampa o deltoide), cai com peso e ABRE na barra
    sp = ES2._cut(pts, sf)
    (s0x, s0y), (t0x, t0y, _, _) = _at(pts, 0.0)
    cap = 0.030 * S
    sp = [(s0x - t0x * cap, s0y - t0y * cap - 0.006 * S)] + sp     # sobe para dentro do ombro
    flare = 0.65 if sf < 0.6 else 0.12
    sh_half = lambda s: half(min(1.0, max(0.0, s * sf))) * 1.30 * (1 + flare * max(0.0, s - 0.35) ** 1.6) + 0.006 * S
    spoly = CV3.smooth(CV3.taper(sp, sh_half), 2)
    o += CV3.wline(spoly, lw) + sif.group([_reg0(spoly, ES2.TEAL), _reg0([(x - 0.012 * S, y - 0.004 * S) for x, y in spoly], ES2.TEAL_DK, blend=13, invert=True, amount=0.7)], desc='manga_v5')
    (hx, hy), (tx2, ty2, nx2, ny2) = _at(sp, 0.99)
    hw = sh_half(1.0)
    # boca da manga: o lado de dentro aparece (meia-lua escura) e a barra ondula
    mouth = [(hx + nx2 * hw * c - tx2 * 0.010 * S * math.sin(math.pi * (c + 1) / 2), hy + ny2 * hw * c - ty2 * 0.010 * S * math.sin(math.pi * (c + 1) / 2)) for c in [-0.92 + 1.84 * i / 12 for i in range(13)]]
    o += _reg0(mouth + [(hx + nx2 * hw * 0.92, hy + ny2 * hw * 0.92), (hx - nx2 * hw * 0.92, hy - ny2 * hw * 0.92)][::-1][:0], ES2.TEAL_DK)
    o += _out0(mouth, ES2.CC.get('cuff_gold') or ES2.LINE, 0.006 * S)
    # dobras: axila (puxam do sovaco para o ombro) e cotovelo (lado de dentro), em tom escuro (não preto)
    fold = ES2.TEAL_DK
    (ax, ay), (tx3, ty3, nx3, ny3) = _at(sp, 0.22)
    w3 = sh_half(0.22)
    for j, f in enumerate((0.85, 0.55)):
        a0 = (ax + nx3 * ins * w3 * f, ay + ny3 * ins * w3 * f)
        o += _out0([a0, (a0[0] - tx3 * w3 * (0.9 - 0.3 * j) - nx3 * ins * w3 * 0.35, a0[1] - ty3 * w3 * (0.9 - 0.3 * j) - ny3 * ins * w3 * 0.35)], fold, 0.0040 * S)
    for j, (f0, f1) in enumerate(((0.30, 0.80), (0.48, 0.92))):            # caimento: o tecido pende do ombro e vinca até a barra
        (p0x, p0y), (ta, tb, na, nb) = _at(sp, f0)
        (p1x, p1y), (tc, td, nc, nd) = _at(sp, f1)
        w0, w1 = sh_half(f0), sh_half(f1)
        o += _out0([(p0x + na * ins * w0 * 0.55, p0y + nb * ins * w0 * 0.55), (p1x - nc * ins * w1 * (0.10 + 0.35 * j), p1y - nd * ins * w1 * (0.10 + 0.35 * j))], fold, 0.0040 * S)
    up = (pts[0][1] - pts[len(pts) // 2][1]) / (PG.L_ARM[0] or 1)        # braço erguido: o cotovelo acima do ombro
    if up > 0.15:                                         # o tecido AMASSA na axila: vincos em leque atravessando a manga
        for j, f in enumerate((0.20, 0.38, 0.56)):
            (qx, qy), (ta, tb, na, nb) = _at(sp, f)
            wq = sh_half(f) * min(1.0, up)
            pa = (qx - na * ins * wq * 0.95, qy - nb * ins * wq * 0.95)
            pm = (qx - na * ins * wq * 0.10 + ta * wq * 0.35, qy - nb * ins * wq * 0.10 + tb * wq * 0.35)
            pb = (qx + na * ins * wq * (0.55 - 0.12 * j), qy + nb * ins * wq * (0.55 - 0.12 * j))
            o += _out0([pa, pm, pb], fold, 0.0042 * S)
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
        half = lambda s: W * 1.42 * CV3.interp([(0, 1.34 * th_k), (0.24, 1.20 * th_k), (0.44, 0.96), (0.51, 0.86), (0.58, 0.94), (0.70, 1.04 * ca_k), (0.88, 0.88), (1.0, 0.96)], s)
        bb = [(0, 1.10 * W * gk), (0.16, 0.70 * W * gk), (0.36, 0.20 * W), (0.48, 0), (0.60, 0.16 * W), (0.70, 0.36 * W * ca_k), (0.84, 0.10 * W), (1, 0)]
        fb = [(0, -0.30 * W * th_k), (0.22, -0.10 * W * th_k), (0.42, 0.0), (0.50, 0.14 * W), (0.57, 0), (1, 0)]
    else:
        # perna de pele FINA (pedido do Waite): coxa e panturrilha quase retas, sem "batata" estufando atrás
        half = lambda s: W * CV3.interp([(0, 1.12 * th_k), (0.20, 1.02 * th_k), (0.40, 0.86), (0.50, 0.74), (0.58, 0.76), (0.68, 0.84 * ca_k), (0.80, 0.74), (0.92, 0.60), (1.0, 0.56)], s)
        bb = [(0, 0.45 * W * gk), (0.18, 0.20 * W), (0.40, 0.0), (0.54, 0.0), (0.66, 0.18 * W * ca_k), (0.78, 0.08 * W), (0.92, 0.0), (1, 0)]
        fb = [(0, 0.10 * W * th_k), (0.22, 0.12 * W * th_k), (0.42, 0.02 * W), (0.50, 0.10 * W), (0.58, 0.0), (1, 0)]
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
    if abs(st) > 0.3 and pants:                           # dobra embaixo do glúteo: o tecido marca onde a bunda encontra a coxa
        (gx, gy), (tx, ty, nx, ny) = _at(pts, 0.17)
        Wg = PG.LEG_W / 2.0 * CV3.T('legw', 1.22) * 1.18 * 1.42 * 1.25
        a0 = (gx + nx * bsg * Wg * 0.80, gy + ny * bsg * Wg * 0.80)
        o += _out0([a0, (a0[0] - nx * bsg * Wg * 0.30 - tx * Wg * 0.12, a0[1] - ny * bsg * Wg * 0.30 - ty * Wg * 0.12),
                    (a0[0] - nx * bsg * Wg * 0.55 - tx * Wg * 0.04, a0[1] - ny * bsg * Wg * 0.55 - ty * Wg * 0.04)], ES2.LINE, 0.0045 * S)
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
    if desc == 'cinto' and ES2.CURP.get('style') in PROP:     # o cinto é desenhado no cós (waistband), por cima da camisa enfiada
        CV3.TORSO['belt'] = list(pts)
        return ''
    o = _ol_prev(pts, color, width_px, loop, widths, blend, amount, desc)
    if desc == 'colete_contorno' and 'belt' in CV3.TORSO and ES2.CURP.get('style') in PROP:
        o += waistband(CV3.torso_def(pts), CV3.TORSO.pop('belt'))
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


def _de_bermuda():
    import estilos as ES
    st = ES2.CURP.get('style')
    return st in PROP and ES.STYLE.get(st, {}).get('shorts') and ES2.CC.get('shorts', True) is not False


def _xs_at(poly, y):
    xs = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
            xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return (min(xs), max(xs)) if len(xs) >= 2 else None


FARDA = ('kaiser', 'hornby', 'pickett')
BELT = {'elad': ('#4a2a16', '#f1c232'), 'cutlar': ('#4a3222', '#b8b8b0'), 'griffin': ('#3a2a1e', '#d8b048'),
        'pickett': ('#2a2220', '#e8c040'), 'hornby': ('#2a1f18', '#c8a040'), 'kaiser': ('#141418', '#e8c040')}


def waistband(tp, belt):
    """Quem fecha a cintura é a CALÇA/BERMUDA com o CINTO: a camisa entra por dentro. Camadas: perna -> calça -> cinto.
    O cós (cor da calça) cobre a barra do tronco; o contorno do lado é um só (tronco -> calça); cinto com passadores e fivela;
    embaixo: braguilha e recorte dos bolsos (frente/3-4), costura do meio (costas), costura do lado (perfil)."""
    import estilos as ES
    st_ = ES2.CURP['style']
    col = ES.STYLE[st_].get('shorts') if _de_bermuda() else ES.STYLE[st_]['c']['leg']
    bc, bk = BELT.get(st_, ('#3a2a1e', '#d8b048'))
    if ES2.CC.get('belt'): bc = ES2.CC['belt']
    yb = sum(p[1] for p in belt) / len(belt)
    ys = [p[1] for p in tp]
    ye = max(ys) + 0.030 * S
    xr = _xs_at(tp, yb)
    if not xr:
        return ''
    xl, xr = xr
    top = [p for p in belt if xl < p[0] < xr]
    if len(top) < 2:
        return ''
    yl = top[0][1] + (top[1][1] - top[0][1]) * (xl - top[0][0]) / ((top[1][0] - top[0][0]) or 1)
    yr = top[-1][1] + (top[-1][1] - top[-2][1]) * (xr - top[-1][0]) / ((top[-1][0] - top[-2][0]) or 1)
    top = [(xl, yl)] + top + [(xr, yr)]
    # o cós segue o PRÓPRIO contorno do tronco abaixo do cinto: silhueta contínua, sem degrau (no perfil vira o assento da calça)
    n = len(tp)
    i0 = max(range(n), key=lambda i: -tp[i][1])           # ponto mais alto: começa fora do trecho de baixo
    loop_ = tp[i0:] + tp[:i0]
    seg = [p for p in loop_ if p[1] > yb - 0.002 * S]
    seg.sort(key=lambda p: math.atan2(p[1] - (yb - 0.2 * S), p[0] - (xl + xr) / 2))   # de xr (direita) por baixo até xl
    band = top + seg[:] if seg and seg[0][0] < seg[-1][0] else top + seg[::-1]
    lw = 0.0115 * S
    cv_ = CV3.view()[1]
    o = _reg0(band, col)
    lowside = band[len(top):]
    if len(lowside) > 6:                                  # contorno do lado: só o pedacinho logo abaixo do cinto; a linha do tronco TERMINA na bermuda
        ylim = max(yl, yr) + 0.030 * S
        a_ = [p for p in lowside[:len(lowside) // 2] if p[1] < ylim]; b_ = [p for p in lowside[len(lowside) // 2:] if p[1] < ylim]
        if len(a_) > 1: o += _out0(a_, ES2.LINE, lw * 1.1)
        if len(b_) > 1: o += _out0(b_, ES2.LINE, lw * 1.1)
    if st_ in FARDA:                                      # farda de época: túnica POR FORA, barra reta abaixo do cinto
        yh = max(yl, yr) + 0.080 * S
        xh = _xs_at(tp, min(yh, max(ys) - 0.004 * S)) or (xl, xr)
        fl2 = 0.012 * S
        a_, b_ = (min(xh[0], xl) - fl2, yh), (max(xh[1], xr) + fl2, yh)
        sk = top + [b_, a_]
        tc = ES.STYLE[st_]['c']
        o += _reg0(sk, tc['vest'])
        o += _reg0([(x, y) for x, y in sk if x > (xl + xr) / 2 + 0.25 * (xr - xl)] + [(max(xh[1], xr) + fl2, yh)], tc.get('vest_sh', tc['vest']))   # sombra do lado contrário à luz
        o += _out0([(xl, yl - 0.004 * S), a_, b_, (xr, yr - 0.004 * S)], ES2.LINE, lw * 1.1)
        if ES2.CC.get('cuff_gold') and st_ == 'kaiser':
            o += _out0([(a_[0] + 0.006 * S, yh - 0.008 * S), (b_[0] - 0.006 * S, yh - 0.008 * S)], ES2.CC['cuff_gold'], 0.005 * S)
        if cv_ > 0.1:                                     # a abotoadura continua na saia da túnica
            m0 = belt[len(belt) // 2]
            o += _out0([(m0[0], m0[1] + 0.015 * S), (m0[0] + 0.002 * S, yh)], ES2.LINE, 0.004 * S)
    bw = 0.030 * S
    up_ = [(x, y - bw / 2) for x, y in top]; dn_ = [(x, y + bw / 2) for x, y in top]
    o += _reg0(up_ + dn_[::-1], bc)                       # cinto: faixa cortada rente à silhueta (sem ponta redonda saindo)
    o += _out0(up_, ES2.LINE, 0.004 * S) + _out0(dn_, ES2.LINE, 0.004 * S)
    sv, cv = CV3.view()
    w = xr - xl
    def at(f):
        x = xl + w * f
        for (x0, y0), (x1, y1) in zip(top, top[1:]):
            if x0 <= x <= x1:
                return (x, y0 + (y1 - y0) * (x - x0) / ((x1 - x0) or 1))
        return (x, yb)
    if cv > 0.1:                                          # FRENTE / 3-4: centro desloca com o giro
        fc = 0.5 - 0.42 * sv * CV3.face_sx() * 0 + 0.0
        m = belt[len(belt) // 2]
        fc = (m[0] - xl) / w if w else 0.5
        fc = min(0.85, max(0.15, fc))
        loops = [f for f in (0.12, 0.34, 0.66, 0.88) if abs(f - fc) > 0.10]
        c0 = at(fc)
        # braguilha: linha central curta, termina em gancho
        y1 = c0[1] + bw / 2; y2 = y1 + 0.060 * S
        o += _out0([(c0[0] + 0.004 * S, y1), (c0[0] + 0.004 * S, y2 - 0.010 * S), (c0[0] - 0.008 * S, y2)], ES2.LINE, 0.004 * S)
        # recorte dos bolsos (curva da cintura para o lado)
        for f, sg in ((0.06, 1), (0.94, -1)):
            if (sg > 0 and fc - f < 0.12) or (sg < 0 and f - fc < 0.12):
                continue
            p0 = at(f + sg * 0.14); p0 = (p0[0], p0[1] + bw / 2)
            o += _out0([p0, (p0[0] - sg * 0.022 * S, p0[1] + 0.030 * S), (p0[0] - sg * 0.040 * S, p0[1] + 0.046 * S)], ES2.LINE, 0.004 * S)
        # fivela
        e = PG.ellipse(c0[0], c0[1], 0.024 * S, 0.016 * S, 4)
        o += _reg0(e, bk) + _out0(e, ES2.LINE, 0.004 * S, loop=True)
        e2 = PG.ellipse(c0[0], c0[1], 0.012 * S, 0.007 * S, 4)
        o += _reg0(e2, bc)
    elif cv < -0.1:                                       # COSTAS: costura do meio e passador do meio
        m = belt[len(belt) // 2]
        fc = min(0.85, max(0.15, (m[0] - xl) / w if w else 0.5))
        loops = [0.14, fc, 0.86]
        c0 = at(fc)
        o += _out0([(c0[0], c0[1] + bw / 2), (c0[0] + 0.002 * S, c0[1] + bw / 2 + 0.060 * S)], ES2.LINE, 0.004 * S)
    else:                                                 # PERFIL: o cinto dá a volta; costura do lado
        loops = [0.30, 0.70]
        c0 = at(0.5)
        o += _out0([(c0[0], c0[1] + bw / 2), (c0[0] + 0.003 * S, c0[1] + bw / 2 + 0.07 * S)], ES2.LINE, 0.004 * S)
    for f in loops:                                       # passadores
        x, y = at(f)
        o += _out0([(x, y - bw / 2 - 0.004 * S), (x, y + bw / 2 + 0.004 * S)], ES2.LINE, 0.0042 * S)
    return o


# bermuda: barra limpa (linha normal, não a faixa preta grossa)
def shorts_layers_v5(pts, color):
    T = CV3.T
    sp = ES2._cut(pts, 0.60)
    W = PG.LEG_W / 2.0 * 1.10
    th_k = T('thigh', 1.0)
    half = lambda s: W * CV3.interp([(0, 2.05 * th_k), (0.5, 1.95 * th_k), (1.0, 2.10)], s)
    poly = CV3.smooth(CV3.taper(sp, half, [(0, 1.2 * W * T('glute', 1.0)), (0.45, 0.45 * W), (1, 0.1 * W)], [(0, 0.05 * W), (1, 0.12 * W)]), 2)
    o = CV3.wline(poly, 0.0115 * S * 1.15, shade=0.30) + _reg0(poly, color)
    hem = sp[-1]; a = sp[-3]
    tx, ty = hem[0] - a[0], hem[1] - a[1]; tl = math.hypot(tx, ty) or 1
    nx, ny = -ty / tl, tx / tl
    w = half(1.0) * 0.96
    c = (hem[0] - tx / tl * 0.026 * S, hem[1] - ty / tl * 0.026 * S)
    o += _out0([(c[0] - nx * w, c[1] - ny * w), (c[0] + nx * w, c[1] + ny * w)], '#6b7a38', 0.0045 * S)       # barra dobrada: costura
    o += _out0([(c[0] - nx * w * 0.2, c[1] - ny * w * 0.2 - 0.03 * S), (c[0] + nx * w * 0.1, c[1] + ny * w * 0.1 - 0.012 * S)], ES2.LINE, 0.004 * S)
    st, ct = CV3.view()
    if abs(st) > 0.3:                                     # perfil/3-4: dobra embaixo do glúteo
        fs = CV3.face_sx()
        (gx, gy), (tx, ty, nx2, ny2) = _at(sp, 0.42)
        bsg = 1.0 if nx2 * (-fs) > 0 else -1.0
        wg = half(0.42) + 0.6 * W * T('glute', 1.0)
        a0 = (gx + nx2 * bsg * wg * 0.95, gy + ny2 * bsg * wg * 0.95)
        o += _out0([a0, (a0[0] - nx2 * bsg * wg * 0.45 - tx * wg * 0.15, a0[1] - ny2 * bsg * wg * 0.45 - ty * wg * 0.15),
                    (a0[0] - nx2 * bsg * wg * 0.85, a0[1] - ny2 * bsg * wg * 0.85)], ES2.LINE, 0.0045 * S)
    return o


CV3.shorts_layers = shorts_layers_v5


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
