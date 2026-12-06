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

# ---------------------------------------------------------------- proporção e rosto
E = ES2.CAST['elad']
E['body'] = dict(R=0.165, TH=0.185, LA=0.125, LL=0.150, AW=0.031, LW=0.047)
E['hand_k'] = 0.165 / 0.108 * 1.17 * 0.80
E['neck'] = 0.40
E['head'] = dict(sx=1.04, sy_top=1.00, sy_bot=1.06)
E.update(lens_u=0.50, lens_r=(0.50, 0.48), eye_vy=-0.02, brow_vy=0.50, brow_w=1.25,
         nose=(0.27, 0.24), nose_col='#ef8a84', nose_vy=-0.36,
         stache_vy=-0.46, mouth_vy=-0.84, teeth_vy=-0.88, ear_r=(0.26, 0.34), ear_y=0.06, belt=None, pose=dict(pupil=1.45))
ES.STYLE['elad'].update(W=1.02)
ES.STYLE['elad']['c'].update(vest='#b9ae7c', vest_sh='#988c5e', btn='#c9a24a')
ES.STYLE['elad']['shorts'] = '#76803f'
E.update(hair='#7a4a26', hair_dk='#553218', hair_lt='#9c6a3e', stache='#7a4a26')

# ---------------------------------------------------------------- cabelo espetado
CB.SPEC['elad'] = dict(hl=0.42, temple=-0.04, nape=-0.40, vol=1.22, part=0.10, whorl=(2.95, 0.62), skew=0.6,
                       front=[lk for lk in (CB.lk(-0.95, 0.20, 0.26), CB.lk(-0.62, 0.34, 0.30), CB.lk(-0.28, 0.40, 0.28), CB.lk(0.05, 0.30, 0.26),
                                            CB.lk(0.36, 0.44, 0.30), CB.lk(0.68, 0.30, 0.28), CB.lk(0.98, 0.22, 0.26))],
                       back=[CB.lk(1.75, 0.16, 0.30), CB.lk(2.22, 0.24, 0.34), CB.lk(2.62, 0.18, 0.30), CB.lk(3.05, 0.28, 0.36),
                             CB.lk(-2.70, 0.20, 0.34), CB.lk(-2.28, 0.26, 0.34), CB.lk(-1.80, 0.14, 0.30)])

# pontas que saem da silhueta (ângulo na tela a partir do centro da cabeça, comprimento, largura), em unidades do raio
SPIKES = [(-168, 0.20, 0.17), (-152, 0.34, 0.20), (-131, 0.26, 0.16), (-117, 0.42, 0.22), (-97, 0.30, 0.17), (-84, 0.46, 0.21),
          (-66, 0.28, 0.17), (-50, 0.38, 0.20), (-30, 0.22, 0.17), (-14, 0.16, 0.14)]                # tufos irregulares (ângulo, comprimento, largura)
LOOSE = []                                                                                         # sem fios soltos (pareciam antenas)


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
    for i, (ang, ln, w) in enumerate(SPIKES):
        a0 = math.radians(ang - (angs[i] - angs[i - 1]) / 2 if i else ang - 9)
        a1 = math.radians(ang + ((angs[i + 1] - ang) / 2 if i + 1 < len(angs) else 9))
        bend = (0.22, -0.18, 0.30, -0.10, 0.16, -0.26, 0.12, -0.22, 0.20, -0.14)[i % 10] + lag * 0.5
        am = math.radians(ang)
        rt = rv + ln * R * k
        if i == 0:
            outer.append((cx + rv * math.cos(a0), cy + rv * math.sin(a0)))
        outer.append((cx + (rv + 0.45 * ln * R * k) * math.cos(am - 0.4 * (a1 - a0) + 0.5 * bend * 0.4), cy + (rv + 0.45 * ln * R * k) * math.sin(am - 0.4 * (a1 - a0) + 0.5 * bend * 0.4)))
        outer.append((cx + rt * math.cos(am + bend), cy + rt * math.sin(am + bend)))                       # ponta
        outer.append((cx + (rv + 0.30 * ln * R * k) * math.cos(am + 0.35 * (a1 - a0)), cy + (rv + 0.30 * ln * R * k) * math.sin(am + 0.35 * (a1 - a0))))
        outer.append((cx + rv * math.cos(a1), cy + rv * math.sin(a1)))                                     # vale
    ri = R * 0.78
    inner = [(cx + ri * math.cos(t), cy + ri * math.sin(t)) for t in [math.radians(SPIKES[-1][0] + 9 - (SPIKES[-1][0] - SPIKES[0][0] + 18) * j / 20) for j in range(21)]]
    poly = [PG.rot_about(q, head_c, htilt) for q in outer + inner]
    edge = [PG.rot_about(q, head_c, htilt) for q in outer]
    poly = bo.wob(poly, 0.5, True)
    out = [_rx(poly, ES2.HAIR, desc='coroa_cabelo'), _ox(bo.wob(edge, 0.5), LINE, 0.010 * S)]
    for i, (ang, ln, w) in enumerate(SPIKES):                    # fenda escura no meio de cada tufo
        am = math.radians(ang); bend = (0.22, -0.18, 0.30, -0.10, 0.16, -0.26, 0.12, -0.22, 0.20, -0.14)[i % 10]
        q = [PG.rot_about((cx + (rv - 0.12 * R) * math.cos(am), cy + (rv - 0.12 * R) * math.sin(am)), head_c, htilt),
             PG.rot_about((cx + (rv + 0.25 * ln * R * k) * math.cos(am + 0.3 * bend), cy + (rv + 0.25 * ln * R * k) * math.sin(am + 0.3 * bend)), head_c, htilt)]
        out.append(_ox(q, ES2.HAIR_DK, 0.006 * S, widths=[0.3, 1.0]))
    for ang, ln, w, cv in LOOSE:
        a = math.radians(ang)
        pts = []
        for j in range(5):
            t = j / 4
            ra = rv + 0.1 * R + ln * R * t * k
            aa = a + math.radians(cv) * t * t
            pts.append(PG.rot_about((cx + ra * math.cos(aa), cy + ra * math.sin(aa)), head_c, htilt))
        out.append(_ox(bo.wob(pts, 0.4), LINE, 0.006 * S, widths=[1.0, 0.9, 0.7, 0.5, 0.25]))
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
    prof = [(0, -0.15), (0.28, -0.20), (0.55, -0.17), (0.80, -0.08), (0.95, 0.06), (0.90, 0.18), (0.72, 0.15), (0.50, 0.19), (0.26, 0.15), (0.0, 0.11)]
    st = []
    for sgn in (1, -1):
        pts = [PG.rot_about((sx + sgn * w * 0.66 * u, sy + v * R - lift * min(1, u)), head_c, htilt) for u, v in prof]
        st += pts if sgn > 0 else pts[::-1]
    st = bo.wob(st, 0.7, True)
    out = [_rx(st, ES2.STACHE, desc='bigode'), _ox(st, LINE, 0.030 * R, loop=True)]
    for u in (-0.62, -0.38, -0.14, 0.14, 0.38, 0.62):             # fios do bigode (textura de escova)
        q = [PG.rot_about((sx + u * w * 0.66, sy - 0.10 * R), head_c, htilt), PG.rot_about((sx + u * w * 0.70, sy + 0.08 * R), head_c, htilt)]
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
