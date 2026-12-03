"""TESTE DE ANDAR v4 (pedido do Waite): câmera PARADA, personagem a ~60% da altura do quadro (16:9), passada maior,
DESCIDA e SUBIDA visíveis, quadril girando contra o ombro, ginga; o pé que passa sobe por CIMA do pé de apoio (não se sobrepõem).
Saída por personagem: andar_<st>_lado.mp4 (câmera parada), andar_<st>_costas.mp4, tira de 8 quadros e medidas.
Uso: python3 walk_v4.py griffin,cutlar"""
import sys, os, math, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style as ES2
import corpo_v3, cabelo_v3, perfil_v3, pose_v3
import sif, personagem as PG, animacao as A, render_rapido as RR
import andar_classico as WK
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt

S, G = PG.S, A.G
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OUT = os.path.join(H, 'saida_andar_v4'); os.makedirs(OUT, exist_ok=True)
W_, H_ = 1920, 1080
FLOOR = 985                                  # y do chão no quadro 16:9
ALT = 0.60                                   # altura do personagem / altura do quadro
GY = 1500.0                                  # y do chão dentro do PNG retrato do synfig
BASE = dict(STEP=0.37, A_FRONT=0.144, ARM_SWING=20.0, SWAY=0.010, T_STEP=12, LEAN=1.0, L_UP=0.12, L_FORE=0.12, FOOT_LIFT=0.052, TWIST=5.0, ELBOW=1.0, HIP_TILT_W=0.0)
# contato, DESCIDA (recuo: afunda), -, passagem, SUBIDA (na ponta do pé), -
HK0 = [(0.0, 0.346), (1 / 6, 0.322), (2 / 6, 0.338), (3 / 6, 0.356), (4 / 6, 0.370), (5 / 6, 0.360)]
PERS = {
    'elad':    dict(adj='curioso, normal', step=1.10, T=12, bob=1.6, sway=0.014, tilt=4.0, lift=1.6, arm=24, elbow=1.0, lean=1.0, twist=8),
    'cutlar':  dict(adj='desengonçado, joelho alto', step=1.25, T=11, bob=2.3, sway=0.016, tilt=5.0, lift=3.0, arm=36, elbow=1.45, lean=4.0, twist=11),
    'griffin': dict(adj='pesado e gingado', step=1.00, T=14, bob=2.1, sway=0.050, tilt=11.0, lift=2.7, arm=30, elbow=1.25, lean=0.0, twist=13),
    'pickett': dict(adj='empinado e marchado', step=1.15, T=10, bob=1.2, sway=0.008, tilt=2.5, lift=2.2, arm=30, elbow=0.30, lean=-5.0, twist=5),
    'hornby':  dict(adj='duro', step=1.00, T=13, bob=0.9, sway=0.006, tilt=1.5, lift=2.5, arm=9, elbow=0.20, lean=0.0, twist=6, rest=10),
    'kaiser':  dict(adj='arrastado e curto', step=0.75, T=15, bob=0.9, sway=0.014, tilt=3.5, lift=2.4, arm=6, elbow=0.5, lean=8.0, twist=6),
}
CLEAR = 0.095          # tornozelo na passagem, em S x k: o sapato que passa fica ACIMA do sapato de apoio


def setup(st):
    for k, v in BASE.items():
        setattr(WK, k, v)
    b = dict(R=0.128, TH=0.27, LA=0.135, LL=0.17); b.update(ES2.CAST[st].get('body', {}))
    k = b['LL'] / 0.17
    p = PERS[st]
    WK.THIGH = WK.SHIN = b['LL']; WK.LEG = 2 * b['LL']
    WK.STEP = 0.37 * k * p['step']; WK.A_FRONT = 0.144 / 0.37 * WK.STEP
    WK.T_STEP = p['T']; WK.ARM_SWING = p['arm']; WK.ELBOW = p['elbow']; WK.LEAN = p['lean']; WK.TWIST = p['twist']; WK.ARM_REST = p.get('rest', 0.0)
    WK.SWAY = p['sway']; WK.HIP_TILT_W = p['tilt']; WK.FOOT_LIFT = max(0.052 * p['lift'], CLEAR) * k
    WK.L_UP = WK.L_FORE = b['LA'] * 0.89
    m = 0.349
    WK.HIP_KEYS = [(t, k * (m + (v - m) * p['bob'])) for t, v in HK0]
    WK.WORLD = False; WK.FOOT_STAY = True
    return k


def pose_at(st, tau, th):
    P, c = WK.pose(tau, th, 540.0, G, S)
    P.update(style=st, hip_abs=True, hands_abs=True)
    return P, c


def to_png(p, SC):
    return (540 + SC * (p[0] - 540), GY + SC * (p[1] - G))


def ficha(st):
    k = setup(st)
    hs = [WK.cycle(i / 48.0)['hip_y'] for i in range(96)]
    p = PERS[st]
    alt = 2 * k * 0.17 + 0.62
    return dict(adj=p['adj'], cadencia='%.1f passos/s (%d quadros por passo)' % (24.0 / WK.T_STEP, WK.T_STEP),
                passada='%.0f%% da altura' % (100 * WK.STEP / alt),
                quadril='sobe e desce %.1f%% da altura' % (100 * (max(hs) - min(hs)) / alt),
                giro='ombro gira %d graus contra o quadril' % WK.TWIST,
                ginga='quadril vai %.1f%% da largura para cima do pé de apoio e inclina %d graus' % (100 * WK.SWAY / 0.20, WK.HIP_TILT_W),
                joelho='tornozelo sobe %.0f%% da perna na passagem' % (100 * WK.FOOT_LIFT / WK.LEG),
                braco='balanço de %d graus, cotovelo x%.2f' % (WK.ARM_SWING, WK.ELBOW), inclinacao='%+.0f graus' % WK.LEAN)


def altura_px(st, rr):
    png = rr.render(sif.canvas([sif.group(PG.draw(pose_v3.stand(st, 90), 11)[0], dx_px=540.0)]), nome='alt_%s' % st)
    return png


def render(st, rr, view, SC, N=48, taus=None):
    setup(st)
    th = 90 if view == 'lado' else 180
    T = WK.T_STEP
    adv = WK.STEP * S * SC                                     # px por passo
    frames = []
    items = [(f, (f - f % 2) / T) for f in range(N)] if taus is None else [(i, t) for i, t in enumerate(taus)]
    trav = N / T * adv
    x0 = W_ / 2 - trav / 2 - 540 if view == 'lado' else W_ / 2 - 540
    for f, tau in items:
        P, c = pose_at(st, tau, th)
        ox = x0 + (tau * adv if view == 'lado' else 0.0)       # câmera parada: o personagem atravessa o quadro
        oi = math.floor(ox); fr_ = ox - oi
        lay, _ = PG.draw(dict(P), 900 + int(tau * T) // 2)
        png = rr.render(sif.canvas([sif.group(lay, dx_px=fr_ * 1.0, dy_px=GY - 960 - SC * (G - 960), scale=SC)]),
                        nome='v4_%s_%s_%s' % (st, view, ('%03d' % f) if taus is None else 't%d' % f))
        kd = 0.10 + 0.16 * abs(math.cos(math.radians(th)))
        gro = 0.0 if view == 'lado' else kd * tau * WK.STEP * S * SC
        frames.append(dict(f=f, tau=tau, png=png, A=c['A'], fase=c['legs'][c['A']]['fase'], leg_j=P['leg_j'], oi=oi, fr=fr_, gro=gro,
                           costas=view != 'lado', hip=P['hip']))
    return frames


def layer(fr):
    """PNG retrato do personagem -> camada 16:9 (RGBA) na posição do quadro."""
    im = Image.open(fr['png']).convert('RGBA')
    L = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    L.alpha_composite(im, (0, 0), (0, 0)) if False else None
    L.paste(im, (fr['oi'], int(FLOOR - GY)), im)
    return L


def shoe_img(fr, key, SC):
    return [(p[0] + fr['oi'] + fr['fr'], p[1] + FLOOR - GY) for p in (to_png(q, SC) for q in fr['leg_j'][key]['shoe'])]


GEO = {}
geo_pior = [0.0]
def medir(frames, SC):
    """Pé de apoio medido NO QUADRO: cada pixel vai para o sapato mais perto; o calcanhar e a sola não podem andar."""
    pior, linhas = 0.0, []
    runs, cur = [], []
    for fr in frames:
        if fr['fase'] == 'plano' and (not cur or (cur[-1]['A'] == fr['A'] and fr['f'] - cur[-1]['f'] == 1)):
            cur.append(fr)
        else:
            if len(cur) > 1: runs.append(cur)
            cur = [fr] if fr['fase'] == 'plano' else []
    if len(cur) > 1: runs.append(cur)
    gap_min = 1e9
    for run in runs:
        meas = []
        for fr in run:
            _L = np.asarray(layer(fr)); a = (_L[..., 3] > 128) & (_L[..., :3].astype(int).sum(-1) < 3 * 90)   # só sola/contorno escuros: a sombra não entra
            sh = shoe_img(fr, fr['A'], SC); B = 'L' if fr['A'] == 'R' else 'R'; shb = shoe_img(fr, B, SC)
            # folga entre os sapatos (quando se cruzam na horizontal)
            if min(p[0] for p in shb) < max(p[0] for p in sh) and max(p[0] for p in shb) > min(p[0] for p in sh):
                gap_min = min(gap_min, min(p[1] for p in sh) - max(p[1] for p in shb))
            def dist(poly):
                m_ = Image.new('L', (W_, H_), 0); ImageDraw.Draw(m_).polygon([(float(x), float(y) + 0.006 * S * SC) for x, y in poly], fill=255)
                return edt(np.asarray(m_) == 0)
            GEO.setdefault(id(run), []).append((fr['f'], min(p[0] for p in sh), max(p[0] for p in sh), max(p[1] for p in sh)))
            dA, dB = dist(sh), dist(shb)
            a = a & ~(dB < dA)
            x0, x1 = int(min(p[0] for p in sh)) - 8, int(max(p[0] for p in sh)) + 8
            y0, y1 = int(min(p[1] for p in sh)) - 4, int(max(p[1] for p in sh)) + 16
            win = a[max(0, y0):y1, max(0, x0):x1]
            ys = np.where(win.any(1))[0]
            if not len(ys): continue
            bot = ys.max(); xs = np.where(win[max(0, bot - 3):bot + 1].any(0))[0]
            l, r = x0 + xs.min(), x0 + xs.max()
            if fr['costas']:
                meas.append((fr['f'], (l + r) / 2, (l + r) / 2, y0 + bot - fr['gro'], 'centro'))
            else:
                meas.append((fr['f'], l, r, y0 + bot, 'ambas'))
        if len(meas) > 1:
            m0 = meas[0]
            for f, l, r, b, side in meas:
                dx = max(abs(l - m0[1]), abs(r - m0[2]))
                d = max(dx, abs(b - m0[3]))
                pior = max(pior, d)
                linhas.append((f, side, round(float(dx), 1), int(b - m0[3])))
    for g in GEO.values():
        if not frames[0]['costas']:
            geo_pior[0] = max(geo_pior[0], max(max(abs(a - g[0][1]), abs(b - g[0][2]), abs(c - g[0][3])) for f, a, b, c in g))
    GEO.clear()
    return pior, linhas, gap_min


def fundo(view, gro=0.0):
    bg = Image.new('RGB', (W_, H_), (238, 232, 220)); d = ImageDraw.Draw(bg)
    gy = FLOOR - 40
    d.rectangle((0, gy, W_, H_), fill=(214, 204, 184))
    if view == 'lado':
        for gx in range(0, W_ + 80, 80):
            d.line((gx, gy, gx - 50, H_), fill=(200, 190, 170), width=2)
        for gx in range(0, W_, 160):                                       # réguas de referência (câmera parada)
            d.line((gx, gy - 6, gx, gy), fill=(150, 140, 120), width=2)
    else:
        for k_ in range(-2, 12):
            yy = gy + ((k_ * 22 + gro) % (22 * 6))
            d.line((0, yy, W_, yy), fill=(198, 186, 164), width=3)
    return bg


if __name__ == '__main__':
    CH = sys.argv[1].split(',')
    rr = RR.Renderer(os.path.join(H, 'cache_andar_v4'), os.path.join(H, 'synfig_tmp'))
    alt = {st: altura_px(st, rr) for st in CH}
    rr.finish()
    rr = RR.Renderer(os.path.join(H, 'cache_andar_v4'), os.path.join(H, 'synfig_tmp'))
    SCs = {}
    for st in CH:
        bb = Image.open(alt[st]).convert('RGBA').getbbox()
        SCs[st] = ALT * H_ / (bb[3] - bb[1])
    allf, strips = {}, {}
    for st in CH:
        SC = SCs[st]
        for view in ('lado', 'costas'):
            allf[(st, view)] = render(st, rr, view, SC)
        setup(st)
        # tira de 8: contato, descida, passagem, subida (x2) — fases da spline do quadril
        taus = [0, 1 / 6, 0.5, 4 / 6, 1, 1 + 1 / 6, 1.5, 1 + 4 / 6]
        strips[st] = render(st, rr, 'lado', SC, taus=taus)
    print(rr.finish())
    res = {}
    fB = ImageFont.truetype(FB, 30); fS = ImageFont.truetype(FB, 24)
    for st in CH:
        SC = SCs[st]
        for view in ('lado', 'costas'):
            fr = allf[(st, view)]
            geo_pior[0] = 0.0
            pior, lin, gap = medir(fr, SC)
            res['%s_%s' % (st, view)] = dict(pior_px=pior, linhas=lin, folga_min_px=gap, geometria_px=round(geo_pior[0], 2))
            enc = RR.Encoder(os.path.join(OUT, 'andar_%s_%s.mp4' % (st, view)), w=W_, h=H_) if 'w' in RR.Encoder.__init__.__code__.co_varnames else RR.Encoder(os.path.join(OUT, 'andar_%s_%s.mp4' % (st, view)))
            for x in fr:
                bg = fundo(view, x['gro']); bg.paste(layer(x), (0, 0), layer(x))
                d = ImageDraw.Draw(bg)
                d.text((40, 30), '%s - %s - %s' % (st.upper(), 'DE LADO (câmera parada)' if view == 'lado' else 'DE COSTAS', PERS[st]['adj']), fill=(30, 20, 20), font=fB)
                d.text((40, 72), 'q%02d  apoio=%s %s  | pé medido: %.1f px' % (x['f'] + 1, x['A'], x['fase'], pior), fill=(30, 20, 20), font=fS)
                enc.write(bg)
            enc.close()
        # tira de 8 quadros
        fr = strips[st]
        NOMES = ['CONTATO', 'DESCIDA', 'PASSAGEM', 'SUBIDA'] * 2
        lays = [layer(x) for x in fr]
        bbs = [l.getbbox() for l in lays]
        top = min(b[1] for b in bbs) - 20
        cw = max(b[2] - b[0] for b in bbs) + 40
        strip = Image.new('RGB', (cw * 8, FLOOR + 60 - top + 70), (243, 238, 228))
        d = ImageDraw.Draw(strip)
        hips = [x['hip'][1] if isinstance(x['hip'], (tuple, list)) else x['hip'] for x in fr]
        for i, (x, L, b) in enumerate(zip(fr, lays, bbs)):
            cx = (b[0] + b[2]) // 2
            Lp = Image.new('RGBA', (W_ + 2 * cw, H_), (0, 0, 0, 0)); Lp.paste(L, (cw, 0))
            crop = Lp.crop((cx + cw - cw // 2, top, cx + cw + cw - cw // 2, FLOOR + 60))
            bgc = Image.new('RGB', (W_ + 2 * cw, H_)); bgc.paste(fundo('lado'), (cw, 0)); bgc.paste(fundo('lado').crop((0, 0, cw, H_)), (0, 0)); bgc.paste(fundo('lado').crop((W_ - cw, 0, W_, H_)), (W_ + cw, 0))
            bgc = bgc.crop((cx + cw - cw // 2, top, cx + cw + cw - cw // 2, FLOOR + 60)); bgc.paste(crop, (0, 0), crop)
            strip.paste(bgc, (i * cw, 70))
            d.text((i * cw + 14, 18), '%d %s' % (i + 1, NOMES[i]), fill=(30, 20, 20), font=fS)
        # linha da altura do quadril (mostra descida e subida)
        for i, x in enumerate(fr):
            P, _ = pose_at(st, x['tau'], 90)
        strip.save(os.path.join(OUT, 'tira8_%s.jpg' % st), quality=90)
        res[st + '_ficha'] = ficha(st)
    json.dump(res, open(os.path.join(OUT, 'medidas_%s.json' % '_'.join(CH)), 'w'), indent=1, ensure_ascii=False, default=float)
    for k_, v in res.items():
        if 'pior_px' in v: print(k_, 'pior', v['pior_px'], 'folga', v['folga_min_px'])
