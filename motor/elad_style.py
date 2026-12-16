"""Elad (design do canal) desenhado no kit quadro a quadro do Synfig.
Importar ANTES de usar personagem.draw: troca cabeça, rosto, cabelo, braços, mãos e botas."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import estilos as ES
import personagem as PG
import sif

ES.STYLE['elad'] = dict(hat='none', hair_style='short', outfit='vest', mustache=None, shorts='#7f8f46', W=0.92,
  c=dict(skin='#ffc8a2', skin_sh='#eea77f', vest='#f0cf8a', vest_sh='#d4ae66', vest_dk='#1fb9a8', hair='#5a3219',
         hair_dk='#3f2210', leg='#ffc8a2', leg_far='#eea77f', btn='#f1c232', red='#f0493a', red_sh='#c43528', white='#f0493a'))

S = PG.S
PG.R = 0.128 * S             # cabeça do Elad: ~1/3,3 da altura total (rosto oval, ver HEAD)
PG.TORSO_H = 0.27 * S        # corpo comprido
PG.L_ARM = (0.135 * S, 0.135 * S)
PG.ARM_W = 0.024 * S
PG.LEG_W = 0.029 * S
HEAD = dict(sx=1.0, sy_top=1.10, sy_bot=1.38)   # cabeça oval e comprida
PG.CAP_LINE = 0.5 * PG.R
LINE = '#1c1514'
SKIN, SKIN_SH = '#ffc8a2', '#eea77f'
TEAL, TEAL_DK = '#1fb9a8', '#148f82'
HAIR, HAIR_DK, HAIR_LT = '#5a3219', '#3f2210', '#8a5530'
STACHE = '#5a3219'
BOOT, BOOT_DK = '#8a5230', '#5e341c'
GLASS_W = '#f7f8fb'

_reg0, _out0 = sif.region, sif.outline
ARMDIR = {}
CURP = {}

# ---- elenco do canal: todos no mesmo traço do Elad (cabeça oval, olhão, nariz grande, contorno grosso)
CAST = {'elad': dict()}
CC = {}
_DEF = dict(skin=SKIN, skin_sh=SKIN_SH, sleeve=TEAL, sleeve_dk=TEAL_DK, hair=HAIR, hair_dk=HAIR_DK, hair_lt=HAIR_LT,
            stache=STACHE, boot=BOOT, boot_dk=BOOT_DK, head=dict(HEAD), glasses=True, hairdo='elad', stache_kind='handlebar',
            beard=None, sleeve_f=0.40, sleeve_w=1.75, sock=True, nose=(0.19, 0.17), nose_col='#f5ad86', brow=None, eye=(0.34, 0.38),
            belt='#4a2a16', buckle='#f1c232')


def _set_cast(st):
    CC.clear(); CC.update(_DEF); CC.update(CAST.get(st, {}))
    g = globals()
    for k, n in (('skin', 'SKIN'), ('skin_sh', 'SKIN_SH'), ('sleeve', 'TEAL'), ('sleeve_dk', 'TEAL_DK'), ('hair', 'HAIR'),
                 ('hair_dk', 'HAIR_DK'), ('hair_lt', 'HAIR_LT'), ('stache', 'STACHE'), ('boot', 'BOOT'), ('boot_dk', 'BOOT_DK')):
        g[n] = CC[k]
    HEAD.clear(); HEAD.update(CC['head'])
    b = dict(R=0.128, TH=0.27, LA=0.135, LL=0.17, AW=0.024, LW=0.029)
    b.update(CC.get('body', {}))
    PG.R, PG.TORSO_H = b['R'] * S, b['TH'] * S
    PG.L_ARM, PG.L_LEG = (b['LA'] * S, b['LA'] * S), (b['LL'] * S, b['LL'] * S)
    PG.ARM_W, PG.LEG_W = b['AW'] * S, b['LW'] * S
    PG.CAP_LINE = 0.5 * PG.R
    ES.R = PG.R * 1.25
    CC['legk'] = b['LL'] / 0.17


def hand(cx, cy, ang, shape, k):
    if shape == 'oculta':                                 # mão escondida atrás do quadril (só o antebraço chega na borda)
        return ''
    """Mão no eixo do antebraço: u = para fora do pulso, v = de lado (polegar para o lado do corpo virado para a câmera)."""
    ca, sa = math.cos(ang), math.sin(ang)
    side = 1 if k == 'L' else -1
    sw = CURP.get('hand_flip', 1)
    def T(u, v):
        v *= side * sw
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)
    r = 0.028 * S * CC.get('hand_k', 1.0)
    out = []
    def blob(pp, col=SKIN, lw=0.0042 * S):
        out.extend([_reg0(pp, col), _out0(pp, LINE, lw, loop=True)])
    def finger(u0, v0, du, dv, L, w):
        n = math.hypot(du, dv); du, dv = du / n, dv / n
        pp = []
        for i in range(9):
            t = math.pi / 2 + math.pi * i / 8
            pp.append(T(u0 + du * L + (du * math.sin(t) - dv * math.cos(t)) * 0 + (-dv) * w * math.cos(t) + du * w * max(0, math.sin(t - math.pi / 2)) * 0, v0 + dv * L + du * w * math.cos(t)))
        # cápsula: base no palmo, ponta redonda
        cap = [T(u0 - dv * 0 - 0.0 + (-0.0), v0)]
        tip = (u0 + du * L, v0 + dv * L)
        cap = [T(u0 + dv * w, v0 - du * w)]
        for i in range(11):
            t = math.pi / 2 - math.pi * i / 10
            cap.append(T(tip[0] + du * w * math.cos(t) + dv * w * math.sin(t), tip[1] + dv * w * math.cos(t) - du * w * math.sin(t)))
        cap.append(T(u0 - dv * w, v0 + du * w))
        blob(cap)
    palm = [T(r * 0.9 * math.cos(t) + 0.15 * r, r * 1.0 * math.sin(t)) for t in [2 * math.pi * i / 28 for i in range(28)]]
    if shape in ('open', 'relax', 'wave'):
        spread = 0.50 if shape != 'relax' else 0.14
        L = 1.30 * r if shape != 'relax' else 1.05 * r
        finger(0.1 * r, 0.80 * r, 0.55, 0.85 if shape != 'relax' else 0.45, 0.85 * r, 0.30 * r)    # polegar (atrás do palmo)
        blob(palm)
        for j, vv in enumerate((-0.66, -0.22, 0.22, 0.66)):
            a_ = vv * spread
            finger(0.55 * r, vv * 0.80 * r, math.cos(a_), math.sin(a_), L * CC.get('finger_l', (0.82, 1.0, 1.0, 0.82))[j], 0.27 * r)
        out.append(_out0([T(0.0, -0.35 * r), T(0.30 * r, 0.0), T(0.0, 0.35 * r)], '#c98a6a', 0.003 * S))
    elif shape == 'lado':
        th_ = math.radians(CURP.get('th', 0.0))
        if abs(math.sin(th_)) > 0.6:                 # de perfil: costas da mão, dedos soltos levemente dobrados, polegar na frente
            fs_ = 1 if math.sin(th_) > 0 else -1
            vf = -fs_ * side * sw                     # v que aponta para a frente na tela
            finger(0.15 * r, vf * 0.55 * r, 0.80, vf * 0.45, 0.72 * r, 0.27 * r)                    # polegar
            blob([T(r * 0.85 * math.cos(t) + 0.30 * r, r * 0.72 * math.sin(t)) for t in [2 * math.pi * i / 28 for i in range(28)]])
            fl = CC.get('finger_l', (0.82, 1.0, 1.0, 0.82))
            for j, vv in enumerate((-0.48, -0.16, 0.16, 0.48)):       # do mínimo (atrás) ao indicador (na frente)
                v_ = vv * vf
                finger(0.85 * r, v_ * r, 0.97, vf * 0.22, 0.80 * r * fl[j], 0.22 * r)
            out.append(_out0([T(0.80 * r, -0.50 * r), T(0.86 * r, 0.0), T(0.80 * r, 0.50 * r)], '#c98a6a', 0.003 * S))   # nós
        else:                                        # de frente/costas: a mão de lado (fina), dedos curvos para a coxa, polegar na frente
            front = math.cos(th_) > -0.3
            finger(0.95 * r, -0.30 * r, 0.90, 0.42, 0.78 * r, 0.24 * r)                              # médio (atrás)
            blob([T(r * 0.86 * math.cos(t) + 0.30 * r, r * 0.44 * math.sin(t)) for t in [2 * math.pi * i / 28 for i in range(28)]])
            finger(0.90 * r, -0.05 * r, 0.82, 0.57, 0.66 * r, 0.24 * r)                              # indicador curvo
            if front:
                finger(0.10 * r, 0.12 * r, 0.93, 0.36, 0.72 * r, 0.25 * r)                           # polegar por cima, apontando para baixo
    elif shape == 'point':
        blob(palm)
        finger(0.5 * r, -0.40 * r, 1.0, -0.05, 1.9 * r, 0.28 * r)                       # indicador esticado
        for vv in (0.0, 0.32, 0.64):                                                     # dedos dobrados (nós)
            e = [T(0.95 * r + 0.28 * r * math.cos(t), vv * r + 0.18 * r * math.sin(t)) for t in [2 * math.pi * i / 14 for i in range(14)]]
            blob(e)
        finger(0.3 * r, 0.75 * r, 0.8, 0.3, 0.75 * r, 0.29 * r)
    else:                                                                                # 'fist' / 'hold'
        blob(palm)
        for vv in (-0.57, -0.19, 0.19, 0.57):
            e = [T(0.95 * r + 0.28 * r * math.cos(t), vv * r + 0.20 * r * math.sin(t)) for t in [2 * math.pi * i / 14 for i in range(14)]]
            blob(e)
        finger(0.25 * r, 0.75 * r, 0.75, 0.2, 0.7 * r, 0.29 * r)
    return ''.join(out)

XF = {}            # deformação da cabeça no take: c, sx, sy_top, sy_bot, pinch


def xf(pts):
    if not XF:
        return pts
    cx, cy = XF['c']
    R = PG.R
    o = []
    for x, y in pts:
        dy = y - cy
        k = XF['sy_top'] if dy < 0 else XF['sy_bot']
        sx = XF['sx'] * (1 - XF['pinch'] * max(0.0, dy / R)) * (1 + XF.get('bulge', 0.0) * max(0.0, -dy / R))
        o.append((cx + (x - cx) * sx, cy + dy * k))
    return o


def _rx(pts, *a, **k):
    return _reg0(xf(pts), *a, **k)


def _ox(pts, *a, **k):
    return _out0(xf(pts), *a, **k)
R_ = lambda: PG.R
EYE_BACK = 0.0          # perfil_v3 liga: quanto o olho recua ao virar
CHOP_BACK = 0.30


def ES2_smooth(pts, n=3):
    for _ in range(n):
        m = len(pts)
        pts = [((pts[i - 1][0] + 2 * pts[i][0] + pts[(i + 1) % m][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[(i + 1) % m][1]) / 4) for i in range(m)]
        pts = [q for i in range(m) for q in (pts[i], ((pts[i][0] + pts[(i + 1) % m][0]) / 2, (pts[i][1] + pts[(i + 1) % m][1]) / 2))]
    return pts


def clip_head(pts, head_c, k=0.985):
    """Corta o desenho pelo contorno da cabeça (o 2º olho em 3/4 some atrás da bochecha)."""
    if not EYE_BACK:
        return pts
    cx, cy = head_c; R = PG.R * k
    o = []
    for x, y in pts:
        h = math.sqrt(max(0.0, R * R - (y - cy) ** 2))
        x = min(cx + h, max(cx - h, x))
        if FARCLIP:                                   # lente de trás: some atrás do nariz/bochecha
            nx_, fs_ = FARCLIP
            if (x - nx_) * fs_ > 0:
                x = nx_
        o.append((x, y))
    return o
FARCLIP = None
FARV = [None]
LENS_V5 = False                 # óculos v5 (Waite pediu a cabeça antiga: desligado)
ell = PG.ellipse


def _mid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def _cut(pts, f):
    """primeiro trecho (fração f do comprimento) de uma polilinha"""
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tgt = d[-1] * f
    out = [pts[0]]
    for i in range(1, len(pts)):
        if d[i] >= tgt:
            t = (tgt - d[i - 1]) / max(1e-6, d[i] - d[i - 1])
            out.append((pts[i - 1][0] + t * (pts[i][0] - pts[i - 1][0]), pts[i - 1][1] + t * (pts[i][1] - pts[i - 1][1])))
            break
        out.append(pts[i])
    return out


_SAP = []


def outline(pts, color, width_px, loop=False, widths=None, blend=0, amount=1.0, desc='outline'):
    if _SAP:                                     # logo depois do sapato: o contorno fino do kit (sem o deslocamento) faria contorno DUPLO
        _SAP.clear()
        if loop and abs(width_px - 0.004 * S) < 1e-6:
            return ''
    if desc.startswith('braco_'):               # braço de pele com contorno + manga teal curta
        ARMDIR[desc[-1]] = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
        w = width_px
        sf, sw = CC.get('sleeve_f', 0.40), CC.get('sleeve_w', 1.75)
        sl = _cut(pts, sf)
        cf = _cut(pts, sf)[-2:]
        o = (_out0(pts, LINE, w + 0.010 * S) + _out0(pts, SKIN, w)
             + _out0(sl, LINE, w * sw + 0.010 * S) + _out0(sl, TEAL, w * sw)
             + _out0(cf, TEAL_DK, w * sw) + _out0(_cut(pts, sf - 0.06)[-2:], TEAL, w * sw))
        if sf < 0.9:
            o += _out0(sl[:2], TEAL_DK, w * 0.9)
        if CC.get('cuff_gold'):
            o += _out0(_cut(pts, sf - 0.02)[-2:], CC['cuff_gold'], w * sw * 1.02)
        return o
    if CC.get('shorts', True) and color == LINE and not loop and desc == 'outline' and 0.055 * S < width_px < 0.075 * S:   # contorno da bermuda do kit
        sp = _cut(pts, 0.62)
        return _out0(sp, LINE, (width_px - 0.0128 * S) * 1.45 + 0.010 * S)
    if not CC.get('shorts', True) and desc.startswith('perna_contorno_'):
        return _out0(pts, LINE, width_px + PG.LEG_W * 0.6)
    if not CC.get('shorts', True) and desc.startswith('perna_'):
        return _out0(pts, color, width_px * 1.6)
    if desc.startswith('bermuda_'):              # bermuda larga e curta (acima do joelho)
        sp = _cut(pts, 0.62)
        return _out0(sp, color, width_px * 1.45) + _out0(sp[-2:], '#6b7a38', width_px * 1.45 * 0.35)
    if desc == 'costura' or color == '#d9efe6':
        return ''
    if desc in ('suspensorio', 'suspensorio_costas', 'bolso'):   # o Elad não usa suspensório; bolsos desenhados em outfit_layers
        return ''
    if desc == 'lenco_contorno':                 # lenço vermelho com o nó do lado
        b = pts[4]
        k = ell(b[0] - 0.006 * S, b[1] + 0.012 * S, 0.016 * S, 0.013 * S, 18)
        p1 = [(b[0] - 0.004 * S, b[1] + 0.018 * S), (b[0] + 0.010 * S, b[1] + 0.050 * S), (b[0] + 0.024 * S, b[1] + 0.044 * S), (b[0] + 0.010 * S, b[1] + 0.014 * S)]
        return (_out0(pts, color, width_px, True) + _reg0(p1, '#f0493a') + _out0(p1, LINE, 0.004 * S, loop=True)
                + _reg0(k, '#f0493a') + _out0(k, LINE, 0.005 * S, loop=True))
    if desc == 'cinto':
        m = pts[len(pts) // 2]
        if CC.get('belt') is None:
            return ''
        return (_out0(pts, CC['belt'], 0.034 * S, blend=blend)
                + _reg0(ell(m[0], m[1], 0.022 * S, 0.014 * S, 4), CC['buckle'], blend=blend)
                + _out0(ell(m[0], m[1], 0.022 * S, 0.014 * S, 4), LINE, 0.004 * S, loop=True, blend=blend))
    if desc.startswith('cabeca'):
        pts = xf(pts)
    return _out0(pts, color, width_px, loop, widths, blend, amount, desc)


def region(pts, color, blend=0, invert=False, amount=1.0, feather=0.0, desc='region'):
    if desc.startswith('cabeca'):
        pts = xf(pts)
    if desc.startswith('mao_'):                  # mão desenhada com dedos (aberta, apontando, fechada, segurando)
        cx, cy = _mid(pts)
        k = desc[-1]
        return hand(cx, cy, ARMDIR.get(k, math.pi / 2), (CURP.get('hand_shape') or {}).get(k, 'relax'), k)
    if desc.startswith('sapato_'):
        _SAP.append(tuple(pts[:4]))
        for _ in range(3):                       # bota limpa: tira o tremor do contorno (no detalhe do pé ele vira ponta amassada)
            n_ = len(pts)
            pts = [((pts[i - 1][0] + 2 * pts[i][0] + pts[(i + 1) % n_][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[(i + 1) % n_][1]) / 4) for i in range(n_)]
        pts = [(x, y + 0.006 * S) for x, y in pts]   # # bota marrom (borda engrossada por igual: o pivô do pé travado não muda) + meia branca
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        cx, top = (min(xs) + max(xs)) / 2, min(ys)
        sock = ell(cx, top - 0.012 * S, 0.019 * S, 0.020 * S, 20)
        cuff = ell(cx, top + 0.004 * S, 0.026 * S, 0.012 * S, 20)
        so = (_reg0(sock, '#f7f3ea') + _out0(sock, LINE, 0.005 * S, loop=True)) if CC.get('sock', True) else ''
        return (so
                + _out0(pts, LINE, 0.034 * S, loop=True) + _out0(pts, BOOT, 0.020 * S, loop=True) + _reg0(pts, BOOT)
                + _reg0(cuff, BOOT_DK) + _out0(cuff, LINE, 0.005 * S, loop=True)
                + (_out0([(cx - 0.010 * S, top + 0.016 * S), (cx + 0.008 * S, top + 0.026 * S)], '#ffffff', 0.004 * S)
                + _out0([(cx + 0.008 * S, top + 0.016 * S), (cx - 0.010 * S, top + 0.026 * S)], '#ffffff', 0.004 * S) if CC.get('laces', True) else ''))
    return _reg0(pts, color, blend, invert, amount, feather, desc)


PG.outline, PG.region = outline, region

# --- cabelo do kit desligado: o Elad tem o próprio
PG.hair_top = lambda *a, **k: []
PG.hair_mass = lambda *a, **k: []
PG.hair_tufts = lambda *a, **k: []
PG.hair_wild = lambda *a, **k: []

_hb0, _hf0 = ES.hair_back, ES.hair_front


def _yaw(hth):
    return PG.face_yaw(hth)


def hair_back(sty, head_c, hth, htilt, bo, lw, P):
    if P.get('style') not in CAST:
        return _hb0(sty, head_c, hth, htilt, bo, lw, P)
    R = R_()
    XF.clear()
    t = dict(sx=1.0, sy_top=1.0, sy_bot=1.0, pinch=0.0, bulge=0.0)
    t.update(P.get('xf', {}))
    if 'xf' not in P and P.get('jaw'):                 # fala: o queixo desce nas vogais abertas (o rosto estica)
        t['sy_bot'] *= 1.0 + 0.16 * P['jaw']
        t['sx'] *= 1.0 - 0.03 * P['jaw']
    XF.update(c=head_c, sx=HEAD['sx'] * t['sx'], sy_top=HEAD['sy_top'] * t['sy_top'], sy_bot=HEAD['sy_bot'] * t['sy_bot'], pinch=t['pinch'], bulge=t['bulge'])
    out = []
    sm = P.get('smear')
    if sm:                                       # smear desenhado: a cabeça esticada num rastro sólido + linhas de velocidade
        dmax = max(d for d, _ in sm)
        e = []
        for i in range(41):
            t = math.pi * i / 40
            e.append((head_c[0] + R * 0.95 * math.cos(t), head_c[1] + dmax * math.sin(t) * 1.0 + 0.0))
        e = [(x, y) for x, y in e] + [(head_c[0] - R * 0.95, head_c[1]), (head_c[0] + R * 0.95, head_c[1])][::-1][:0]
        e = bo.wob(xf(e), 1.0, True)
        out += [_reg0(e, SKIN), _out0(e, LINE, 0.008 * S, loop=True)]
        for gx in (-0.75, -0.35, 0.05, 0.45, 0.8):
            y0 = head_c[1] + dmax * 0.6
            out.append(_out0([(head_c[0] + gx * R * 1.15, y0), (head_c[0] + gx * R * 1.15, y0 + dmax * (0.8 + 0.3 * abs(gx)))], LINE, 0.005 * S))
    a = _yaw(hth)
    if CC.get('hairdo') == 'long':               # cabelo comprido em cachos até o ombro: duas cortinas atrás das orelhas
        cx, cy = head_c
        sa = math.sin(a)
        for sd in (-1, 1):
            vis = math.cos(a + sd * math.pi / 2 * 0.0)
            x0 = cx + sd * 0.80 * R + 0.25 * R * sa
            pts = [(x0 - sd * 0.10 * R, cy - 0.85 * R), (x0 + sd * 0.45 * R, cy - 0.30 * R)]
            for j in range(7):                           # borda de fora em cachos
                pts.append((x0 + sd * (0.50 + 0.10 * (j % 2)) * R, cy + (-0.10 + 0.22 * j) * R))
            pts += [(x0 + sd * 0.30 * R, cy + 1.42 * R), (x0 + sd * 0.05 * R, cy + 1.30 * R), (x0 - sd * 0.05 * R, cy + 0.95 * R), (x0 - sd * 0.10 * R, cy + 0.20 * R)]
            pts = bo.wob([PG.rot_about(q, head_c, htilt) for q in pts], 0.8, True)
            out += [_rx(pts, HAIR), _ox(pts, LINE, 0.009 * S, loop=True)]
            for j in range(3):
                c0 = (x0 + sd * 0.25 * R, cy + (0.15 + 0.38 * j) * R)
                out.append(_ox(bo.wob([c0, (c0[0] + sd * 0.12 * R, c0[1] + 0.10 * R), (c0[0], c0[1] + 0.20 * R)], 0.4), HAIR_DK, 0.008 * S))
    for side in (-1, 1):                         # orelhas (atrás do contorno da cabeça)
        s = math.sin(a + side * math.pi / 2)
        if abs(s) < 0.85:
            continue
        ex = head_c[0] + R * CC.get('ear_x', 0.97) * s
        ey = head_c[1] + CC.get('ear_y', 0.12) * R
        e = bo.wob(ell(ex, ey, CC.get('ear_r', (0.17, 0.21))[0] * R * min(1, abs(s) * 1.3), CC.get('ear_r', (0.17, 0.21))[1] * R, 24), 0.6, True)
        e = [PG.rot_about(q, head_c, htilt) for q in e]
        out += [_rx(e, SKIN), _ox(e, LINE, 0.009 * S, loop=True)]
        if abs(s) > 0.6:
            c = [PG.rot_about(q, head_c, htilt) for q in [(ex + 0.05 * R * s, ey - 0.08 * R), (ex - 0.02 * R * s, ey), (ex + 0.04 * R * s, ey + 0.08 * R)]]
            out.append(_ox(c, '#c98a6a', 0.005 * S))
    return out


ES.hair_back = hair_back


def _hair_cap(head_c, hth, htilt, bo, P):
    """Cabelo do Elad: calota marrom com franja em mechas na testa, mecha da têmpora, topete-gancho."""
    R = R_()
    a = _yaw(hth)
    cf = math.cos(a)
    sp = P.get('spike', 0.0)                      # cabelo arrepiado no susto (0..1)
    cx, cy = head_c
    hd = CC.get('hairdo', 'elad')
    if hd == 'bald':
        if CC.get('hat_on') and not P.get('noHat'):
            return whisker_tips(head_c, hth, htilt, bo) if math.cos(_yaw(hth)) < -0.1 else []
        return side_hair(head_c, hth, htilt, bo)
    hat_on = bool(CC.get('hat_on')) and not P.get('noHat')
    ys = (0.42 + 0.12 * abs(math.sin(a))) if cf > -0.6 else 0.55            # até onde o cabelo desce nas laterais
    t0 = math.asin(ys)
    top = []
    n = 34
    for i in range(n + 1):                        # arco: da lateral esquerda, por cima, até a direita
        t = math.pi - t0 + (math.pi + 2 * t0) * i / n
        rr = 1.08
        if sp and math.sin(t) < -0.3:
            rr += sp * 0.25 * max(0, math.sin(t * 11 + 1))
        y_ = cy + rr * R * math.sin(t)
        if hat_on:
            y_ = max(y_, cy - 0.95 * R)
        top.append((cx + rr * R * math.cos(t), y_))
    fr = []
    if cf > -0.6:
        sx = 0.45 * R * math.sin(a)                # a franja acompanha o giro do rosto
        fl = CC.get('fringe', -0.64) - 0.10 * P.get('brow_up', 0.0)
        A_ = CC.get('fringe_amp', 1.0)
        ctrl = [(0.97, ys), (0.93, 0.05), (0.84, -0.30), (0.72, fl + 0.18 * A_), (0.50, fl + 0.02 * A_), (0.34, fl + 0.20 * A_),
                (0.22, fl - 0.02 * A_), (0.02, fl - 0.16 * A_), (-0.12, fl + 0.14 * A_), (-0.22, fl - 0.06 * A_), (-0.52, fl + 0.02 * A_),
                (-0.72, fl + 0.20 * A_), (-0.84, -0.30), (-0.93, 0.05), (-0.97, ys)]
        if CC.get('fringe_flip'):
            ctrl = [(-u, v) for u, v in ctrl[::-1]]
        sg = 1 if math.sin(a) >= 0 else -1
        for u, v in ctrl:
            w = max(0.0, 1 - u * u) ** 0.5
            back = max(0.0, -u * sg) * abs(math.sin(a)) * 1.6       # de perfil, a nuca fica coberta
            v = v + (ys + 0.05 - v) * min(1.0, back)
            fr.append((cx + u * R + sx * w, cy + v * R))
    shp = [PG.rot_about(q, head_c, htilt) for q in top + fr]
    shp = bo.wob(shp, 0.8, True)
    out = [_rx(shp, HAIR), _ox(shp, LINE, 0.010 * S, loop=True)]
    # brilho e tom escuro
    hl = [PG.rot_about((cx + 0.75 * R * math.cos(t), cy + 0.80 * R * math.sin(t)), head_c, htilt) for t in [math.pi * (1.15 + 0.05 * i) for i in range(5)]]
    out.append(_ox(bo.wob(hl, 0.4), HAIR_LT, 0.012 * S))
    if hd != 'elad' or hat_on:
        return out
    # topete-gancho (marca do Elad) no alto, para trás
    bx = -0.25 * math.sin(a)
    root = (cx + bx * R, cy - 1.0 * R)
    flick = 1 + 0.6 * sp + P.get('curl_up', 0.0)
    lag = P.get('curl_lag', 0.0)                  # o topete atrasa e assenta depois do corpo (overlap)
    curl = [root, (root[0] - 0.05 * R, root[1] - 0.25 * R * flick), (root[0] + 0.15 * R, root[1] - 0.42 * R * flick),
            (root[0] + 0.48 * R, root[1] - 0.46 * R * flick), (root[0] + 0.30 * R, root[1] - 0.34 * R * flick),
            (root[0] + 0.14 * R, root[1] - 0.20 * R * flick), (root[0] + 0.22 * R, root[1] + 0.02 * R)]
    curl = [curl[0]] + [(x + lag * R * 0.55 * (root[1] - y) / (0.46 * R), y) for x, y in curl[1:]]
    curl = bo.wob([PG.rot_about(q, head_c, htilt) for q in curl], 0.6, True)
    out = [_rx(curl, HAIR), _ox(curl, LINE, 0.009 * S, loop=True)] + out
    return out


def pop_eyes(lens, P, bo):
    """Olhos saltando PARA FORA da cabeça em molas desenhadas (take)."""
    k = P.get('pop', 0.0)
    if not k or not lens:
        return []
    R = R_()
    out, balls = [], []
    for ex, ey, rx, ry, side, v in lens:
        (cx, cy), = xf([(ex, ey)])
        rad = 0.31 * R * (1 + 1.45 * k)               # 1,5 a 2x a cabeça no pico
        bx = cx + side * (0.62 * R * k + rad * 0.40)
        by = cy - 0.55 * R * k - 0.25 * rad
        # TALO de pele (Tex Avery): sai do buraco vazio dentro do aro e segura o olho; afina perto do olho
        mx, my = (cx + bx) / 2 - side * 0.10 * R * k, (cy + by) / 2 + 0.06 * R * k
        sp = [((1 - u) ** 2 * cx + 2 * (1 - u) * u * mx + u * u * bx, (1 - u) ** 2 * cy + 2 * (1 - u) * u * my + u * u * by) for u in [i / 10 for i in range(11)]]
        L_, R_s = [], []
        for i, (px, py) in enumerate(sp):
            qx, qy = sp[min(i + 1, 10)][0] - sp[max(i - 1, 0)][0], sp[min(i + 1, 10)][1] - sp[max(i - 1, 0)][1]
            Ln = math.hypot(qx, qy) or 1
            w = (0.14 - 0.06 * i / 10) * R
            L_.append((px - qy / Ln * w, py + qx / Ln * w)); R_s.append((px + qy / Ln * w, py - qx / Ln * w))
        tube = bo.wob(L_ + R_s[::-1], 0.4, True)
        out += [_reg0(tube, SKIN, desc='talo_olho'), _out0(L_, LINE, 0.012 * S), _out0(R_s, LINE, 0.012 * S),
                _out0(bo.wob([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(L_[2:9], R_s[2:9])], 0.3), '#e0504c', 0.003 * S)]   # nervo
        st_ = P.get('pop_st', 0.0)
        ang = math.atan2(by - my, bx - mx)
        balls.append((bx, by, rad, side, st_, ang))
    for bx, by, rad, side, st_, ang in balls:
        e = ell(bx, by, rad, rad * (1.04 + 0.08 * P.get('pop_sq', 0.0)), 48)
        if st_:                                            # STRETCH ao longo do talo (sai/volta) ou SQUASH
            ca, sa = math.cos(ang), math.sin(ang)
            e = [(bx + ((x - bx) * ca + (y - by) * sa) * (1 + st_) * ca - (-(x - bx) * sa + (y - by) * ca) / (1 + 0.6 * st_) * sa,
                  by + ((x - bx) * ca + (y - by) * sa) * (1 + st_) * sa + (-(x - bx) * sa + (y - by) * ca) / (1 + 0.6 * st_) * ca) for x, y in e]
        e = bo.wob(e, 1.0, True)
        out += [_reg0(e, '#fbfbf6', desc='olho_saltado'), _out0(e, LINE, 0.010 * S, loop=True)]
        for vv in range(4):                            # veias
            a0 = 2.2 + vv * 0.9 + side * 0.3
            vp = [(bx + rad * 0.97 * math.cos(a0), by + rad * 0.97 * math.sin(a0)), (bx + rad * 0.72 * math.cos(a0 + 0.12), by + rad * 0.72 * math.sin(a0 + 0.12)),
                  (bx + rad * 0.60 * math.cos(a0 - 0.05), by + rad * 0.60 * math.sin(a0 - 0.05))]
            out.append(_out0(bo.wob(vp, 0.6), '#e0504c', 0.004 * S))
        ir = rad * 0.40
        px, py = bx - side * rad * 0.05, by + rad * 0.05
        out += [_reg0(ell(px, py, ir, ir, 30), '#3b2a1e'), _reg0(ell(px, py, ir * 0.45, ir * 0.45, 20), LINE),
                _reg0(ell(px - ir * 0.35, py - ir * 0.40, ir * 0.25, ir * 0.25, 14), '#ffffff'),
                _out0(bo.wob(ell(bx, by, rad * 0.86, rad * 0.86, 40)[24:34], 0.4), (1, 1, 1, 1), 0.012 * S)]
    return out


def face_layers(head_c, hth, htilt, P, bo):
    if P.get('style') not in CAST:
        return _face0(head_c, hth, htilt, P, bo)
    R = R_()
    out = []
    a = _yaw(hth)
    cf = math.cos(a)
    expr = P.get('expr', 'neutral')
    blink = float(P.get('blink', 0.0) or 0.0)
    look = P.get('look', (0.0, 0.0))
    shock = expr == 'shock'
    gw = 0.0
    if cf > -0.1:
        # rubor
        for side in (-1, 1):
            (bx, by), v = PG.hpt(head_c, hth, side * 0.62 - EYE_BACK * math.sin(a), -0.40, htilt)
            if v > 0.2:
                out.append(_rx(ell(bx, by, 0.17 * R * v, 0.10 * R, 20), (0.97, 0.45, 0.48, 0.45), feather=6))
    out += _hair_cap(head_c, hth, htilt, bo, P)
    for side in (-1, 1):                         # orelha por cima do rosto (de perfil/3-4)
        s_ = math.sin(a + side * math.pi / 2)
        if abs(s_) < 0.85 and math.cos(a + side * math.pi / 2) > -0.2:     # de perfil (s_=0) a orelha fica no MEIO da cabeça
            ex, ey = head_c[0] + R * 0.97 * s_ * 0.85, head_c[1] + CC.get('ear_y', 0.12) * R
            if EYE_BACK and abs(s_) < 0.5:              # PERFIL: orelha em forma de C (não um círculo que parece olho), um pouco atrás do meio
                fs_ = 1 if math.sin(a) > 0 else -1
                ex -= fs_ * 0.10 * R
                prof_e = [(0.00, -0.24), (0.07, -0.21), (0.11, -0.12), (0.10, 0.00), (0.07, 0.10), (0.02, 0.18), (-0.04, 0.21), (-0.08, 0.16),
                          (-0.07, 0.06), (-0.06, -0.06), (-0.06, -0.17)]
                e = bo.wob([(ex - fs_ * u * R, ey + v_ * R) for u, v_ in prof_e], 0.5, True)
                inner = [(ex - fs_ * 0.03 * R, ey - 0.13 * R), (ex - fs_ * 0.07 * R, ey - 0.05 * R), (ex - fs_ * 0.04 * R, ey + 0.04 * R), (ex + fs_ * 0.01 * R, ey + 0.08 * R)]
                out += [_rx(e, SKIN), _rx([(x_ + fs_ * 0.025 * R, y_) for x_, y_ in e], (0.75, 0.42, 0.32, 0.35), blend=13), _ox(e, LINE, 0.009 * S, loop=True),
                        _ox(inner, '#b8735a', 0.006 * S)]
                continue
            e = bo.wob(ell(ex, ey, 0.15 * R, CC.get('ear_r', (0.17, 0.21))[1] * R, 24), 0.6, True)
            out += [_rx(e, SKIN), _ox(e, LINE, 0.009 * S, loop=True),
                    _ox([(ex + 0.04 * R, ey - 0.08 * R), (ex - 0.03 * R, ey), (ex + 0.03 * R, ey + 0.08 * R)], '#c98a6a', 0.005 * S)]
    if cf <= -0.1:
        return out
    # sobrancelhas grossas
    up = P.get('brow_up', 0.25 if shock else 0.0)
    brows = []
    bk = P.get('brow_k', 1.0)
    for side in (-1, 1):
        (bx, by), v = PG.hpt(head_c, hth, side * CC.get('brow_u', 0.48) - EYE_BACK * math.sin(a), CC.get('brow_vy', 0.36) + up + (0.04 * (bk - 1) if not CC.get('glasses', True) else 0), htilt)
        if v < 0.1:
            continue
        w = 0.26 * R * max(0.35, v) * (1 + 0.35 * (bk - 1))
        tilt = ({'angry': 0.07, 'sad': -0.07, 'shock': -0.03}.get(expr, 0.0) + 0.10 * P.get('brow_ang', 0.0)) * R
        arch = 0.05 * R * P.get('brow_arch', 1.0)
        br = [(bx - side * w, by + tilt), (bx, by - arch), (bx + side * w, by - tilt * 0.3)]
        bw = CC.get('brow_w', 1.0) * bk
        brows.append(_ox(bo.wob(br, 0.5), LINE, 0.095 * R * bw))
        brows.append(_ox(bo.wob(br, 0.5), CC.get('brow') or HAIR, 0.060 * R * bw))
    if CC.get('glasses', True):
        out += brows
        brows = []
    # óculos redondos com olhão branco
    es = P.get('eye_scale', 1.0)
    lens = []
    for side in (-1, 1):
        gl = CC.get('glasses', True)
        (ex, ey), v = PG.hpt(head_c, hth, side * (CC.get('lens_u', 0.54) if gl else CC.get('eye_u', 0.42)) - (EYE_BACK * 0.36 if gl else EYE_BACK) * math.sin(a), CC.get('eye_vy', -0.04) if gl else CC.get('eye_vy0', 0.0), htilt)   # óculos de perfil: meia lente na frente
        if v < (0.45 if gl else 0.35):
            continue
        rx, ry = (CC.get('lens_r', (0.50, 0.42))[0] * R * max(0.3, v) * es, CC.get('lens_r', (0.50, 0.42))[1] * R * es) if gl else (CC['eye'][0] * R * max(0.3, v) * es, CC['eye'][1] * R * es)
        if shock:
            rx, ry = rx * 1.06, ry * 1.06
        lens.append((ex, ey, rx, ry, side, v))
    sa_ = math.sin(a)
    if LENS_V5 and CC.get('glasses', True) and EYE_BACK and abs(sa_) > 0.15 and lens:
        fs_ = 1 if sa_ > 0 else -1
        far = min(lens, key=lambda l: l[5]) if len(lens) == 2 else None
        adj = []
        for l in lens:
            ex, ey, rx, ry, side, v = l
            if l is not far:                          # a da frente: a borda (com o aro) fica dentro do contorno da cabeça
                over = 0.0
                for t in range(24):
                    px_, py_ = ex + rx * math.cos(2 * math.pi * t / 24), ey + ry * math.sin(2 * math.pi * t / 24)
                    h = math.sqrt(max(0.0, (0.90 * R) ** 2 - (py_ - head_c[1]) ** 2))
                    over = max(over, fs_ * (px_ - head_c[0]) - h)
                ex -= fs_ * over
            adj.append((ex, ey, rx, ry, side, v))
        lens = adj
        if far is not None:
            (nxx, _), _ = PG.hpt(head_c, hth, 0.0, CC.get('nose_vy', -0.40), htilt, rr=1.02)
            FARV[0] = (nxx, fs_, min(range(2), key=lambda i: lens[i][5]))
    if len(lens) == 2 and CC.get('glasses', True):
        (x1, y1, rx1, _, _, _), (x2, y2, rx2, _, _, _) = lens
        a_, b_ = (x1 + rx1, y1), (x2 - rx2, y2)
        if a_[0] > b_[0]:
            a_, b_ = (x2 + rx2, y2), (x1 - rx1, y1)
        out.append(_ox([a_, ((a_[0] + b_[0]) / 2, a_[1] - 0.06 * R), b_], LINE, 0.035 * R))
    global FARCLIP
    for li, (ex, ey, rx, ry, side, v) in enumerate(lens):
        FARCLIP = (FARV[0][0], FARV[0][1]) if (FARV[0] and FARV[0][2] == li and len(lens) == 2) else None
        if FARCLIP and FARCLIP[1] * (FARCLIP[0] - (ex - FARCLIP[1] * rx)) < 0.9 * rx:
            continue                                  # quase toda escondida atrás do nariz: não desenha a lasca
        rim = clip_head(bo.wob(ell(ex, ey, rx, ry, 40), 0.5, True), head_c)
        popped = bool(P.get('pop'))
        out.append(_rx(rim, SKIN if popped else GLASS_W, desc='buraco_vazio' if popped else 'olho_branco'))
        if popped:                                         # o olho SAIU: dentro do aro só pele + buraco raso (sem olho, sem pupila)
            out.append(_rx(clip_head(bo.wob(ell(ex, ey + 0.03 * R, rx * 0.55, ry * 0.50, 28), 0.4, True), head_c), (0.85, 0.58, 0.46, 0.35)))
            out.append(_ox(clip_head(bo.wob(ell(ex, ey + 0.03 * R, rx * 0.55, ry * 0.50, 28)[2:14], 0.3), head_c), (0.55, 0.30, 0.25, 0.6), 0.012 * R))
        # pupila: ponto preto (muda por expressão)
        pr = 0.075 * R * (0.7 if shock else 0.80) * P.get('pupil', 1.0)
        px = ex + look[0] * rx * 0.35 + 0.05 * R * math.sin(a)
        py = ey + look[1] * ry * 0.3 + 0.02 * R
        if blink >= 0.75:
            lid = [(ex - rx * 0.85, ey + 0.02 * R), (ex, ey + 0.10 * R), (ex + rx * 0.85, ey + 0.02 * R)]
            out.append(_rx([(ex - rx, ey + 0.02 * R)] + [(ex + rx * math.cos(t), ey + ry * math.sin(t)) for t in [math.pi + math.pi * i / 16 for i in range(17)]] + [(ex + rx, ey + 0.02 * R)], SKIN))
            out.append(_ox(bo.wob(lid, 0.4), LINE, 0.030 * R))
        else:
            arregalado = shock or P.get('arregala', 0.0) > 0.5          # olhão redondo só no susto/surpresa (regra do dono, 16/12)
            if not popped and (expr in ('angry', 'suspicious', 'smug', 'sad') or 0.25 <= blink < 0.75 or (not arregalado and CC.get('glasses', True))):
                drop = 0.55 if blink >= 0.25 else ({'sad': 0.35}.get(expr, 0.40) if expr in ('angry', 'suspicious', 'smug', 'sad') else 0.30)
                yl = ey - ry + drop * ry
                lid = [(ex + rx * math.cos(t), ey + ry * math.sin(t)) for t in [math.pi + math.pi * i / 16 for i in range(17)]]
                lid = [(x, min(y, yl + (0.10 * R * (x - ex) / rx * side if expr == 'angry' else 0))) for x, y in lid]
                out.append(_rx(lid + [(ex + rx, ey - ry * 1.2), (ex - rx, ey - ry * 1.2)][:0], SKIN))
                out.append(_ox([(ex - rx * 0.95, yl + (-0.10 * R * side if expr == 'angry' else 0)), (ex + rx * 0.95, yl + (0.10 * R * side if expr == 'angry' else 0))], LINE, 0.028 * R))
            if not P.get('pop'):
                if blink < 0.25 and CC.get('glasses', True) and arregalado:   # o olho grande dentro do aro (contorno fino): só arregalado
                    esq = P.get('eye_sq', 0.0)
                    eo = clip_head(bo.wob(ell(ex, ey + 0.02 * R + esq * 0.15 * ry, rx * 0.70 * (1 + esq), ry * 0.78 * (1 - esq), 30), 0.4, True), head_c)
                    out.append(_ox(eo, (0.35, 0.33, 0.36, 0.55), 0.018 * R, loop=True))
                out.append(_rx(clip_head(ell(px, py, pr * max(0.5, v) * (1 + P.get('eye_sq', 0.0)), pr * (1 - P.get('eye_sq', 0.0)), 14), head_c, 0.96), LINE, desc='pupila'))
                out += _lids(P, ex, ey, rx, ry, head_c, blink)
            if shock and not popped:
                out.append(_ox(bo.wob(ell(px, py, pr * 2.6, pr * 2.6, 18), 0.3, True), (0.1, 0.08, 0.08, 0.25), 0.006 * R, loop=True))
        if not CC.get('glasses', True):           # olho sem óculos: contorno grosso e brilho
            if not P.get('eye_arc') and blink < 0.75:
                out.append(_ox(rim, LINE, 0.045 * R, loop=True, desc='olho_contorno'))
            continue
        # reflexo e aro
        out.append(_ox(clip_head(bo.wob(ell(ex, ey, rx * 0.86, ry * 0.86, 36)[22:32], 0.3), head_c), (1, 1, 1, 0.45 if popped else 0.9), 0.04 * R))
        out.append(_ox(rim, LINE, 0.085 * R, loop=True, desc='aro'))
        out.append(_ox(clip_head(ell(ex, ey, rx * 0.90, ry * 0.90, 40), head_c), (1, 1, 1, 0.95), 0.03 * R, loop=True))
        out.append(_ox(clip_head(bo.wob(ell(ex, ey, rx * 0.84, ry * 0.84, 40), 0.3, True), head_c), LINE, 0.016 * R, loop=True))
        # haste até a orelha
        if EYE_BACK and abs(math.sin(a)) > 0.75:      # PERFIL: a haste vai da lente até a orelha
            fs_ = 1 if math.sin(a) > 0 else -1
            out.append(_ox([(ex - fs_ * rx * 0.95, ey - 0.02 * R), (head_c[0] - fs_ * 0.02 * R, ey + 0.02 * R)], LINE, 0.04 * R))
            continue
        if abs(math.sin(a)) > 0.2 or True:
            ox = ex + side * rx
            if (side > 0) == (math.sin(a) < 0) or abs(math.sin(a)) < 0.2:
                out.append(_ox([(ox, ey), (ox + side * CC.get('temple_len', 0.12) * R, ey + 0.04 * R)], LINE, 0.04 * R))
    FARCLIP = None
    FARV[0] = None
    # nariz
    (nx, ny), nv = PG.hpt(head_c, hth, 0.0, CC.get('nose_vy', -0.40), htilt, rr=1.10)
    if nv > -0.2:
        n = bo.wob(ell(nx, ny, CC['nose'][0] * R, CC['nose'][1] * R, 24), 0.4, True)
        out += [_rx(n, CC.get('nose_col', '#f5ad86')), _ox(n, LINE, 0.030 * R, loop=True), _rx(ell(nx + 0.05 * R, ny - 0.06 * R, 0.045 * R, 0.035 * R, 10), (1, 1, 1, 0.7))]
    out += beard_layers(head_c, hth, htilt, bo, P)
    # boca
    (mx, my), mv = PG.hpt(head_c, hth, 0.02, CC.get('mouth_vy', -0.66), htilt)   # rev6: boca grande, logo abaixo do bigode
    vis_m = P.get('mouth')
    jaw = P.get('jaw', 0.0)
    sq = max(0.45, mv)
    if P.get('teeth'):
        (tx, ty), tv = PG.hpt(head_c, hth, 0.02, CC.get('teeth_vy', -0.74), htilt)
        out += teeth_mouth(P, tx, ty, max(0.5, min(1.0, tv / 0.67)), bo)
    elif vis_m == 'M':                                     # M/B/P: lábios apertados, largos
        hw = 0.27 * R * sq
        out += [_ox(bo.wob([(mx - hw, my + 0.10 * R), (mx, my + 0.13 * R), (mx + hw, my + 0.10 * R)], 0.3), LINE, 0.036 * R, desc='boca'),
                _ox(bo.wob([(mx - hw * 0.55, my + 0.20 * R), (mx + hw * 0.55, my + 0.20 * R)], 0.3), SKIN_SH, 0.030 * R)]
    elif shock or vis_m in ('A', 'E', 'O', 'U', 'D', 'C', 'BIG') or jaw > 0:
        # larguras >= 40% do bigode (exceto U, que é bico); alturas crescem com o queixo
        mw, mh = {'A': (0.30, 0.24), 'D': (0.30, 0.24), 'C': (0.30, 0.20), 'E': (0.32, 0.12), 'O': (0.20, 0.24), 'U': (0.13, 0.13),
                  'BIG': (0.36, 0.34)}.get(vis_m, (0.24, 0.30))
        if vis_m not in ('U', 'E'):
            mh += jaw * 0.10
            mw += jaw * 0.04
        big = vis_m == 'BIG' or shock
        mh = min(mh, 0.42)
        # a boca aberta NUNCA passa do contorno de baixo do rosto (sobe primeiro, depois diminui)
        dxh = (mx - head_c[0]) / R
        lim = head_c[1] + 0.93 * R * math.sqrt(max(0.0, 1 - min(0.95, dxh * dxh)))
        over = (my + mh * R * 1.45) - lim
        if over > 0:
            up = min(over, 0.10 * R); my -= up; over -= up
            if over > 0:
                mh = max(0.06, mh - over / (1.45 * R))
        cy_ = my + mh * R * 0.45
        if vis_m == 'E':                                   # E: larga e baixa (retângulo de cantos redondos)
            o = [(mx + mw * R * sq * math.cos(a_) * (abs(math.cos(a_)) ** -0.4 if abs(math.cos(a_)) > 1e-3 else 1) * min(1, 1), cy_ + mh * R * math.sin(a_)) for a_ in [2 * math.pi * i / 30 for i in range(30)]]
            o = [(mx + max(-mw, min(mw, (x - mx) / (R * sq))) * R * sq, y) for x, y in o]
        else:
            o = ell(mx, cy_, mw * R * sq, mh * R, 30)
        o = bo.wob(o, 0.4, True)
        out += [_rx(o, '#7a1c24', desc='boca_aberta')]
        if vis_m != 'U':                                   # língua
            out.append(_rx(ell(mx + 0.03 * R * sq, cy_ + mh * R * 0.66, mw * R * sq * 0.50, mh * R * 0.26, 20), '#f2768a'))
        if big or vis_m in ('A', 'D', 'E'):                # dentes de cima
            tw = mw * R * sq * 0.78
            ty0 = max(cy_ - mh * R * 0.80, my + 0.05 * R)        # logo abaixo do bigode, para aparecer
            out.append(_rx([(mx - tw, ty0), (mx + tw, ty0), (mx + tw * 0.90, ty0 + 0.08 * R), (mx - tw * 0.90, ty0 + 0.08 * R)], '#fbf8f2'))
        if vis_m == 'U':                                   # bico: lábio em volta
            out.append(_ox(o, SKIN_SH, 0.05 * R, loop=True))
        out.append(_ox(o, LINE, 0.030 * R, loop=True, desc='boca'))
    else:
        if expr in ('happy', 'smug'):
            m = [(mx - 0.13 * R * sq, my - 0.02 * R), (mx, my + 0.08 * R), (mx + 0.13 * R * sq, my - 0.04 * R)]
        elif expr in ('sad', 'angry'):
            m = [(mx - 0.10 * R * sq, my + 0.06 * R), (mx, my), (mx + 0.10 * R * sq, my + 0.06 * R)]
        else:
            m = [(mx - 0.08 * R * sq, my + 0.02 * R), (mx + 0.08 * R * sq, my + 0.02 * R)]
        out.append(_ox(bo.wob(m, 0.4), LINE, 0.030 * R, desc='boca'))
    # bigodão
    (sx, sy), sv = PG.hpt(head_c, hth, 0.0, CC.get('stache_vy', -0.58), htilt)
    sk = CC.get('stache_kind', 'handlebar')
    if sk != 'handlebar':
        out += stache_alt(sk, sx, sy, sv, head_c, hth, htilt, bo, shock)
    elif sv > -0.1:
        w = 0.62 * R * max(0.45, sv)
        lift = 0.06 * R if shock else 0.0
        st = []
        for sgn in (1, -1):
            prof = [(0, -0.12), (0.3, -0.17), (0.6, -0.13), (0.85, -0.05), (1.0, -0.04), (1.12, -0.12), (1.10, 0.00),
                    (0.92, 0.07), (0.65, 0.13), (0.35, 0.13), (0.10, 0.09), (0.0, 0.05)]
            pts = [(sx + sgn * w * u, sy + v * R - lift * min(1, u)) for u, v in prof]
            st += pts if sgn > 0 else pts[::-1]
        st = bo.wob(st, 0.6, True)
        out += [_rx(st, CC.get('stache_col') or STACHE, desc='bigode'), _ox(st, LINE, 0.030 * R, loop=True)]
        out.append(_ox(bo.wob([(sx - w * 0.6, sy - 0.02 * R), (sx - w * 0.2, sy - 0.05 * R)], 0.3), HAIR_LT, 0.018 * R))
    if CC.get('brows_over_hat') and CC.get('hat_on') and not P.get('noHat'):
        CURP['_brows'] = brows                    # v4: sobrancelha desenhada depois do chapéu (não some embaixo da aba)
    else:
        out += brows
    out += fx_layers(P, head_c, hth, htilt, bo)
    out += pop_eyes(lens, P, bo)
    XF.clear()
    return out


_face0 = PG.face_layers
PG.face_layers = face_layers
ES.face_extras = lambda *a, **k: []


_ol0, _of0 = ES.outfit_layers, ES.outfit_front
OUTFIT_IN, OUTFIT_FR = {}, {}


def outfit_layers(kind, tor, body_pt, ct, bo):
    if ES._CUR[0] not in CAST:
        return _ol0(kind, tor, body_pt, ct, bo)
    if ES._CUR[0] != 'elad':
        return OUTFIT_IN.get(kind, lambda *a: [])(tor, body_pt, ct, bo)
    out = []
    O = sif.BLEND_ONTO
    if ct > -0.2:                                 # colete aberto: camisa verde-água no meio
        L_ = [p for p, vv in (body_pt(-0.30, 1.05 - i * 0.085) for i in range(11)) if vv > -0.1]
        R_s = [p for p, vv in (body_pt(0.30, 1.05 - i * 0.085) for i in range(11)) if vv > -0.1]
        if len(L_) > 2 and len(R_s) > 2:
            sh = bo.wob(L_ + R_s[::-1], 0.6, True)
            out += [_reg0(sh, TEAL, blend=O), _out0(L_, LINE, 0.006 * S, blend=O), _out0(R_s, LINE, 0.006 * S, blend=O)]
        for ph in (-0.62, 0.62):                  # 4 bolsos com aba e botão
            for v in (0.72, 0.38):
                c0, vis = body_pt(ph, v)
                if vis < 0.25:
                    continue
                sq = min(1.0, vis)
                w2, h2 = 0.030 * S * sq, 0.030 * S
                rect = bo.wob([(c0[0] - w2, c0[1] - h2), (c0[0] + w2, c0[1] - h2), (c0[0] + w2 * 0.95, c0[1] + h2), (c0[0] - w2 * 0.95, c0[1] + h2)], 0.5, True)
                flap = [(c0[0] - w2 * 1.05, c0[1] - h2 * 1.05), (c0[0] + w2 * 1.05, c0[1] - h2 * 1.05), (c0[0] + w2 * 1.0, c0[1] - h2 * 0.25), (c0[0] - w2 * 1.0, c0[1] - h2 * 0.25)]
                out += [_reg0(rect, '#d9b36b', blend=O), _out0(rect, LINE, 0.005 * S, loop=True, blend=O),
                        _reg0(flap, '#e3c07c', blend=O), _out0(flap, LINE, 0.005 * S, loop=True, blend=O),
                        _reg0(ell(c0[0], c0[1] - h2 * 0.55, 0.006 * S, 0.006 * S, 12), '#f1c232', blend=O)]
    return out


def outfit_front(kind, body_pt, bo, lw):
    if ES._CUR[0] not in CAST:
        return _of0(kind, body_pt, bo, lw)
    if ES._CUR[0] != 'elad':
        return OUTFIT_FR.get(kind, lambda *a: [])(body_pt, bo, lw)
    out = []
    p0, vis = body_pt(0, 0.9)
    if vis > 0.15:
        for sg in (-1, 1):                         # gola da camisa
            a, _ = body_pt(sg * 0.42, 1.02)
            b, _ = body_pt(sg * 0.10, 1.00)
            c, _ = body_pt(sg * 0.30, 0.86)
            g = bo.wob([a, b, c], 0.4, True)
            out += [_reg0(g, TEAL), _out0(g, LINE, 0.005 * S, loop=True)]
        bc, bv = body_pt(0.0, 0.60)                 # binóculo no peito, com a alça (balança atrasado)
        bc = (bc[0] + CURP.get('bino_dx', 0.0) * S, bc[1] + CURP.get('bino_dy', 0.0) * S)
        for sg in (-1, 1):
            a, _ = body_pt(sg * 0.38, 1.02)
            out += [_out0([a, (bc[0] + sg * 0.022 * S, bc[1] - 0.012 * S)], LINE, 0.009 * S), _out0([a, (bc[0] + sg * 0.022 * S, bc[1] - 0.012 * S)], '#3a3a42', 0.005 * S)]
        for sg in (-1, 1):
            c = (bc[0] + sg * 0.021 * S, bc[1])
            e = ell(c[0], c[1], 0.020 * S, 0.020 * S, 24)
            out += [_reg0(e, '#3d3f4a'), _out0(e, LINE, 0.005 * S, loop=True),
                    _reg0(ell(c[0], c[1], 0.012 * S, 0.012 * S, 20), '#8fd0f5'), _out0(ell(c[0], c[1], 0.012 * S, 0.012 * S, 20), LINE, 0.003 * S, loop=True)]
    return out


ES.outfit_layers, ES.outfit_front = outfit_layers, outfit_front


_draw0 = PG.draw


def draw(P, seed):
    if P.get('style') in CAST:                   # pescoço: a cabeça oval fica acima do lenço
        _set_cast(P['style'])
        P = dict(P, head_dy=P.get('head_dy', 0.0) - CC.get('neck', 0.42) * PG.R)
        lk = CC['legk']
        if abs(lk - 1) > 1e-6 and not P.get('hip_abs'):     # corpo próprio: quadril sobe/desce com a perna; mãos acompanham
            import animacao as _A2
            dh = P['hip'] * (lk - 1) * S
            P['hip'] = P['hip'] * lk
            if not P.get('hands_abs'):
                wk = ES.STYLE[P['style']].get('W', 0.92) / 0.92
                P['hands'] = {k: (P['x'] + 540.0 * 0 + (v[0] - P['x']) * (0.6 + 0.4 * wk), v[1] - dh) for k, v in P['hands'].items()}
        for k_, v_ in CC.get('pose', {}).items():
            P.setdefault(k_, v_)
        if 'cap_dy' in CC and 'cap_dy' not in P:
            P['cap_dy'] = CC['cap_dy'] * PG.R
        CURP.clear(); CURP.update(P)
    return _draw0(P, seed)


PG.draw = draw


import animacao as _A
_it0 = _A.idle_targets


def idle_targets(th, t):
    h, f = _it0(th, t)
    return {k: (v[0] * 0.80, v[1] + 25.0) for k, v in h.items()}, f


_A.idle_targets = idle_targets


# ======================================================================== elenco da Guerra do Porco
def _patch(head_c, hth, htilt, pts, rr=1.0, clamp=True):
    o, vs = [], []
    yw = PG.face_yaw(hth)
    for u, v, *r_ in pts:
        if clamp:
            u = max(-math.pi / 2 - 0.02, min(math.pi / 2 + 0.02, u + yw)) - yw     # o lado que vira some na silhueta
        q, vv = PG.hpt(head_c, hth, u, v, htilt, rr=(r_[0] if r_ else rr))
        o.append(q); vs.append(vv)
    return o, sum(vs) / len(vs)


def side_hair(head_c, hth, htilt, bo):
    """Careca: só a coroa de cabelo nas laterais e na nuca."""
    out = []
    for sd in (-1, 1):
        pts, v = _patch(head_c, hth, htilt, [(sd * u, vv, 1.07) for u, vv in ((0.95, 0.30), (1.50, 0.38), (2.30, 0.34), (3.16, 0.30), (3.16, -0.28), (2.40, -0.22), (1.70, -0.10), (1.20, -0.22), (0.98, 0.02))], clamp=False)
        if v > -0.6:
            pts = bo.wob(pts, 0.8, True)
            out += [_rx(pts, HAIR), _ox(pts, LINE, 0.009 * S, loop=True)]
    return out


def beard_layers(head_c, hth, htilt, bo, P):
    k = CC.get('beard')
    if not k or math.cos(_yaw(hth)) < -0.1:
        return []
    R = R_()
    out = []
    if k == 'stubble':                                     # barba por fazer: sombra azulada no queixo e pintinhas
        pts, v = _patch(head_c, hth, htilt, [(-1.05, -0.35), (-0.80, -0.80), (-0.40, -1.02), (0.0, -1.06), (0.40, -1.02), (0.80, -0.80), (1.05, -0.35),
                                             (0.60, -0.55), (0.30, -0.70), (0.0, -0.72), (-0.30, -0.70), (-0.60, -0.55)])
        out.append(_rx(bo.wob(pts, 0.5, True), (0.35, 0.30, 0.32, 0.22)))
        for i in range(14):
            u, vv = -0.8 + 1.6 * ((i * 7) % 13) / 12.0, -0.80 - 0.18 * ((i * 5) % 7) / 6.0
            (x, y), vis = PG.hpt(head_c, hth, u, vv, htilt)
            if vis > 0.1:
                out.append(_rx(ell(x, y, 0.012 * R, 0.012 * R, 6), (0.25, 0.18, 0.15, 0.6)))
        return out
    col = CC.get('beard_col') or HAIR
    if CC.get('freckles'):
        for i in range(10):
            u, vv = (-0.75 + 0.3 * (i % 3) + 0.05 * (i // 3)) * (1 if i < 5 else -1), -0.30 - 0.08 * ((i * 3) % 4)
            (x, y), vis = PG.hpt(head_c, hth, u, vv, htilt)
            if vis > 0.2:
                out.append(_rx(ell(x, y, 0.020 * R, 0.018 * R, 8), (0.80, 0.42, 0.25, 0.7)))
    if k in ('chops', 'chops_stache', 'full'):              # costeletas (do lado da orelha até o queixo)
        if k == 'full' and EYE_BACK and abs(math.sin(PG.face_yaw(hth))) > 0.62 and math.cos(PG.face_yaw(hth)) > -0.3:
            # rev4 PERFIL: costeleta curta + cavanhaque, grisalhos, 2 tons e borda em mechas (a faixa diagonal lia como máscara/correia)
            yw = PG.face_yaw(hth)
            sd = 1 if math.cos(1.2 + yw) > math.cos(-1.2 + yw) else -1     # lado da orelha que aparece
            dk = CC.get('beard_dk', HAIR_DK)
            lt = '#a9a9b0'
            def tufo(pts_uv, rr_, n_locks, base_v, top_tone=True):
                pts, v = _patch(head_c, hth, htilt, pts_uv, rr=rr_)
                if v < 0.0:
                    return []
                pts = bo.wob(ES2_smooth(pts, 2), 0.5, True)
                o = [_rx(pts, col), _ox(pts, LINE, 0.0065 * S, loop=True)]
                return o
            # barba curta que abraça a mandíbula (desenhada no plano do perfil, antes do oval da cabeça):
            # borda de fora = contorno da cabeça do queixo até atrás da mandíbula; sobe como costeleta na frente da orelha;
            # borda de dentro em mechas (bicos); 2 tons: grisalho + sombra na borda de baixo
            fs_ = 1 if math.sin(yw) > 0 else -1
            cx, cy = head_c
            C = lambda r, t: (cx + fs_ * r * R * math.cos(math.radians(t)), cy + r * R * math.sin(math.radians(t)))
            outer = [C(0.99, t) for t in range(22, 116, 6)]
            up = [(cx - fs_ * 0.30 * R, cy + 0.80 * R), (cx - fs_ * 0.16 * R, cy + 0.56 * R)]      # rev4b: só mandíbula; a costeleta alta lia como óculos
            sb_front = [(cx + fs_ * 0.02 * R, cy + 0.50 * R)]
            inner = []
            for i, t in enumerate(range(106, 27, -6)):
                j = i % 3                                       # mecha: bico fundo, meio, raso (cachos assimétricos, não serrote)
                inner.append(C((0.54, 0.64, 0.78)[j] + 0.06 * (t < 45), t))
            inner.append(C(0.80, 22))
            poly = [PG.rot_about(q, head_c, htilt) for q in outer + up + sb_front + inner]
            poly = bo.wob(ES2_smooth(poly, 1), 0.4, True)
            out += [_rx(poly, '#b4b4bb'), _ox(poly, LINE, 0.0065 * S, loop=True)]
            sh = [C(0.97, t) for t in range(28, 112, 6)] + [C(0.84, t) for t in range(108, 26, -8)]
            sh = [PG.rot_about(q, head_c, htilt) for q in sh]
            out.append(_rx(bo.wob(ES2_smooth(sh, 1), 0.3, True), '#8a8a92'))
            for i, t in enumerate(range(104, 27, -7)):
                if i % 4 == 2:
                    q = [PG.rot_about(x, head_c, htilt) for x in (C(0.66, t + 2), C(0.76, t + 5), C(0.86, t + 6))]
                    out.append(_ox(bo.wob(q, 0.3), '#5e5e66', 0.004 * S))
            return out
        if k == 'full':
            prof = [(-1.15, -0.30), (-1.12, -0.60), (-0.85, -0.98), (-0.45, -1.22), (0.0, -1.30), (0.45, -1.22), (0.85, -0.98), (1.12, -0.60), (1.15, -0.30),
                    (0.98, -0.30), (0.80, -0.55), (0.45, -0.72), (0.0, -0.78), (-0.45, -0.72), (-0.80, -0.55), (-0.98, -0.30)]
            pts, v = _patch(head_c, hth, htilt, prof, rr=1.04)
            pts = bo.wob(pts, 0.8, True)
            out += [_rx(pts, col), _ox(pts, LINE, 0.009 * S, loop=True)]
            for u in (-0.5, 0.0, 0.5):
                q, _ = _patch(head_c, hth, htilt, [(u, -0.85), (u * 1.05, -1.08)])
                out.append(_ox(q, CC.get('beard_dk', HAIR_DK), 0.006 * S))
            return out
        big = k == 'chops_stache'
        if big and EYE_BACK and abs(math.sin(PG.face_yaw(hth))) > 0.62:
            # rev4 PERFIL: suíças = tufos brancos ao longo da bochecha e da mandíbula, ATRÁS do canto da boca (olho, nariz, boca e queixo livres)
            yw = PG.face_yaw(hth)
            fs_ = 1 if math.sin(yw) > 0 else -1
            cx, cy = head_c
            C = lambda r, t: (cx + fs_ * r * R * math.cos(math.radians(t)), cy + r * R * math.sin(math.radians(t)))
            for j, (r, t, rad) in enumerate(((0.36, 82, 0.17), (0.86, 88, 0.19), (0.62, 72, 0.19), (0.80, 62, 0.15))):
                x, y = PG.rot_about(C(r, t), head_c, htilt)
                cl = bo.wob(ES._scallop(x, y, rad * R, 7, amp=0.12, ph=1 + j), 0.6, True)
                out += [_rx(cl, LINE), _rx([(px + (px - x) * -0.06, py + (py - y) * -0.06) for px, py in cl], col)]
                out.append(_ox(bo.wob([(x - 0.08 * R * fs_, y - 0.04 * R), (x + 0.02 * R * fs_, y + 0.07 * R)], 0.3), CC.get('beard_dk', HAIR_DK), 0.004 * S))
            return out
        if big:                                          # suíças brancas fofas (nuvens) dos dois lados do rosto
            for sd in (-1, 1):
                for j, (u, vv, rad) in enumerate(((1.05, -0.30, 0.26), (1.15, -0.62, 0.32), (0.85, -0.88, 0.28))):
                    uu = max(-math.pi / 2, min(math.pi / 2, sd * u + PG.face_yaw(hth))) - PG.face_yaw(hth)
                    (x, y), vis = PG.hpt(head_c, hth, uu, vv, htilt, rr=1.12)
                    if vis < -0.05 and abs(uu - sd * u) > 0.01 and j == 2:
                        continue
                    cl = ES._scallop(x, y, rad * R, 7, amp=0.12, ph=sd + j)
                    cl = bo.wob(cl, 0.6, True)
                    out += [_rx(cl, LINE), _rx([(px + (px - x) * -0.06, py + (py - y) * -0.06) for px, py in cl], col)]
                    out.append(_ox(bo.wob([(x - 0.10 * R * sd, y - 0.05 * R), (x + 0.02 * R * sd, y + 0.08 * R)], 0.3), CC.get('beard_dk', HAIR_DK), 0.004 * S))
            return out
        yk_ = abs(math.sin(PG.face_yaw(hth)))
        if EYE_BACK and yk_ > 0.75 and math.cos(PG.face_yaw(hth)) > -0.3:     # PERFIL: costeleta curta, cor e mechas do cabelo, colada na frente da orelha
            return out   # rev4: de perfil a costeleta faz parte da massa do cabelo atrás da orelha (a faixa na frente lia como haste de óculos)
            fs_ = 1 if math.sin(PG.face_yaw(hth)) > 0 else -1
            ex, ey = head_c[0] - fs_ * 0.10 * R, head_c[1] + 0.12 * R
            xa = ex + fs_ * 0.075 * R                      # borda da frente da orelha
            sb = [(xa - fs_ * 0.01 * R, ey - 0.34 * R), (xa + fs_ * 0.10 * R, ey - 0.33 * R), (xa + fs_ * 0.085 * R, ey - 0.05 * R),
                  (xa + fs_ * 0.11 * R, ey + 0.16 * R), (xa + fs_ * 0.05 * R, ey + 0.13 * R), (xa + fs_ * 0.02 * R, ey + 0.20 * R),
                  (xa - fs_ * 0.005 * R, ey + 0.05 * R)]
            sb = [PG.rot_about(q, head_c, htilt) for q in sb]
            hc = CC.get('hair') or HAIR
            out += [_rx(sb, HAIR), _ox(sb, LINE, 0.0045 * S, loop=True)]
            for j in range(3):                               # mechas do cabelo descendo
                a_ = (xa + fs_ * (0.015 + 0.03 * j) * R, ey - 0.28 * R)
                out.append(_ox([a_, (a_[0] + fs_ * 0.012 * R, a_[1] + (0.30 + 0.06 * (j % 2)) * R)], HAIR_DK, 0.004 * S))
            return out
        for sd in (-1, 1):
            prof = [(sd * 0.95, 0.05), (sd * 1.25, -0.25), (sd * (1.45 if big else 1.15), -0.70), (sd * (1.25 if big else 0.85), -1.10 if big else -0.95),
                    (sd * (0.80 if big else 0.72), -1.00 if big else -0.80), (sd * (0.80 if big else 0.82), -0.45), (sd * 0.82, -0.05)]
            if EYE_BACK:                                 # perfil: a costeleta encosta na orelha (não atravessa o rosto)
                yk = abs(math.sin(PG.face_yaw(hth)))
                prof = [(u * (1 - yk) + yk * math.copysign(1.02 + (abs(u) - 0.72) * 0.90, u), vv * (1 - yk) + yk * max(vv * 0.62, -0.62)) for u, vv in prof]   # de perfil: costeleta curta colada na frente da orelha (não atravessa o rosto)
            pts, v = _patch(head_c, hth, htilt, prof, rr=1.05)
            if v < 0.12:
                continue
            pts = bo.wob(pts, 0.9, True)
            out += [_rx(pts, col), _ox(pts, LINE, 0.009 * S, loop=True)]
            for j in range(2):
                q, _ = _patch(head_c, hth, htilt, [(sd * (0.95 + 0.12 * j), -0.35 - 0.1 * j), (sd * (0.98 + 0.1 * j), -0.75 - 0.1 * j)])
                out.append(_ox(q, CC.get('beard_dk', HAIR_DK), 0.005 * S))
        return out
    if k == 'goatee':
        pts, v = _patch(head_c, hth, htilt, [(-0.22, -0.96), (0.22, -0.96), (0.14, -1.18), (0.0, -1.30), (-0.14, -1.18)], rr=1.02)
        pts = bo.wob(pts, 0.6, True)
        return [_rx(pts, col), _ox(pts, LINE, 0.008 * S, loop=True)]
    return out


def stache_alt(kind, sx, sy, sv, head_c, hth, htilt, bo, shock):
    R = R_()
    if kind == 'none' or sv < -0.1:
        return []
    w = R * max(0.45, sv)
    lift = 0.06 * R if shock else 0.0
    yw_ = PG.face_yaw(hth)
    if kind == 'walrus' and EYE_BACK and abs(math.sin(yw_)) > 0.62:
        # rev4 PERFIL: bigode horizontal saindo do lábio para a frente, pontas caídas; boca e queixo ficam à mostra
        fs_ = 1 if math.sin(yw_) > 0 else -1
        P_ = [(-0.20, 0.00), (-0.06, -0.07), (0.10, -0.08), (0.24, -0.04), (0.33, 0.04), (0.36, 0.16), (0.30, 0.27), (0.27, 0.15),
              (0.20, 0.08), (0.08, 0.09), (-0.04, 0.10), (-0.16, 0.07)]
        ssc = CC.get('stache_sc', 1.0) ** 1.8          # de perfil o bigodão precisa crescer mais pra ler igual ao de frente
        st = [PG.rot_about((sx + fs_ * (u * ssc - 0.12 * (ssc - 1)) * R, sy + (v + 0.02) * ssc * R - lift), head_c, htilt) for u, v in P_]
        st = bo.wob(ES2_smooth(st, 1), 0.5, True)
        col = CC.get('stache_col') or STACHE
        mo = [PG.rot_about((sx + fs_ * u * R, sy + v * R), head_c, htilt) for u, v in ((0.04, 0.17), (0.13, 0.20), (0.21, 0.18))]
        lip = [PG.rot_about((sx + fs_ * u * R, sy + v * R), head_c, htilt) for u, v in ((0.07, 0.24), (0.14, 0.27), (0.19, 0.24))]
        out = [_ox(bo.wob(mo, 0.3), '#7a3a30', 0.020 * R), _ox(bo.wob(lip, 0.3), SKIN_SH, 0.014 * R)]   # boca à mostra embaixo do bigode
        out += [_rx(st, col, desc='bigode'), _ox(st, LINE, 0.022 * R, loop=True)]
        for u in (0.04, 0.16, 0.26):
            q = [PG.rot_about((sx + fs_ * u * R, sy + 0.0 * R), head_c, htilt), PG.rot_about((sx + fs_ * (u + 0.04) * R, sy + 0.08 * R), head_c, htilt)]
            out.append(_ox(bo.wob(q, 0.3), CC.get('beard_dk', HAIR_DK), 0.010 * R))
        return out
    if kind == 'walrus':                                   # bigodão branco e cheio que cai e se junta às costeletas
        prof = [(0, -0.14), (0.35, -0.18), (0.70, -0.10), (1.05, 0.05), (1.30, 0.22), (1.18, 0.30), (0.95, 0.22), (0.70, 0.18), (0.40, 0.14), (0.15, 0.10), (0.0, 0.06)]
        sc = 0.70
    elif kind == 'droop':                                  # bigode que cai nas pontas (Pickett)
        prof = [(0, -0.08), (0.30, -0.11), (0.60, -0.04), (0.80, 0.14), (0.88, 0.34), (0.78, 0.34), (0.66, 0.12), (0.40, 0.06), (0.12, 0.05), (0.0, 0.03)]
        sc = 0.55
    else:                                                  # 'brush': bigode curto (escova)
        prof = [(0, -0.10), (0.40, -0.12), (0.75, -0.04), (0.80, 0.08), (0.45, 0.10), (0.0, 0.06)]
        sc = 0.45
    st = []
    ssc = CC.get('stache_sc', 1.0)
    if ssc != 1.0:
        w = R * max(0.80, sv); sc *= ssc
    for sgn in (1, -1):
        pts = [(sx + sgn * w * sc * u, sy + v * R * (ssc if ssc != 1.0 else 1.0) - lift * min(1, u)) for u, v in prof]
        st += pts if sgn > 0 else pts[::-1]
    st = bo.wob(st, 0.6, True)
    col = CC.get('stache_col') or STACHE
    return [_rx(st, col, desc='bigode'), _ox(st, LINE, 0.030 * R, loop=True)]


# ----------------------------------------------------------------- roupas (dentro do tronco)
def _btn(c, r, col='#e8c040'):
    e = ell(c[0], c[1], r, r, 14)
    return [_reg0(e, col, blend=sif.BLEND_ONTO), _out0(e, LINE, 0.0025 * S, loop=True, blend=sif.BLEND_ONTO)]


def _line_on(body_pt, ph, v0, v1, col, w, n=10):
    pts = [p for p, vv in (body_pt(ph, v0 + (v1 - v0) * i / n) for i in range(n + 1)) if vv > 0.0]
    return [_out0(pts, col, w, blend=sif.BLEND_ONTO)] if len(pts) > 1 else []


def _farm_in(tor, body_pt, ct, bo):                        # Cutlar: camisa de algodão + suspensório + remendo
    out = []
    if ct > -0.2:
        out += _line_on(body_pt, 0.0, 1.0, 0.18, '#9aa6b0', 0.004 * S)
        for v in (0.85, 0.68, 0.51, 0.34):
            c, vv = body_pt(0.04, v)
            if vv > 0.2:
                out += _btn(c, 0.006 * S, '#f2efe6')
        c, vv = body_pt(-0.55, 0.40)
        if vv > 0.2:
            pt = bo.wob([(c[0] - 0.020 * S, c[1] - 0.018 * S), (c[0] + 0.022 * S, c[1] - 0.020 * S), (c[0] + 0.020 * S, c[1] + 0.020 * S), (c[0] - 0.022 * S, c[1] + 0.018 * S)], 0.5, True)
            out += [_reg0(pt, '#c9a46a', blend=sif.BLEND_ONTO), _out0(pt, LINE, 0.003 * S, loop=True, blend=sif.BLEND_ONTO)]
    for sg in (-1, 1):
        out += _line_on(body_pt, sg * 0.50, 1.02, 0.18, LINE, 0.020 * S) + _line_on(body_pt, sg * 0.50, 1.02, 0.18, '#7a4a26', 0.014 * S)
        out += _line_on(body_pt, math.pi + sg * 0.45, 1.02, 0.18, LINE, 0.020 * S) + _line_on(body_pt, math.pi + sg * 0.45, 1.02, 0.18, '#7a4a26', 0.014 * S)
    return out


def _coat_in(tor, body_pt, ct, bo, two=False, gold='#e8c040', lapel=None, shirt='#f4f1ea', nb=6):
    out = []
    if ct > -0.2:
        L_ = [p for p, vv in (body_pt(-0.22 + 0.20 * i / 8, 1.04 - i * 0.05) for i in range(9)) if vv > -0.1]
        R_s = [p for p, vv in (body_pt(0.22 - 0.20 * i / 8, 1.04 - i * 0.05) for i in range(9)) if vv > -0.1]
        if len(L_) > 2 and len(R_s) > 2:                    # camisa branca no decote
            sh = bo.wob(L_ + R_s[::-1], 0.5, True)
            out += [_reg0(sh, shirt, blend=sif.BLEND_ONTO), _out0(L_, LINE, 0.005 * S, blend=sif.BLEND_ONTO), _out0(R_s, LINE, 0.005 * S, blend=sif.BLEND_ONTO)]
        if lapel:
            for sg in (-1, 1):
                a, _ = body_pt(sg * 0.24, 1.03); b, _ = body_pt(sg * 0.02, 0.62); c, _ = body_pt(sg * 0.50, 0.92)
                lp = bo.wob([a, b, c], 0.4, True)
                out += [_reg0(lp, lapel, blend=sif.BLEND_ONTO), _out0(lp, LINE, 0.004 * S, loop=True, blend=sif.BLEND_ONTO)]
        cols = (-0.30, 0.30) if two else (0.0,)
        for ph in cols:
            for i in range(nb):
                c, vv = body_pt(ph, 0.62 - i * (0.40 / max(1, nb - 1)) if lapel or two else 0.92 - i * (0.70 / max(1, nb - 1)))
                if vv > 0.2:
                    out += _btn(c, 0.0075 * S, gold)
        if not two:
            out += _line_on(body_pt, 0.03, 0.95, 0.10, LINE, 0.004 * S)
    return out


def _hbc_in(tor, body_pt, ct, bo):
    return _coat_in(tor, body_pt, ct, bo, gold='#c9a45a', lapel='#34492f', nb=3)


def _army_in(tor, body_pt, ct, bo):
    o = _coat_in(tor, body_pt, ct, bo, gold='#e8c040', nb=7)
    return o


def _navy_in(tor, body_pt, ct, bo):
    return _coat_in(tor, body_pt, ct, bo, two=True, gold='#efc84a', lapel='#141a33', nb=4)


def _kaiser_in(tor, body_pt, ct, bo):
    out = _coat_in(tor, body_pt, ct, bo, gold='#efc84a', nb=7, shirt='#c8282a')
    if ct > -0.3:                                          # faixa laranja da Águia Negra, do ombro ao quadril
        pts = [p for p, vv in (body_pt(0.75 - 1.5 * i / 12, 1.0 - 0.78 * i / 12) for i in range(13)) if vv > -0.05]
        if len(pts) > 2:
            out += [_out0(pts, LINE, 0.040 * S, blend=sif.BLEND_ONTO), _out0(pts, '#f08a24', 0.032 * S, blend=sif.BLEND_ONTO),
                    _out0(pts, '#ffb24a', 0.008 * S, blend=sif.BLEND_ONTO)]
        c, vv = body_pt(-0.50, 0.62)                       # estrela de prata no peito
        if vv > 0.2:
            st = []
            for i in range(16):
                r_ = 0.030 * S if i % 2 == 0 else 0.014 * S
                t = math.pi * i / 8 - math.pi / 2
                st.append((c[0] + r_ * math.cos(t), c[1] + r_ * math.sin(t)))
            out += [_reg0(st, '#e6e8ee', blend=sif.BLEND_ONTO), _out0(st, LINE, 0.003 * S, loop=True, blend=sif.BLEND_ONTO),
                    _reg0(ell(c[0], c[1], 0.008 * S, 0.008 * S, 12), '#f08a24', blend=sif.BLEND_ONTO)]
        for j, col in enumerate(('#c8282a', '#2a3a8a', '#e8c040')):   # 3 medalhas
            c, vv = body_pt(0.40 + 0.13 * j, 0.80)
            if vv > 0.2:
                out += [_reg0([(c[0] - 0.008 * S, c[1] - 0.016 * S), (c[0] + 0.008 * S, c[1] - 0.016 * S), (c[0] + 0.008 * S, c[1]), (c[0] - 0.008 * S, c[1])], col, blend=sif.BLEND_ONTO)]
                out += _btn((c[0], c[1] + 0.009 * S), 0.009 * S, '#e8c040')
    return out


def _plain_in(tor, body_pt, ct, bo):
    out = []
    if ct > -0.2:
        out += _line_on(body_pt, 0.0, 1.0, 0.5, LINE, 0.004 * S)
        for v in (0.90, 0.72):
            c, vv = body_pt(0.03, v)
            if vv > 0.2:
                out += _btn(c, 0.006 * S, '#f2efe6')
    return out


def _sailor_in(tor, body_pt, ct, bo):
    out = []
    if ct > -0.2:                                          # gola de marinheiro em V com listras e o lenço preto
        L_ = [p for p, vv in (body_pt(-0.55 + 0.53 * i / 8, 1.04 - i * 0.06) for i in range(9)) if vv > -0.1]
        R_s = [p for p, vv in (body_pt(0.55 - 0.53 * i / 8, 1.04 - i * 0.06) for i in range(9)) if vv > -0.1]
        if len(L_) > 2 and len(R_s) > 2:
            sh = bo.wob(L_ + R_s[::-1], 0.5, True)
            out += [_reg0(sh, '#26305a', blend=sif.BLEND_ONTO), _out0(sh, LINE, 0.004 * S, loop=True, blend=sif.BLEND_ONTO)]
            out += [_out0([p for p in L_], '#f4f1ea', 0.004 * S, blend=sif.BLEND_ONTO), _out0([p for p in R_s], '#f4f1ea', 0.004 * S, blend=sif.BLEND_ONTO)]
        c, vv = body_pt(0.0, 0.55)
        if vv > 0.2:
            k = bo.wob([(c[0] - 0.016 * S, c[1] - 0.010 * S), (c[0] + 0.016 * S, c[1] - 0.010 * S), (c[0] + 0.006 * S, c[1] + 0.040 * S), (c[0] - 0.006 * S, c[1] + 0.040 * S)], 0.4, True)
            out += [_reg0(k, '#1c1c22', blend=sif.BLEND_ONTO)]
    return out


OUTFIT_IN.update(farm=_farm_in, hbc=_hbc_in, army=_army_in, navy=_navy_in, kaiser=_kaiser_in, plain=_plain_in, sailor=_sailor_in)


def _collar(body_pt, col, h=0.10):
    out = []
    p0, vis = body_pt(0, 1.0)
    if vis > 0.1:
        a, _ = body_pt(-0.45, 1.03); b, _ = body_pt(0.45, 1.03); c, _ = body_pt(0.45, 1.03 - h); d, _ = body_pt(-0.45, 1.03 - h)
        g = bo_ = [a, b, c, d]
        out += [_reg0(g, col), _out0(g, LINE, 0.005 * S, loop=True)]
    return out


def _epaulette(body_pt, bo, gold='#efc84a', fringe=True):
    out = []
    for sg in (-1, 1):
        c, vv = body_pt(sg * 0.95, 1.0)
        if vv < -0.3:
            continue
        e = bo.wob(ell(c[0], c[1] + 0.004 * S, 0.030 * S, 0.014 * S, 18), 0.4, True)
        if fringe:
            for j in range(-3, 4):
                x = c[0] + j * 0.008 * S
                out += [_out0([(x, c[1] + 0.008 * S), (x, c[1] + 0.034 * S)], LINE, 0.0065 * S), _out0([(x, c[1] + 0.008 * S), (x, c[1] + 0.032 * S)], gold, 0.0040 * S)]
        out += [_reg0(e, gold), _out0(e, LINE, 0.004 * S, loop=True)]
    return out


def _farm_fr(body_pt, bo, lw):                         # gola aberta da camisa
    out = []
    p0, vis = body_pt(0, 0.9)
    if vis > 0.15:
        for sg in (-1, 1):
            a, _ = body_pt(sg * 0.40, 1.02); b, _ = body_pt(sg * 0.06, 1.00); c, _ = body_pt(sg * 0.22, 0.88)
            g = bo.wob([a, b, c], 0.4, True)
            out += [_reg0(g, ES.C['vest']), _out0(g, LINE, 0.005 * S, loop=True)]
    return out


def _hbc_fr(body_pt, bo, lw):                          # gravata-borboleta escura (plastrão)
    out = []
    c, vis = body_pt(0, 0.98)
    if vis > 0.15:
        # presa na gola: de perfil a borboleta fica de quina (asas encurtam) e o nó encosta no peito, nunca solto no ar
        k_ = min(1.0, max(0.0, (vis - 0.15) / 0.75))
        if k_ < 0.40:
            return out          # de perfil/quase perfil a borboleta fica escondida atrás do queixo, presa na gola (nunca solta no ar)
        cin, _ = body_pt(0, 0.90)
        c = (c[0] + (cin[0] - c[0]) * 0.0, c[1] + 0.004 * S * (1 - k_))
        wx = 0.030 * S * (0.22 + 0.78 * k_)
        for sg in (-1, 1):
            w = bo.wob([(c[0], c[1]), (c[0] + sg * wx, c[1] - 0.014 * S), (c[0] + sg * wx, c[1] + 0.016 * S)], 0.4, True)
            out += [_reg0(w, '#2a2430'), _out0(w, LINE, 0.004 * S, loop=True)]
        out += [_reg0(ell(c[0], c[1], 0.008 * S * (0.5 + 0.5 * k_), 0.010 * S, 10), '#2a2430')]
    return out


def _army_fr(body_pt, bo, lw):
    return _collar(body_pt, '#1a2650', 0.06) + _epaulette(body_pt, bo, '#e8c040', fringe=False)


def _navy_fr(body_pt, bo, lw):
    return _collar(body_pt, '#141a33', 0.07) + _epaulette(body_pt, bo)


def _kaiser_fr(body_pt, bo, lw):
    return _collar(body_pt, '#c8282a', 0.09) + _epaulette(body_pt, bo, '#e6e8ee')


OUTFIT_FR.update(farm=_farm_fr, hbc=_hbc_fr, army=_army_fr, navy=_navy_fr, kaiser=_kaiser_fr, plain=_farm_fr, sailor=lambda *a: [])


# ----------------------------------------------------------------- chapéus novos: bicorne (marinha) e Pickelhaube (Kaiser)
_hat0 = ES.hat_layers


def hat_layers(kind, head_c, hth, htilt, P, bo, lw):
    if kind not in ('bicorne', 'pickel', 'kepi', 'sailor'):
        return _hat0(kind, head_c, hth, htilt, P, bo, lw)
    R = R_()
    out = []
    ctilt = htilt + math.radians(P.get('cap_rot', 0.0))
    cx = head_c[0] + P.get('cap_dx', 0.0)
    cy = head_c[1] - 0.50 * R + P.get('cap_dy', 0.0)
    rot = lambda pts: bo.wob([PG.rot_about(p, (cx, cy), ctilt) for p in pts], 0.5, True)
    a = _yaw(hth)
    if kind == 'bicorne':                                  # bicorne naval de 1859 usado "de proa a popa": de perfil, meia-lua comprida e baixa
        sa, ca = abs(math.sin(a)), abs(math.cos(a))
        w = R * (0.80 + 1.00 * sa)                          # de frente: estreito e alto (a quina); de perfil: comprido
        hh = R * (1.00 - 0.30 * sa)                         # de perfil: baixo
        ox = R * 0.10 * math.sin(a)                         # a ponta da frente avança um pouco sobre a testa
        sh = rot([(cx + ox - w, cy)] + [(cx + ox + w * math.cos(t), cy - hh * math.sin(t) ** 0.9) for t in [math.pi - math.pi * i / 30 for i in range(31)]]
                 + [(cx + ox + w * 0.92 * math.cos(t), cy + 0.12 * R - 0.20 * R * math.sin(t)) for t in [math.pi * i / 30 for i in range(31)]])
        edge = [(cx + ox + w * 0.97 * math.cos(t), cy - hh * 0.96 * math.sin(t) ** 0.9) for t in [math.pi - math.pi * i / 30 for i in range(31)]]
        out += [_reg0(sh, '#17171c', desc='chapeu'), _out0(rot(edge), '#efc84a', 0.012 * S), _out0(sh, LINE, lw, loop=True)]
        if sa > 0.35 and math.cos(a) > -0.6:               # laço (presilha) dourado e roseta no lado comprido
            sg = 1 if math.sin(a) > 0 else -1
            rc = (cx + ox + sg * 0.30 * R, cy - 0.42 * hh / R * R)
            lp = rot([(rc[0] - 0.05 * R, cy - hh * 0.92), (rc[0] + 0.05 * R, cy - hh * 0.92), (rc[0] + 0.05 * R, cy + 0.02 * R), (rc[0] - 0.05 * R, cy + 0.02 * R)])
            e = ell(rc[0], rc[1], 0.12 * R, 0.12 * R, 18)
            out += [_reg0(lp, '#efc84a'), _out0(lp, LINE, 0.004 * S, loop=True),
                    _reg0(e, '#f4f1ea'), _reg0(ell(rc[0], rc[1], 0.055 * R, 0.055 * R, 12), '#1c1c22'), _out0(e, LINE, 0.004 * S, loop=True)]
        elif math.cos(a) > -0.3:                            # de frente: só a quina, com a presilha dourada subindo
            out += [_out0(rot([(cx, cy + 0.02 * R), (cx, cy - hh * 0.92)]), '#efc84a', 0.016 * S)]
        return out
    if kind == 'pickel':                                   # capacete de couro preto com ponta dourada e águia na frente
        dome = rot([(cx - 1.02 * R, cy + 0.05 * R)] + [(cx + 1.0 * R * math.cos(t), cy - 0.92 * R * math.sin(t)) for t in [math.pi - math.pi * i / 30 for i in range(31)]] + [(cx + 1.02 * R, cy + 0.05 * R)])
        out += [_reg0(dome, '#16161c', desc='chapeu'), _reg0(rot([(cx - 0.55 * R, cy - 0.70 * R), (cx - 0.25 * R, cy - 0.85 * R), (cx - 0.10 * R, cy - 0.80 * R), (cx - 0.45 * R, cy - 0.60 * R)]), (1, 1, 1, 0.25)),
                _out0(dome, LINE, lw, loop=True)]
        base = rot([(cx - 0.16 * R, cy - 0.88 * R), (cx + 0.16 * R, cy - 0.88 * R), (cx + 0.10 * R, cy - 1.05 * R), (cx - 0.10 * R, cy - 1.05 * R)])
        spike = rot([(cx - 0.08 * R, cy - 1.04 * R), (cx + 0.08 * R, cy - 1.04 * R), (cx, cy - 1.55 * R)])
        out += [_reg0(base, '#efc84a'), _out0(base, LINE, 0.004 * S, loop=True), _reg0(spike, '#efc84a'), _out0(spike, LINE, 0.004 * S, loop=True)]
        if math.cos(a) > -0.2:                             # águia (escudo dourado) e a pala
            ex = cx + 0.70 * R * math.sin(a)
            sh = rot([(ex - 0.26 * R, cy - 0.62 * R), (ex + 0.26 * R, cy - 0.62 * R), (ex + 0.22 * R, cy - 0.22 * R), (ex, cy - 0.05 * R), (ex - 0.22 * R, cy - 0.22 * R)])
            out += [_reg0(sh, '#efc84a'), _out0(sh, LINE, 0.004 * S, loop=True)]
            for sg in (-1, 1):
                wg = rot([(ex, cy - 0.45 * R), (ex + sg * 0.20 * R, cy - 0.55 * R), (ex + sg * 0.16 * R, cy - 0.32 * R)])
                out.append(_out0(wg, '#a8862c', 0.004 * S))
            pv = rot([(cx - 0.9 * R + 0.5 * R * math.sin(a), cy + 0.02 * R), (cx + 0.9 * R + 0.5 * R * math.sin(a), cy + 0.02 * R), (cx + 0.6 * R + 0.5 * R * math.sin(a), cy + 0.20 * R), (cx - 0.6 * R + 0.5 * R * math.sin(a), cy + 0.20 * R)])
            out += [_reg0(pv, '#101014'), _out0(pv, LINE, 0.004 * S, loop=True)]
        return out
    if kind == 'kepi':                                     # quepe americano (copa inclinada para a frente) com corneta dourada
        k = 1 if math.sin(a) >= 0 else -1
        cr = rot([(cx - 0.95 * R, cy + 0.04 * R), (cx - 0.88 * R - 0.20 * R * k, cy - 0.78 * R), (cx + 0.92 * R - 0.05 * R * k, cy - 0.66 * R), (cx + 0.95 * R, cy + 0.04 * R)])
        out += [_reg0(cr, '#25305e', desc='chapeu'), _out0(cr, LINE, lw, loop=True)]
        band = rot([(cx - 0.96 * R, cy - 0.10 * R), (cx + 0.96 * R, cy - 0.10 * R), (cx + 0.96 * R, cy + 0.04 * R), (cx - 0.96 * R, cy + 0.04 * R)])
        out += [_reg0(band, '#1a2244'), _out0(band, LINE, 0.004 * S, loop=True)]
        if math.cos(a) > -0.2:
            vs = cx + 0.55 * R * math.sin(a)
            pv = rot([(vs - 0.70 * R, cy + 0.03 * R), (vs + 0.70 * R, cy + 0.03 * R), (vs + 0.50 * R, cy + 0.24 * R), (vs - 0.50 * R, cy + 0.24 * R)])
            out += [_reg0(pv, '#101014'), _out0(pv, LINE, 0.004 * S, loop=True)]
            hb = rot([(vs - 0.16 * R, cy - 0.40 * R), (vs, cy - 0.30 * R), (vs + 0.16 * R, cy - 0.40 * R), (vs, cy - 0.50 * R)])
            out += [_out0(hb, '#e8c040', 0.008 * S, loop=True)]
        return out
    if kind == 'sailor':                                   # chapéu redondo de marinheiro (palha envernizada)
        br = rot([(cx + 1.15 * R * math.cos(t), cy + 0.12 * R * math.sin(t)) for t in [2 * math.pi * i / 40 for i in range(40)]])
        cr = rot([(cx - 0.85 * R, cy)] + [(cx + 0.85 * R * math.cos(t), cy - 0.55 * R * math.sin(t) ** 0.4) for t in [math.pi - math.pi * i / 20 for i in range(21)]] + [(cx + 0.85 * R, cy)])
        out += [_reg0(br, '#1c1c22'), _out0(br, LINE, lw * 0.8, loop=True), _reg0(cr, '#1c1c22', desc='chapeu'), _out0(cr, LINE, lw, loop=True),
                _reg0(rot([(cx - 0.85 * R, cy - 0.06 * R), (cx + 0.85 * R, cy - 0.06 * R), (cx + 0.85 * R, cy - 0.18 * R), (cx - 0.85 * R, cy - 0.18 * R)]), '#e8c040')]
        return out
    return out


ES.hat_layers = hat_layers


# ----------------------------------------------------------------- fichas do elenco
def _cast(name, hat, outfit, W, c, pb=0.0, **cc):
    ES.STYLE[name] = dict(hat=hat, hair_style='short', outfit=outfit, W=W, c=c, pb=pb)
    CAST[name] = cc


_cast('cutlar', 'palha', 'farm', 0.80, pb=0.0, body=dict(R=0.118, TH=0.30, LA=0.165, LL=0.215, AW=0.019, LW=0.023), pose=dict(lean=3.0), c=dict(skin='#f4b58c', skin_sh='#d9946c', vest='#b9cbe0', vest_sh='#93a8c2', leg='#5d4a3a', leg_far='#4a3a2e', hair='#c9a15a'),
      skin='#f4b58c', skin_sh='#d9946c', sleeve='#b9cbe0', sleeve_dk='#93a8c2', sleeve_f=0.55, sleeve_w=1.55, hair='#c9a15a', hair_dk='#9c7638', hair_lt='#e2c07a',
      stache='#b88a44', stache_kind='brush', beard='stubble', glasses=False, hairdo='cap', fringe_amp=1.8, hat_on=True, shorts=False, sock=False, laces=False,
      boot='#6e4a2e', boot_dk='#4e321c', head=dict(sx=0.94, sy_top=1.08, sy_bot=1.48), nose=(0.17, 0.20), nose_col='#ef9c78', eye=(0.30, 0.36), belt=None, cap_dy=-0.04)
_cast('griffin', 'bowler', 'hbc', 1.32, pb=0.16, body=dict(R=0.136, TH=0.25, LA=0.118, LL=0.128, AW=0.027, LW=0.034), c=dict(skin='#ffd8c2', skin_sh='#efb79c', vest='#4c6a44', vest_sh='#3a5434', leg='#6a5a48', leg_far='#54473a', hair='#c8582a', hatCol='#5a3a24'),
      skin='#ffd8c2', skin_sh='#efb79c', sleeve='#4c6a44', sleeve_dk='#3a5434', sleeve_f=0.92, sleeve_w=1.45, hair='#c8582a', hair_dk='#933c18', hair_lt='#e88a54',
      stache_kind='none', beard='chops', beard_col='#c8582a', glasses=False, hairdo='cap', hat_on=True, shorts=False, sock=False, laces=False,
      boot='#2e2622', boot_dk='#1c1714', head=dict(sx=1.06, sy_top=1.02, sy_bot=1.20), nose=(0.22, 0.17), nose_col='#f7a88a', eye=(0.30, 0.34), belt=None,
      freckles=True, cap_dy=0.0)
_cast('pickett', 'kepi', 'army', 0.90, pb=-0.03, body=dict(R=0.122, TH=0.29, LA=0.14, LL=0.19, AW=0.021, LW=0.025), pose=dict(lean=-5.0, htilt=-4.0), c=dict(skin='#f6c49e', skin_sh='#dba27c', vest='#2b3a72', vest_sh='#1e2a58', leg='#7f9cc8', leg_far='#6884b0', hair='#4a2a16'),
      skin='#f6c49e', skin_sh='#dba27c', sleeve='#2b3a72', sleeve_dk='#1e2a58', sleeve_f=0.92, sleeve_w=1.45, hair='#4a2a16', hair_dk='#2e180a', hair_lt='#7a4a2a',
      stache='#4a2a16', stache_kind='droop', beard='goatee', glasses=False, hairdo='long', hat_on=True, shorts=False, sock=False, laces=False,
      boot='#1c1a1c', boot_dk='#0e0d0e', head=dict(sx=0.92, sy_top=1.12, sy_bot=1.42), nose=(0.15, 0.19), nose_col='#efa47e', eye=(0.29, 0.35),
      belt='#b0283a', buckle='#e8c040', cuff_gold='#e8c040', fringe_flip=True)
_cast('hornby', 'bicorne', 'navy', 1.42, pb=0.0, body=dict(R=0.13, TH=0.27, LA=0.14, LL=0.16, AW=0.030, LW=0.037), c=dict(skin='#e8ae86', skin_sh='#cc8e66', vest='#1f2a52', vest_sh='#151d3c', leg='#efece2', leg_far='#d4d0c4', hair='#6a6a72'),
      skin='#e8ae86', skin_sh='#cc8e66', sleeve='#1f2a52', sleeve_dk='#151d3c', sleeve_f=0.92, sleeve_w=1.45, hair='#6a6a72', hair_dk='#45454c', hair_lt='#9a9aa2',
      stache='#6a6a72', stache_kind='brush', beard='full', beard_col='#7a7a82', glasses=False, hairdo='cap', fringe=-0.50, fringe_amp=0.5, hat_on=True,
      shorts=False, sock=False, laces=False, boot='#1c1a1c', boot_dk='#0e0d0e', head=dict(sx=1.04, sy_top=1.04, sy_bot=1.30), nose=(0.20, 0.17), nose_col='#e69a74',
      eye=(0.30, 0.34), belt=None, cuff_gold='#efc84a')
_cast('kaiser', 'pickel', 'kaiser', 1.18, pb=0.13, body=dict(R=0.136, TH=0.25, LA=0.125, LL=0.14, AW=0.025, LW=0.031), pose=dict(lean=6.0, htilt=3.0), c=dict(skin='#ffd2b8', skin_sh='#ecb092', vest='#1f2d5a', vest_sh='#152044', leg='#22222a', leg_far='#18181e', hair='#f2f0ea'),
      skin='#ffd2b8', skin_sh='#ecb092', sleeve='#1f2d5a', sleeve_dk='#c8282a', sleeve_f=0.92, sleeve_w=1.45, hair='#f2f0ea', hair_dk='#bdbab2', hair_lt='#ffffff',
      stache='#f2f0ea', stache_kind='walrus', beard='chops_stache', beard_col='#e4e2dc', beard_dk='#a8a59c', brow='#f2f0ea', brow_w=1.25, glasses=False,
      hairdo='bald', hat_on=True, shorts=False, sock=False, laces=False, boot='#141418', boot_dk='#0a0a0c', head=dict(sx=1.06, sy_top=1.02, sy_bot=1.34),
      nose=(0.21, 0.19), nose_col='#f4ab8e', eye=(0.28, 0.32), belt=None, cuff_gold='#c8282a', teeth_vy=-0.98, back_detail=True)
_cast('marinheiro', 'sailor', 'sailor', 1.02, c=dict(skin='#7a4a30', skin_sh='#5e3622', vest='#f1eee6', vest_sh='#d4d0c4', leg='#26305a', leg_far='#1c2446', hair='#1c1412'),
      skin='#7a4a30', skin_sh='#5e3622', sleeve='#f1eee6', sleeve_dk='#d4d0c4', sleeve_f=0.92, sleeve_w=1.40, hair='#1c1412', hair_dk='#0e0a08', hair_lt='#3a2a24',
      stache_kind='none', glasses=False, hairdo='cap', fringe=-0.55, fringe_amp=0.4, hat_on=True, shorts=False, sock=False, laces=False,
      boot='#1c1a1c', boot_dk='#0e0d0e', head=dict(sx=1.0, sy_top=1.06, sy_bot=1.30), nose=(0.21, 0.17), nose_col='#8e5638', eye=(0.30, 0.35), belt=None)
_cast('pastor', 'feltro', 'plain', 1.04, c=dict(skin='#b8794e', skin_sh='#9a6038', vest='#e8d8b0', vest_sh='#ccb98e', leg='#4a4038', leg_far='#3a322c', hair='#1c1412', hatCol='#6a5038'),
      skin='#b8794e', skin_sh='#9a6038', sleeve='#e8d8b0', sleeve_dk='#ccb98e', sleeve_f=0.55, sleeve_w=1.55, hair='#1c1412', hair_dk='#0e0a08', hair_lt='#3a2a24',
      stache='#1c1412', stache_kind='brush', glasses=False, hairdo='cap', fringe=-0.55, hat_on=True, shorts=False, sock=False, laces=False,
      boot='#5a3a24', boot_dk='#3a2414', head=dict(sx=1.02, sy_top=1.04, sy_bot=1.32), nose=(0.21, 0.18), nose_col='#a86a44', eye=(0.30, 0.35), belt='#5a3a24')



# ======================================================================== expressões desenhadas (pálpebra, dentes, efeitos)
def _lids(P, ex, ey, rx, ry, head_c, blink):
    """P['lid'] = (cima 0..1, ângulo: + bravo / - triste, baixo 0..1). P['eye_arc'] = 'up' (fechado contente) / 'down'."""
    R = R_()
    out = []
    col = ES.C.get('skin', SKIN)
    sg_in = -1 if ex > head_c[0] else 1
    arc = P.get('eye_arc')
    if arc:
        full = ell(ex, ey, rx * 1.03, ry * 1.03, 36)
        out.append(_rx(full, col))
        k = 1 if arc == 'up' else -1
        a = [(ex - rx * 0.8 + 1.6 * rx * i / 10, ey + 0.05 * R - k * 0.16 * R * math.sin(math.pi * i / 10)) for i in range(11)]
        out.append(_ox(a, LINE, 0.055 * R))
        return out
    lid = P.get('lid')
    if not lid or blink >= 0.75:
        return out
    top, ang, bot = lid
    E = ell(ex, ey, rx * 1.04, ry * 1.04, 48)
    if top > 0:
        y0 = ey - ry + 2 * ry * top
        line = lambda x: y0 + ang * 0.45 * ry * ((x - ex) / rx) * sg_in
        pts = [(x, min(y, line(x))) for x, y in E]
        out.append(_rx(pts, col))
        edge = [(x, line(x)) for x in [ex - rx * 0.98 + 1.96 * rx * i / 12 for i in range(13)] if abs(line(x) - ey) < ry * (1 - ((x - ex) / rx) ** 2) ** 0.5 + 1e-6]
        if len(edge) > 1:
            out.append(_ox(edge, LINE, 0.045 * R))
    if bot > 0:
        y1 = ey + ry - 2 * ry * bot
        pts = [(x, max(y, y1)) for x, y in E]
        out.append(_rx(pts, col))
        edge = [(x, y1) for x in [ex - rx * 0.98 + 1.96 * rx * i / 12 for i in range(13)] if abs(y1 - ey) < ry * (1 - ((x - ex) / rx) ** 2) ** 0.5]
        if len(edge) > 1:
            out.append(_ox(edge, LINE, 0.035 * R))
    return out


def teeth_mouth(P, mx, my, sq, bo):
    R = R_()
    k = P['teeth']
    mw = P.get('mouth_w', 1.0)
    out = []
    W_ = (0.34 if k != 'smirk' else 0.22) * R * sq * mw
    if k == 'grit':                                        # dentes trincados (raiva / sorriso amarelo)
        h = 0.13 * R
        off = P.get('grit_curve', 0.0) * R               # >0 sorriso amarelo (cantos sobem), <0 raiva (cantos descem)
        top = [(mx - W_ + 2 * W_ * i / 12, my + 0.04 * R - h - off * (2 * i / 12 - 1) ** 2) for i in range(13)]
        bot = [(mx + W_ - 2 * W_ * i / 12, my + 0.04 * R + h - off * (2 * i / 12 - 1) ** 2) for i in range(13)]
        m = bo.wob(top + bot, 0.4, True)
        out += [_rx(m, '#fbfbf6')]
        mid = [(mx - W_ * 0.98 + 1.96 * W_ * i / 12, my + 0.04 * R - off * (2 * i / 12 - 1) ** 2) for i in range(13)]
        out.append(_ox(mid, LINE, 0.022 * R))
        for i in range(1, 6):
            x = mx - W_ + 2 * W_ * i / 6
            o_ = off * (2 * i / 6 - 1) ** 2
            out.append(_ox([(x, my + 0.04 * R - h * 0.95 - o_), (x, my + 0.04 * R + h * 0.95 - o_)], LINE, 0.016 * R))
        out.append(_ox(m, LINE, 0.034 * R, loop=True, desc='boca'))
        return out
    if k in ('grin', 'shout', 'smirk'):
        h = {'grin': 0.20, 'shout': 0.34, 'smirk': 0.12}[k] * R * P.get('mouth_h', 1.0)
        lift = P.get('smirk_side', 1) * 0.10 * R if k == 'smirk' else 0.0
        if k == 'shout':
            ctrl = [(mx - W_ * 0.9, my - 0.02 * R)] + [(mx + W_ * math.cos(t) * 0.95, my - 0.02 * R + h * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]][::-1]
            ctrl = [(mx - W_ * 0.9 + 1.8 * W_ * i / 8, my - 0.06 * R) for i in range(9)] + [(mx + W_ * 0.95 * math.cos(t), my - 0.04 * R + h * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]]
        else:
            ctrl = [(mx - W_ + 2 * W_ * i / 10, my - 0.03 * R - (lift * (i / 10)) ) for i in range(11)][::1] + \
                   [(mx + W_ * math.cos(t), my - 0.03 * R + h * math.sin(t) - lift * (0.5 + 0.5 * math.cos(t))) for t in [math.pi * i / 16 for i in range(17)]]
        m = bo.wob(ctrl, 0.4, True)
        out.append(_rx(m, '#7a1c24'))
        ys = min(p[1] for p in m)
        band = [(x, min(y, ys + h * (0.32 if k != 'shout' else 0.22))) for x, y in m]
        out.append(_rx(band, '#fbfbf6'))
        out.append(_rx(ell(mx, my + h * 0.70, W_ * 0.45, h * 0.25, 18), '#f2768a'))
        if k == 'grin':
            for i in range(1, 6):
                x = mx - W_ + 2 * W_ * i / 6
                out.append(_ox([(x, ys + 0.01 * R), (x, ys + h * 0.30)], LINE, 0.012 * R))
        out.append(_ox(m, LINE, 0.032 * R, loop=True, desc='boca'))
        return out
    return out


def fx_layers(P, head_c, hth, htilt, bo):
    R = R_()
    out = []
    cx, cy = head_c
    for f in P.get('fx', []):
        if f == 'smoke':                                   # fumaça saindo das orelhas / do alto da cabeça
            for sd in (-1, 1):
                for j in range(3):
                    c = (cx + sd * (1.05 + 0.25 * j) * R, cy - (0.55 + 0.38 * j) * R)
                    cl = bo.wob(ES._scallop(c[0], c[1], (0.16 + 0.06 * j) * R, 6, amp=0.15, ph=j + sd), 0.6, True)
                    out += [_reg0(cl, '#8f8a90' if j == 0 else '#b9b4ba'), _out0(cl, LINE, 0.006 * S, loop=True)]
        if f == 'sweat':                                   # gotas de suor
            for (dx, dy, r_) in ((1.05, -0.35, 0.10), (1.30, -0.70, 0.08), (-1.08, -0.10, 0.07)):
                c = (cx + dx * R, cy + dy * R)
                d = [(c[0], c[1] - r_ * 2.0 * R)] + [(c[0] + r_ * R * math.cos(t), c[1] + r_ * R * math.sin(t)) for t in [-0.3 + (math.pi + 0.6) * i / 12 for i in range(13)]]
                out += [_reg0(d, '#9fdcf5'), _out0(d, LINE, 0.005 * S, loop=True), _reg0(ell(c[0] - r_ * 0.35 * R, c[1], r_ * 0.25 * R, r_ * 0.35 * R, 8), (1, 1, 1, 0.9))]
        if f == 'vein':                                    # veia de raiva (cruz vermelha) na testa
            c = (cx + 0.55 * R, cy - 0.75 * R)
            for a in (0.4, 0.4 + math.pi / 2, 0.4 + math.pi, 0.4 + 3 * math.pi / 2):
                p0 = (c[0] + 0.05 * R * math.cos(a), c[1] + 0.05 * R * math.sin(a))
                p1 = (c[0] + 0.17 * R * math.cos(a + 0.35), c[1] + 0.17 * R * math.sin(a + 0.35))
                out += [_out0([p0, p1], LINE, 0.030 * R * 1.6), _out0([p0, p1], '#e0322c', 0.030 * R)]
        if f == 'sparkle':                                 # brilho de convencido
            for (dx, dy, r_) in ((1.15, -0.85, 0.13), (1.40, -0.45, 0.08)):
                c = (cx + dx * R, cy + dy * R)
                st = [(c[0] + (r_ if i % 2 == 0 else r_ * 0.3) * R * math.cos(math.pi * i / 4), c[1] + (r_ if i % 2 == 0 else r_ * 0.3) * R * math.sin(math.pi * i / 4)) for i in range(8)]
                out += [_reg0(st, '#f6d23a'), _out0(st, LINE, 0.004 * S, loop=True)]
        if f == 'lines':                                   # linhas de tensão
            for j in range(3):
                a = -0.9 + 0.35 * j
                out.append(_out0([(cx + 1.25 * R * math.cos(a), cy + 1.25 * R * math.sin(a)), (cx + 1.55 * R * math.cos(a), cy + 1.55 * R * math.sin(a))], LINE, 0.010 * S))
    return out



def whisker_tips(head_c, hth, htilt, bo):
    """De costas: só as pontas das suíças aparecendo dos lados da cabeça + a dobra da nuca."""
    R = R_()
    out = []
    cx, cy = head_c
    k = abs(math.cos(_yaw(hth)))
    for sd in (-1, 1):
        for j, (dy, rad) in enumerate(((-0.35, 0.20), (-0.68, 0.24))):
            c = (cx + sd * (0.98 * R * HEAD['sx'] + rad * R * 0.25), cy + dy * R * -1 * -1 + 0.0)
            c = (c[0], cy + (0.30 + 0.32 * j) * R)
            cl = bo.wob(ES._scallop(c[0], c[1], rad * R * k, 6, amp=0.14, ph=sd + j), 0.5, True)
            out += [_rx(cl, LINE), _rx([(px + (px - c[0]) * -0.06, py + (py - c[1]) * -0.06) for px, py in cl], CC.get('beard_col') or HAIR)]
    out.append(_ox(bo.wob([(cx - 0.35 * R, cy + 0.95 * R), (cx, cy + 1.02 * R), (cx + 0.35 * R, cy + 0.95 * R)], 0.4), SKIN_SH, 0.012 * S))
    if CC.get('back_detail'):
        hx = 0.98 * R * HEAD['sx']
        rim = cy - 0.30 * R
        sx_ = 0.97 * R * HEAD['sx']
        gd = bo.wob([(cx - sx_, rim - 0.04 * R), (cx - sx_ * 0.6, rim + 0.16 * R), (cx, rim + 0.24 * R), (cx + sx_ * 0.6, rim + 0.16 * R), (cx + sx_, rim - 0.04 * R),
                     (cx + sx_ * 0.9, rim - 0.12 * R), (cx - sx_ * 0.9, rim - 0.12 * R)], 0.3, True)
        out += [_rx(gd, '#1a181c'), _ox(gd, LINE, 0.010 * S, loop=True),           # aba de trás do capacete (protege a nuca)
                _ox(bo.wob([(cx - sx_ * 0.5, rim + 0.08 * R), (cx, rim + 0.14 * R), (cx + sx_ * 0.5, rim + 0.08 * R)], 0.3), '#4a4650', 0.006 * S)]
        tufos = [(-0.86, 0.10, 0.9), (-0.70, 0.22, 0.8), (-0.42, 0.30, 0.6), (-0.12, 0.33, 0.55), (0.18, 0.32, 0.6), (0.46, 0.29, 0.65), (0.72, 0.21, 0.8), (0.88, 0.09, 0.9)]
        for j, (u, dy, ln) in enumerate(tufos):          # cabelo branco RALO: tufinhos soltos debaixo da aba, pele aparecendo entre eles
            x0, y0 = cx + u * sx_, rim + dy * R
            for m in (-1, 0, 1):
                fio = [(x0 + m * 0.035 * R, y0), (x0 + m * 0.05 * R + 0.02 * R * (1 if j % 2 else -1), y0 + 0.10 * R * ln), (x0 + m * 0.07 * R, y0 + 0.17 * R * ln)]
                out += [_ox(fio, CC.get('hair_dk', '#bdbab2'), 0.011 * S), _ox(fio, HAIR, 0.006 * S)]
        out.append(_ox(bo.wob([(cx - 0.45 * R, cy + 0.62 * R), (cx, cy + 0.68 * R), (cx + 0.45 * R, cy + 0.62 * R)], 0.4), SKIN_SH, 0.010 * S))
        if math.cos(_yaw(hth)) < -0.9:
            for sd in (-1, 1):                          # pontas das orelhas saindo dos lados (só bem de costas)
                e = bo.wob(ell(cx + sd * (hx + 0.04 * R), cy + 0.02 * R, 0.13 * R * k, 0.22 * R, 18), 0.4, True)
                out += [_rx(e, SKIN), _ox(e, LINE, 0.009 * S, loop=True)]
        gw = 0.70 * R                                   # gola alta do uniforme cortando o pescoço
        g = bo.wob([(cx - gw, cy + 0.80 * R), (cx - gw * 0.5, cy + 0.76 * R), (cx + gw * 0.5, cy + 0.76 * R), (cx + gw, cy + 0.80 * R),
                    (cx + gw * 1.10, cy + 1.25 * R), (cx - gw * 1.10, cy + 1.25 * R)], 0.4, True)
        out += [_rx(g, CC.get('collar', '#b0262f')), _ox(g, LINE, 0.010 * S, loop=True),
                _ox(bo.wob([(cx - gw * 0.98, cy + 0.84 * R), (cx, cy + 0.80 * R), (cx + gw * 0.98, cy + 0.84 * R)], 0.3), '#e0b84a', 0.008 * S)]
    return out
