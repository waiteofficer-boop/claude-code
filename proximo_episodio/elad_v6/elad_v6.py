"""ELAD v6 — redesenho pela REFERÊNCIA OFICIAL do Waite (proximo_episodio/referencias/elad_referencia_oficial.jpg).
Importar DEPOIS de plano_gen (que já carrega elad_style, corpo_v3, cabelo_v3, perfil_v3, cabeca_antiga, corpo_v5).
Só os episódios novos importam este módulo; o Jack e os antigos continuam com o Elad v5.

Da referência:
  - baixinho e cabeçudo: cabeça ~40% da altura, tronco curto, perninhas grossas, botas grandes;
  - cabelo castanho ESPETADO e desgrenhado (pontas para todo lado), sem o topete-gancho;
  - óculos redondos ENORMES de aro preto grosso; olho branco grande, pupila preta com brilho;
  - nariz de bolota grande rosa-avermelhado; bigodão castanho cheio; orelhas grandes; bochecha rosada;
  - camiseta verde-água, lenço vermelho com nó e pontas na frente, colete de safári cáqui-oliva com bolsos de lapela,
    bermuda cargo verde-oliva com bolso lateral, botas marrons. Sem o binóculo.
"""
import math
import elad_style as ES2
import personagem as PG
import estilos as ES
import cabelo_v3 as CB
import sif
import corpo_v5 as CV5

S = PG.S
CC, CURP = ES2.CC, ES2.CURP
_rx, _ox, _reg0, _out0, ell = ES2._rx, ES2._ox, ES2._reg0, ES2._out0, ES2.ell
LINE = ES2.LINE
HAIR_LINE = '#3a2312'                                             # contorno do cabelo: marrom escuro (não preto), como na referência

# ---------------------------------------------------------------- proporção e rosto
E = ES2.CAST['elad']
E['body'] = dict(R=0.165, TH=0.185, LA=0.125, LL=0.150, AW=0.031, LW=0.047)
E['hand_k'] = 0.165 / 0.108 * 1.17 * 0.80
E['neck'] = 0.40
E['head'] = dict(sx=1.10, sy_top=0.96, sy_bot=1.30)
E.update(lens_u=0.50, lens_r=(0.45, 0.44), eye_vy=0.02, brow_vy=0.55, brow_w=1.45, brow_u=0.48,
         nose=(0.25, 0.22), nose_col='#f08e86', nose_vy=-0.34,
         stache_vy=-0.56, mouth_vy=-0.90, teeth_vy=-0.90, ear_r=(0.30, 0.36), ear_y=0.16, belt=None, pose=dict(pupil=1.45))
ES.STYLE['elad'].update(W=1.02)
ES.STYLE['elad']['c'].update(vest='#b9ae7c', vest_sh='#988c5e', btn='#c9a24a')
ES.STYLE['elad']['shorts'] = '#76803f'
E.update(hair='#6e4a2e', hair_dk='#3e2615', hair_lt='#94704c', stache='#704120')

# ---------------------------------------------------------------- cabelo espetado
CB.SPEC['elad'] = dict(hl=0.86, temple=0.05, nape=-0.40, vol=1.08, part=0.10, whorl=(2.95, 0.62), skew=0.6,
                       front=[CB.lk(-1.05, 0.22, 0.26), CB.lk(-0.62, 0.12, 0.22), CB.lk(-0.22, 0.16, 0.20), CB.lk(0.20, 0.10, 0.20),
                              CB.lk(0.60, 0.14, 0.22), CB.lk(1.05, 0.24, 0.26)],          # franja curta: a testa aparece (referência)
                       back=[CB.lk(1.75, 0.16, 0.30), CB.lk(2.22, 0.24, 0.34), CB.lk(2.62, 0.18, 0.30), CB.lk(3.05, 0.28, 0.36),
                             CB.lk(-2.70, 0.20, 0.34), CB.lk(-2.28, 0.26, 0.34), CB.lk(-1.80, 0.14, 0.30)])

# pontas que saem da silhueta (ângulo na tela a partir do centro da cabeça, comprimento, largura), em unidades do raio
SPIKES = [(-176, 0.20, 0.13), (-158, 0.26, 0.14), (-138, 0.34, 0.15), (-121, 0.50, 0.17), (-104, 0.40, 0.16), (-88, 0.58, 0.18),
          (-72, 0.42, 0.16), (-56, 0.48, 0.16), (-40, 0.30, 0.14), (-22, 0.24, 0.13), (-4, 0.18, 0.12)]    # alto: tufos grandes pra cima; lados: curtos
LOOSE = []
# curvatura de cada tufo (rad): nos lados as pontas CAEM (para baixo), no alto viram de um lado pro outro
BEND = (-0.55, -0.45, -0.20, 0.22, -0.18, 0.12, -0.20, 0.26, 0.20, 0.45, 0.55)


def _spikes(head_c, hth, htilt, bo, P):
    """Coroa desgrenhada: UMA silhueta serrilhada que cobre o alto da calota (sem a linha do capacete por baixo),
    com tufos de tamanhos diferentes, cada um caindo para um lado."""
    R = PG.R
    cx, cy = head_c
    if bool(CC.get('hat_on')) and not P.get('noHat'):
        return []
    vol = CB.SPEC['elad']['vol'] + 0.18 * P.get('spike', 0.0)
    k = 1.0 + 0.6 * P.get('spike', 0.0) + P.get('curl_up', 0.0)
    lag = P.get('curl_lag', 0.0)
    rv = R * 0.96 * vol                                          # raio dos vales (silhueta da massa)
    outer = []
    angs = [s_[0] for s_ in SPIKES]
    P_ = lambda r, t: (cx + r * math.cos(t), cy + r * math.sin(t))
    for i, (ang, ln, w) in enumerate(SPIKES):                      # tufo em vírgula: os dois lados curvos para o mesmo lado (mecha penteada pelo vento)
        a0 = math.radians(ang - (angs[i] - angs[i - 1]) / 2 if i else ang - 9)
        a1 = math.radians(ang + ((angs[i + 1] - ang) / 2 if i + 1 < len(angs) else 9))
        bend = (0.26, -0.20, 0.32, -0.12, 0.20, -0.30, 0.14, -0.24, 0.22, -0.16)[i % 10] + lag * 0.5
        rt = rv + ln * R * k
        tip = P_(rt, math.radians(ang) + bend)
        if i == 0:
            outer.append(P_(rv, a0))
        for j in range(1, 6):                                       # lado 1: sobe curvando
            t = j / 6
            r_ = rv + (rt - rv) * (t ** 0.8)
            aa = a0 + (math.radians(ang) + bend - a0) * (t ** 1.6)
            outer.append(P_(r_, aa))
        outer.append(tip)
        for j in range(1, 6):                                       # lado 2: desce com barriga
            t = j / 6
            r_ = rt - (rt - rv) * (t ** 1.3)
            aa = math.radians(ang) + bend + (a1 - math.radians(ang) - bend) * (t ** 0.6)
            outer.append(P_(r_, aa))
        outer.append(P_(rv, a1))
    ri = R * 0.93
    inner = [(cx + ri * math.cos(t), cy + ri * math.sin(t)) for t in [math.radians(SPIKES[-1][0] + 9 - (SPIKES[-1][0] - SPIKES[0][0] + 18) * j / 20) for j in range(21)]]
    poly = [PG.rot_about(q, head_c, htilt) for q in outer + inner]
    edge = [PG.rot_about(q, head_c, htilt) for q in outer]
    poly = bo.wob(poly, 0.5, True)
    out = [_rx(poly, ES2.HAIR, desc='coroa_cabelo'), _ox(bo.wob(edge, 0.5), HAIR_LINE, 0.008 * S)]
    for i, (ang, ln, w) in enumerate(SPIKES):                    # fenda escura no meio de cada tufo
        am = math.radians(ang); bend = BEND[i % len(BEND)]
        q = [PG.rot_about((cx + (rv - 0.10 * R) * math.cos(am - 0.05), cy + (rv - 0.10 * R) * math.sin(am - 0.05)), head_c, htilt),
             PG.rot_about((cx + (rv + 0.30 * ln * R * k) * math.cos(am + 0.45 * bend), cy + (rv + 0.30 * ln * R * k) * math.sin(am + 0.45 * bend)), head_c, htilt),
             PG.rot_about((cx + (rv + 0.55 * ln * R * k) * math.cos(am + 0.80 * bend), cy + (rv + 0.55 * ln * R * k) * math.sin(am + 0.80 * bend)), head_c, htilt)]
        out.append(_ox(q, ES2.HAIR_DK, 0.004 * S, widths=[0.2, 1.0, 0.3]))          # risco de mecha (curvo, fino, dentro do tufo)
    for ang, ln, w, cv in LOOSE:
        a = math.radians(ang)
        pts = []
        for j in range(5):
            t = j / 4
            ra = rv + 0.1 * R + ln * R * t * k
            aa = a + math.radians(cv) * t * t
            pts.append(PG.rot_about((cx + ra * math.cos(aa), cy + ra * math.sin(aa)), head_c, htilt))
        out.append(_ox(bo.wob(pts, 0.4), HAIR_LINE, 0.006 * S, widths=[1.0, 0.9, 0.7, 0.5, 0.25]))
    return out


_cap_v3 = ES2._hair_cap


def hair_cap_v6(head_c, hth, htilt, bo, P):
    if CURP.get('style') != 'elad':
        return _cap_v3(head_c, hth, htilt, bo, P)
    base = _cap_v3(head_c, hth, htilt, bo, P)
    n_curl = 2 if not (bool(CC.get('hat_on')) and not P.get('noHat')) else 0      # tira o topete-gancho (2 camadas no começo)
    base = base[n_curl:]
    return base + _spikes(head_c, hth, htilt, bo, P)          # a coroa por CIMA da calota: esconde a linha de capacete


ES2._hair_cap = hair_cap_v6

# ---------------------------------------------------------------- óculos de aro grosso + brilho na pupila
_face_prev = PG.face_layers


def face_v6(head_c, hth, htilt, P, bo):
    out = _face_prev(head_c, hth, htilt, P, bo)
    if P.get('style') != 'elad':
        return out
    res = []
    for L in out:
        if 'desc="aro"' in L:                                      # aro bem mais grosso (referência): 1,7x a largura da linha
            import re
            L = re.sub(r'(name="width"><real value=")([-\d.]+)', lambda m: m.group(1) + '%.5f' % (float(m.group(2)) * 1.7), L, count=1)
        res.append(L)
        if 'desc="pupila"' in L:                                   # brilho branco na pupila
            import re
            m = re.findall(r'<point><vector><x>([-\d.]+)</x><y>([-\d.]+)</y></vector>', L)
            if m:
                xs = [float(a) * 60 + 540 for a, _ in m]; ys = [960 - float(b) * 60 for _, b in m]
                px, py = sum(xs) / len(xs), sum(ys) / len(ys); r = (max(xs) - min(xs)) / 2
                res.append(_rx(ell(px - 0.35 * r, py - 0.35 * r, 0.32 * r, 0.32 * r, 12), (1, 1, 1, 0.95)))
    R = PG.R                                                       # nariz de bolota POR CIMA do bigode (como na referência)
    (nx, ny), nv = PG.hpt(head_c, hth, 0.0, CC.get('nose_vy', -0.40), htilt, rr=1.10)
    if nv > -0.2:
        n = bo.wob(ell(nx, ny, CC['nose'][0] * R, CC['nose'][1] * R, 24), 0.4, True)
        res += [_rx(n, CC.get('nose_col', '#f5ad86')), _rx(ell(nx + 0.06 * R, ny + 0.07 * R, CC['nose'][0] * R * 0.7, CC['nose'][1] * R * 0.45, 16), (0.85, 0.40, 0.40, 0.35)),
                _ox(n, LINE, 0.030 * R, loop=True), _rx(ell(nx - 0.07 * R, ny - 0.08 * R, 0.06 * R, 0.045 * R, 10), (1, 1, 1, 0.75))]
    return res


PG.face_layers = face_v6

# ---------------------------------------------------------------- peito: sem binóculo, lenço com nó e pontas na frente
_of_prev = ES.outfit_front


def outfit_front_v6(kind, body_pt, bo, lw):
    if ES._CUR[0] != 'elad':
        return _of_prev(kind, body_pt, bo, lw)
    out = []
    p0, vis = body_pt(0, 0.9)
    if vis > 0.15:
        for sg in (-1, 1):                                          # gola da camiseta
            a, _ = body_pt(sg * 0.42, 1.02)
            b, _ = body_pt(sg * 0.10, 1.00)
            c, _ = body_pt(sg * 0.30, 0.88)
            g = bo.wob([a, b, c], 0.4, True)
            out += [_reg0(g, ES2.TEAL), _out0(g, LINE, 0.005 * S, loop=True)]
        k, kv = body_pt(0.0, 0.93)                                  # nó do lenço + duas pontas caindo
        RED, RED_SH = '#e8473a', '#b9332a'
        for sg in (-1, 1):
            tail = [(k[0] + sg * 0.012 * S, k[1]), (k[0] + sg * 0.070 * S, k[1] + 0.085 * S), (k[0] + sg * 0.040 * S, k[1] + 0.110 * S),
                    (k[0] + sg * 0.004 * S, k[1] + 0.026 * S)]
            tail = bo.wob(tail, 0.4, True)
            out += [_reg0(tail, RED if sg < 0 else RED_SH), _out0(tail, LINE, 0.006 * S, loop=True)]
        kn = bo.wob(ell(k[0], k[1], 0.026 * S, 0.020 * S, 16), 0.4, True)
        out += [_reg0(kn, RED), _out0(kn, LINE, 0.006 * S, loop=True)]
    return out


ES.outfit_front = outfit_front_v6


# ---------------------------------------------------------------- bigodão cheio (escova larga, pontas caindo um pouco)
E['stache_kind'] = 'bushy_v6'
_st_prev = ES2.stache_alt


def stache_v6(kind, sx, sy, sv, head_c, hth, htilt, bo, shock):
    if kind != 'bushy_v6':
        return _st_prev(kind, sx, sy, sv, head_c, hth, htilt, bo, shock)
    yw_ = PG.face_yaw(hth)
    if ES2.EYE_BACK and abs(math.sin(yw_)) > 0.62:               # perfil: usa o desenho de perfil do walrus
        return _st_prev('walrus', sx, sy, sv, head_c, hth, htilt, bo, shock)
    if sv < -0.1:
        return []
    R = PG.R
    w = R * max(0.45, sv)
    lift = 0.06 * R if shock else 0.0
    prof = [(0, -0.05), (0.22, -0.10), (0.48, -0.10), (0.74, -0.05), (1.00, 0.02), (0.96, 0.08), (0.74, 0.05), (0.50, 0.08), (0.26, 0.05), (0.0, 0.04)]
    st = []
    for sgn in (1, -1):
        pts = [PG.rot_about((sx + sgn * w * 0.80 * u, sy + v * R - lift * min(1, u)), head_c, htilt) for u, v in prof]
        st += pts if sgn > 0 else pts[::-1]
    st = bo.wob(st, 0.7, True)
    out = [_rx(st, ES2.STACHE, desc='bigode'), _ox(st, LINE, 0.030 * R, loop=True)]
    for u in (-0.62, -0.38, -0.14, 0.14, 0.38, 0.62):             # fios do bigode (textura de escova)
        q = [PG.rot_about((sx + u * w * 0.72, sy - 0.06 * R), head_c, htilt), PG.rot_about((sx + u * w * 0.76, sy + 0.06 * R), head_c, htilt)]
        out.append(_ox(bo.wob(q, 0.3), ES2.HAIR_DK, 0.012 * R))
    return out


ES2.stache_alt = stache_v6

# ---------------------------------------------------------------- colete: bolsos proporcionais, cáqui
_ol_prev = ES.outfit_layers


def outfit_layers_v6(kind, tor, body_pt, ct, bo):
    if ES._CUR[0] != 'elad':
        return _ol_prev(kind, tor, body_pt, ct, bo)
    out = []
    O = sif.BLEND_ONTO
    if ct > -0.2:                                              # colete aberto: camiseta verde-água no meio
        L_ = [p for p, vv in (body_pt(-0.26, 1.05 - i * 0.085) for i in range(11)) if vv > -0.1]
        R_s = [p for p, vv in (body_pt(0.26, 1.05 - i * 0.085) for i in range(11)) if vv > -0.1]
        if len(L_) > 2 and len(R_s) > 2:
            sh = bo.wob(L_ + R_s[::-1], 0.6, True)
            out += [_reg0(sh, ES2.TEAL, blend=O), _out0(L_, LINE, 0.006 * S, blend=O), _out0(R_s, LINE, 0.006 * S, blend=O)]
        for ph, v, big in ((-0.58, 0.70, 0), (0.58, 0.70, 0), (-0.58, 0.28, 1), (0.58, 0.28, 1)):    # 2 no peito, 2 grandes embaixo
            c0, vis = body_pt(ph, v)
            if vis < 0.25:
                continue
            sq = min(1.0, vis)
            w2, h2 = (0.022 + 0.006 * big) * S * sq, (0.020 + 0.008 * big) * S
            rect = bo.wob([(c0[0] - w2, c0[1] - h2), (c0[0] + w2, c0[1] - h2), (c0[0] + w2 * 0.95, c0[1] + h2), (c0[0] - w2 * 0.95, c0[1] + h2)], 0.5, True)
            flap = [(c0[0] - w2 * 1.08, c0[1] - h2 * 1.05), (c0[0] + w2 * 1.08, c0[1] - h2 * 1.05), (c0[0] + w2 * 1.0, c0[1] - h2 * 0.30), (c0[0] - w2 * 1.0, c0[1] - h2 * 0.30)]
            out += [_reg0(rect, '#a99d6c', blend=O), _out0(rect, LINE, 0.0045 * S, loop=True, blend=O),
                    _reg0(flap, '#c2b682', blend=O), _out0(flap, LINE, 0.0045 * S, loop=True, blend=O),
                    _reg0(ell(c0[0], c0[1] - h2 * 0.62, 0.005 * S, 0.005 * S, 12), '#6b5a2e', blend=O)]
    return out


ES.outfit_layers = outfit_layers_v6

# cinto escondido: o colete cai por cima da cintura (referência); o cós fica da cor da bermuda
CV5.BELT['elad'] = ('#5f6a32', '#5f6a32')

# ---------------------------------------------------------------- botas grandes (referência): sem meia branca
E['sock'] = False
BOTA = (1.30, 1.55)                                              # largura, altura
_shoe_local_prev, _shoe_shape_prev = PG._shoe_local, PG.shoe_shape


def _shoe_local_v6(prof):
    pts, toe, heel = _shoe_local_prev(prof)
    if CURP.get('style') != 'elad':
        return pts, toe, heel
    return [(x * BOTA[0], y * BOTA[1]) for x, y in pts], toe * BOTA[0], heel * BOTA[0]


def shoe_shape_v6(sole, roll, face_sx, prof):
    if CURP.get('style') == 'elad' and prof < 0.35:               # de frente: bota larga e alta
        w, h = 0.036 * S * BOTA[0], 0.030 * S * BOTA[1]
        return [(sole[0] + w * math.cos(math.pi * i / 20), sole[1] - h * math.sin(math.pi * i / 20)) for i in range(21)]
    return _shoe_shape_prev(sole, roll, face_sx, prof)


PG._shoe_local, PG.shoe_shape = _shoe_local_v6, shoe_shape_v6


# ---------------------------------------------------------------- lente transparente: pele atrás do vidro, olho branco oval dentro
import re as _re
_face_v6a = PG.face_layers
SKIN_GLASS = (0.98, 0.82, 0.71, 1.0)          # pele vista pelo vidro (aparece em volta do olho)


def _col(c):
    return '<color><r>%.6f</r><g>%.6f</g><b>%.6f</b><a>%.6f</a></color>' % c


def face_v6b(head_c, hth, htilt, P, bo):
    out = _face_v6a(head_c, hth, htilt, P, bo)
    if P.get('style') != 'elad':
        return out
    res = []
    skip = 0
    for L in out:
        if skip and 'type="outline"' in L:
            skip -= 1
            continue
        if 'desc="aro' in L:
            res.append(L); skip = 2
            continue
        if '<r>0.350000</r><g>0.330000</g><b>0.360000</b>' in L:   # contorno cinza do olho do kit
            continue
        if 'desc="olho_branco"' in L:
            m = _re.findall(r'<point><vector><x>([-\d.]+)</x><y>([-\d.]+)</y></vector>', L)
            L2 = _re.sub(r'<color>.*?</color>', _col(SKIN_GLASS), L, count=1)
            res.append(L2)
            if m:
                xs = [float(a) * 60 + 540 for a, _ in m]; ys = [960 - float(b) * 60 for _, b in m]
                cx_, cy_ = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
                rx_, ry_ = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
                e = bo.wob(ell(cx_, cy_ + 0.04 * ry_, rx_ * 0.62, ry_ * 0.72, 30), 0.3, True)
                res += [_rx(e, '#fdfbf5'), _ox(e, (0.42, 0.30, 0.24, 0.9), 0.008 * S, loop=True)]
            continue
        res.append(L)
    return res


PG.face_layers = face_v6b
E['pose'] = dict(pupil=1.75)

# ---------------------------------------------------------------- traço mais fino (a referência tem linha fina e firme)
_draw_v6 = PG.draw
TRACO = 0.78


def draw_v6(P, seed):
    lay, lim = _draw_v6(P, seed)
    if P.get('style') != 'elad':
        return lay, lim
    f = lambda m: m.group(1) + '%.5f' % (float(m.group(2)) * TRACO)
    lay = [_re.sub(r'(<layer type="outline"[^>]*>.*?name="width"><real value=")([-\d.]+)', f, L, flags=_re.S) if 'type="outline"' in L else L for L in lay]
    return lay, lim


PG.draw = draw_v6

# ---------------------------------------------------------------- bermuda cargo até o joelho, com bolso lateral
import corpo_v3 as CV3
_shorts_prev = CV3.shorts_layers


def shorts_v6(pts, color):
    if CURP.get('style') != 'elad':
        return _shorts_prev(pts, color)
    cut0 = ES2._cut
    ES2._cut = lambda p, f: cut0(p, 0.92 if abs(f - 0.60) < 1e-6 else f)
    try:
        o = _shorts_prev(pts, color)
    finally:
        ES2._cut = cut0
    sp = cut0(pts, 0.62)
    c = sp[-1]
    w2, h2 = 0.030 * S, 0.034 * S
    rect = [(c[0] - w2, c[1] - h2), (c[0] + w2, c[1] - h2), (c[0] + w2 * 0.92, c[1] + h2), (c[0] - w2 * 0.92, c[1] + h2)]
    flap = [(c[0] - w2 * 1.08, c[1] - h2 * 1.05), (c[0] + w2 * 1.08, c[1] - h2 * 1.05), (c[0] + w2, c[1] - h2 * 0.35), (c[0] - w2, c[1] - h2 * 0.35)]
    o += _reg0(rect, '#6c7638') + _out0(rect, LINE, 0.0045 * S, loop=True) + _reg0(flap, '#838d48') + _out0(flap, LINE, 0.0045 * S, loop=True)
    o += _reg0(ell(c[0], c[1] - h2 * 0.65, 0.005 * S, 0.005 * S, 10), '#3e3a22')
    return o


CV3.shorts_layers = shorts_v6


# ---------------------------------------------------------------- boca grande falando (em D, embaixo do bigode) + rubor maior
ABERTA = ('A', 'E', 'D', 'C', 'BIG', 'O')


def face_v6c(head_c, hth, htilt, P, bo):
    if P.get('style') == 'elad' and P.get('teeth'):              # sorriso com dentes: a boca nova desenha os dentes (os do kit sobravam soltos)
        P = dict(P, teeth=None, mouth=P.get('mouth') or 'A', _ri=True)
    out = face_v6b(head_c, hth, htilt, P, bo)
    if P.get('style') != 'elad':
        return out
    R = PG.R
    m = P.get('mouth')
    talk = m in ABERTA or P.get('teeth') or P.get('_ri') or P.get('expr') == 'shock'
    R = ES2.R_()
    for side in (-1, 1):                                          # bochecha rosada grande (referência)
        (bx, by), v = PG.hpt(head_c, hth, side * 0.66, -0.46, htilt)
        if v > 0.2:
            out.insert(min(6, len(out)), _rx(ell(bx, by, 0.24 * R * v, 0.15 * R, 20), (0.97, 0.48, 0.50, 0.40), feather=10))
    if not talk:
        return out
    R = ES2.R_()
    def _c(h):
        h = h.lstrip('#'); return '<r>%.6f</r><g>%.6f</g><b>%.6f</b>' % tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    TIRA = (_c('f2768a'), _c('fbf8f2'), _c('7a1c24'))               # língua, dentes e boca do kit: saem (a boca nova entra no lugar)
    out = [L for L in out if not ('desc="boca_aberta"' in L or 'desc="boca"' in L or any(t in L for t in TIRA))]
    (mx, my), mv = PG.hpt(head_c, hth, 0.02, CC.get('stache_vy', -0.54), htilt)
    if mv < 0.2:
        return out
    sq = min(1.0, max(0.55, mv * 1.3))
    hw = (0.30 if m == 'O' else 0.56) * R * sq
    hh = (0.42 if m in ('O', 'BIG') or P.get('expr') == 'shock' else 0.36) * R + 0.08 * R * P.get('jaw', 0.0)
    top = my + 0.05 * R
    pts = [(mx - hw, top), (mx + hw, top)] + [(mx + hw * math.cos(t), top + hh * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]]
    if m == 'O':
        pts = ell(mx, top + hh * 0.5, hw, hh * 0.55, 24)
    pts = [PG.rot_about(q, head_c, htilt) for q in pts]
    pts = bo.wob(pts, 0.4, True)
    tg = [PG.rot_about(q, head_c, htilt) for q in ell(mx + 0.04 * R, top + hh * 0.74, hw * 0.55, hh * 0.30, 18)]
    teeth = [PG.rot_about(q, head_c, htilt) for q in [(mx - hw * 0.70, top), (mx + hw * 0.70, top), (mx + hw * 0.62, top + 0.07 * R), (mx - hw * 0.62, top + 0.07 * R)]]
    boca = [_rx(pts, '#6e1a22', desc='boca_v6'), _rx(tg, '#f07a8a'), _rx(teeth, '#fbf8f2'), _ox(pts, LINE, 0.022 * R, loop=True)]
    i = next((j for j, L in enumerate(out) if 'desc="bigode"' in L), len(out))
    return out[:i] + boca + out[i:]


PG.face_layers = face_v6c


# ---------------------------------------------------------------- mechas caindo nas laterais (por cima das orelhas), como na referência
_hair_v6_prev = ES2._hair_cap


def hair_cap_v6b(head_c, hth, htilt, bo, P):
    out = _hair_v6_prev(head_c, hth, htilt, bo, P)
    if CURP.get('style') != 'elad' or (bool(CC.get('hat_on')) and not P.get('noHat')):
        return out
    R = PG.R
    cx, cy = head_c
    yaw = PG.face_yaw(hth)
    for side in (-1, 1):
        if math.cos(yaw + side * math.pi / 2) < -0.35:             # lado escondido: não desenha
            continue
        bx = cx + side * 0.92 * R
        locks = []
        for j, (dx, dy, ln) in enumerate(((0.00, -0.45, 0.42), (0.06, -0.30, 0.36), (0.12, -0.15, 0.26))):
            r0 = (bx + side * dx * R, cy + dy * R)
            tip = (r0[0] + side * (0.10 + 0.05 * j) * R, r0[1] + ln * R)
            l = [r0, (r0[0] + side * 0.11 * R, r0[1] + 0.04 * R), (tip[0] + side * 0.02 * R, tip[1] - 0.10 * R), tip,
                 (tip[0] - side * 0.06 * R, tip[1] - 0.16 * R), (r0[0] - side * 0.08 * R, r0[1] + 0.06 * R)]
            l = bo.wob([PG.rot_about(q, head_c, htilt) for q in l], 0.4, True)
            out += [_rx(l, ES2.HAIR), _ox(l[1:5], HAIR_LINE, 0.007 * S)]
    return out


ES2._hair_cap = hair_cap_v6b
