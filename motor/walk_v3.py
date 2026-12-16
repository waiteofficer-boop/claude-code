"""TESTE DE ANDAR v3: 2 s por personagem, de lado (perfil) e de costas, com o pé travado medido nos quadros renderizados.
Andar de Williams: contato -> DESCIDA (recuo, mais baixo) -> passagem -> SUBIDA (mais alto) -> contato; quadril balança de lado e gira
contra os ombros, braço oposto à perna com cotovelo dobrando, cabeça em arco. Cada personagem com seu adjetivo.
Uso: python3 walk_v3.py [nomes separados por vírgula]"""
import sys, os, math, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style as ES2
import corpo_v3, cabelo_v3
import sif, personagem as PG, animacao as A, render_rapido as RR
import andar_classico as WK
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S, G = PG.S, A.G
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OUT = os.path.join(H, 'saida_andar_v3'); os.makedirs(OUT, exist_ok=True)
BASE = dict(STEP=0.37, A_FRONT=0.144, ARM_SWING=20.0, SWAY=0.010, T_STEP=12, LEAN=1.0, L_UP=0.12, L_FORE=0.12, FOOT_LIFT=0.052, TWIST=5.0, ELBOW=1.0, HIP_TILT_W=0.0)
HK0 = [(0.0, 0.346), (1 / 6, 0.330), (2 / 6, 0.340), (3 / 6, 0.356), (4 / 6, 0.366), (5 / 6, 0.358)]   # contato, DESCIDA, -, passagem, SUBIDA, -

# adjetivo, passada (x perna), cadência (quadros por passo), sobe-desce, ginga, joelho, braço, cotovelo, inclinação, giro
PERS = {
    'elad':    dict(adj='curioso, normal', step=1.00, T=12, bob=1.0, sway=0.012, tilt=3.0, lift=1.0, arm=20, elbow=1.0, lean=1.0, twist=5),
    'cutlar':  dict(adj='desengoncado, joelho alto', step=1.10, T=11, bob=1.6, sway=0.014, tilt=4.0, lift=2.3, arm=32, elbow=1.45, lean=4.0, twist=8),
    'griffin': dict(adj='pesado e gingado', step=0.85, T=14, bob=1.35, sway=0.032, tilt=8.0, lift=0.8, arm=16, elbow=0.8, lean=0.0, twist=9),
    'pickett': dict(adj='empinado e marchado', step=1.05, T=10, bob=0.6, sway=0.006, tilt=2.0, lift=1.6, arm=28, elbow=0.30, lean=-5.0, twist=3),
    'hornby':  dict(adj='duro', step=0.90, T=13, bob=0.45, sway=0.004, tilt=1.0, lift=0.9, arm=7, elbow=0.20, lean=0.0, twist=1),
    'kaiser':  dict(adj='arrastado e curto', step=0.55, T=15, bob=0.40, sway=0.012, tilt=3.0, lift=0.25, arm=5, elbow=0.5, lean=8.0, twist=2),
}


def setup(st):
    for k, v in BASE.items():
        setattr(WK, k, v)
    b = dict(R=0.128, TH=0.27, LA=0.135, LL=0.17); b.update(ES2.CAST[st].get('body', {}))
    k = b['LL'] / 0.17
    p = PERS[st]
    WK.THIGH = WK.SHIN = b['LL']; WK.LEG = 2 * b['LL']
    WK.STEP = 0.37 * k * p['step']; WK.A_FRONT = 0.144 / 0.37 * WK.STEP
    WK.T_STEP = p['T']; WK.ARM_SWING = p['arm']; WK.ELBOW = p['elbow']; WK.LEAN = p['lean']; WK.TWIST = p['twist']
    WK.SWAY = p['sway']; WK.HIP_TILT_W = p['tilt']; WK.FOOT_LIFT = 0.052 * k * p['lift']
    WK.L_UP = WK.L_FORE = b['LA'] * 0.89
    m = 0.349
    WK.HIP_KEYS = [(t, k * (m + (v - m) * p['bob'])) for t, v in HK0]
    WK.WORLD = True; WK.FOOT_STAY = True
    return k


def pose_at(st, f, th, cx):
    tau = f / WK.T_STEP
    P, c = WK.pose(tau, th, cx, G, S)
    P.update(style=st, hip_abs=True, hands_abs=True)
    return P, c


def ficha(st):
    k = setup(st)
    hs = [WK.cycle(i / 48.0)['hip_y'] for i in range(96)]
    p = PERS[st]
    alt = 2 * k * 0.17 + 0.62     # altura aproximada do personagem em S (perna + tronco + cabeça)
    return dict(adj=p['adj'], cadencia='%.1f passos/s (%d quadros por passo)' % (24.0 / WK.T_STEP, WK.T_STEP),
                passada='%.0f%% da altura' % (100 * WK.STEP / alt),
                quadril='sobe e desce %.1f%% da altura (%.0f px numa tela de 1920 com ele a 1/2 da altura)' % (100 * (max(hs) - min(hs)) / alt, (max(hs) - min(hs)) / alt * 960),
                tronco='acompanha o quadril + squash de ate 0.8%%; ombro gira %d graus contra o quadril' % WK.TWIST,
                ginga='quadril vai %.1f%% da largura para cima do pe de apoio e inclina %d graus (de costas)' % (100 * WK.SWAY / 0.20, WK.HIP_TILT_W),
                joelho='tornozelo sobe %.0f%% da perna na passagem' % (100 * WK.FOOT_LIFT / WK.LEG),
                braco='balanco de %d graus, cotovelo x%.2f' % (WK.ARM_SWING, WK.ELBOW), inclinacao='%+.0f graus' % WK.LEAN)


def render(st, rr, view, N=48, SC=0.55):
    setup(st)
    th = 90 if view == 'lado' else 180
    WK.WORLD = view == 'lado'          # de costas: a câmera acompanha e o CHÃO corre para baixo junto com o pé de apoio
    trav = N / WK.T_STEP * WK.STEP * S
    cx = 540.0 - (trav / 2 if view == 'lado' else 0.0) / 1.0
    frames = []
    for f in range(N):
        q = f - f % 2                                  # desenhos em 2s; o mundo anda em 1s (o pé de apoio fica parado)
        P, c = pose_at(st, q, th, cx)
        lay, lim = PG.draw(dict(P), 900 + q // 2)
        png = rr.render(sif.canvas([sif.group(lay, dx_px=0.0, dy_px=GY - 960 - SC * (G - 960), scale=SC)]), nome='w_%s_%s_%03d' % (st, view, f))
        kd = 0.10 + 0.16 * abs(math.cos(math.radians(th)))
        gro = 0.0 if view == 'lado' else kd * (q / WK.T_STEP) * WK.STEP * S * SC
        frames.append(dict(f=f, q=q, png=png, A=c['A'], fase=c['legs'][c['A']]['fase'], leg_j=P['leg_j'], gro=gro, costas=view != 'lado'))
    return frames


GY = 1500.0


def to_img(p, SC=0.55):
    return (540 + SC * (p[0] - 540), GY + SC * (p[1] - G))


def medir(frames, SC=0.55):
    """Deslize do pé de apoio medido NA IMAGEM: com o pé plano no chão, a borda do calcanhar e a sola não podem andar."""
    pior, linhas = 0.0, []
    grupos = {}
    for fr in frames:
        if fr['fase'] != 'plano':
            continue
        key = (fr['A'], round(fr['leg_j'][fr['A']]['shoe'][0][0]))
        grupos.setdefault((fr['A'], int(fr['q'] // (2 * 100))), []).append(fr)
    for (leg, _), fs in grupos.items():
        pass
    # agrupa por apoio contínuo (mesma perna em quadros seguidos)
    runs, cur = [], []
    for fr in frames:
        if fr['fase'] == 'plano' and (not cur or (cur[-1]['A'] == fr['A'] and fr['f'] - cur[-1]['f'] == 1)):
            cur.append(fr)
        else:
            if len(cur) > 1: runs.append(cur)
            cur = [fr] if fr['fase'] == 'plano' else []
    if len(cur) > 1: runs.append(cur)
    for run in runs:
        meas = []
        for fr in run:
            a = np.asarray(Image.open(fr['png']).convert('RGBA'))[..., 3] > 128
            sh = [to_img(p, SC) for p in fr['leg_j'][fr['A']]['shoe']]
            x0, x1 = int(min(p[0] for p in sh)) - 12, int(max(p[0] for p in sh)) + 12
            y0, y1 = int(min(p[1] for p in sh)) - 4, int(max(p[1] for p in sh)) + 14
            B = 'L' if fr['A'] == 'R' else 'R'
            shb = [to_img(p, SC) for p in fr['leg_j'][B]['shoe']]
            # apaga o OUTRO pé (polígono dilatado) antes de medir: ele não pode sujar a borda do pé de apoio
            # cada pixel vai para o sapato (polígono, já com o desvio de +0.006S do estilo) mais perto
            from scipy.ndimage import distance_transform_edt as edt
            dy_ = 0.006 * S * SC
            def _dist(poly):
                m_ = Image.new('L', (a.shape[1], a.shape[0]), 0)
                ImageDraw.Draw(m_).polygon([(float(p[0]), float(p[1]) + dy_) for p in poly], fill=255)
                return edt(np.asarray(m_) == 0)
            a = a & ~((_dist(shb) < _dist(sh)) & (_dist(shb) < 16))
            win = a[max(0, y0):y1, max(0, x0):x1]
            ys = np.where(win.any(1))[0]
            if not len(ys):
                continue
            bot = ys.max()
            band = win[max(0, bot - 3):bot + 1]
            xs = np.where(band.any(0))[0]
            bx0, bx1 = min(p[0] for p in shb), max(p[0] for p in shb)
            by1 = max(p[1] for p in shb)
            l, r = x0 + xs.min(), x0 + xs.max()
            near = by1 > y0 + 4 and bx1 > l - 10 and bx0 < r + 10      # o outro pé encosta no pé de apoio (só aí a borda fica suja)
            side = 'centro' if fr.get('costas') else ('dir' if near and (bx0 + bx1) / 2 < (l + r) / 2 else 'esq' if near else 'ambas')
            meas.append((fr['f'], l, r, y0 + bot - fr['gro'], side))
        if len(meas) > 1:
            m0 = meas[0]
            for f, l, r, b, side in meas:
                if side == 'centro':
                    dx = abs((l + r) / 2 - (m0[1] + m0[2]) / 2)
                elif side == 'dir':
                    dx = abs(r - m0[2])
                elif side == 'esq':
                    dx = abs(l - m0[1])
                else:
                    dx = max(abs(l - m0[1]), abs(r - m0[2]))
                d = max(dx, abs(b - m0[3]))
                pior = max(pior, d)
                linhas.append((f, side, round(float(dx), 1), int(b - m0[3])))
    return pior, linhas


if __name__ == '__main__':
    CH = sys.argv[1].split(',') if len(sys.argv) > 1 else list(PERS)
    rr = RR.Renderer(os.path.join(H, 'cache_andar_v3'), os.path.join(H, 'synfig_tmp'))
    res = {}
    allf = {}
    for st in CH:
        for view in ('lado', 'costas'):
            allf[(st, view)] = render(st, rr, view)
    print(rr.finish())
    f8 = ImageFont.truetype(FT, 24)
    for st in CH:
        for view in ('lado', 'costas'):
            fr = allf[(st, view)]
            pior, lin = medir(fr)
            res['%s_%s' % (st, view)] = dict(pior_px=pior, linhas=lin)
            enc = RR.Encoder(os.path.join(OUT, 'andar_%s_%s.mp4' % (st, view)))
            for x in fr:
                bg = Image.new('RGB', (1080, 1920), (238, 232, 220))
                d = ImageDraw.Draw(bg)
                gy = int(to_img((0, G))[1]) - 60
                d.rectangle((0, gy, 1080, 1920), fill=(214, 204, 184))
                if view == 'lado':
                    for gx in range(0, 1080, 60):
                        d.line((gx, gy, gx - 40, 1920), fill=(200, 190, 170), width=2)
                else:                                   # faixas do chão que correm com o pé de apoio
                    for k_ in range(-2, 30):
                        yy = gy + ((k_ * 45 + x['gro']) % (45 * 30))
                        d.line((0, yy, 1080, yy), fill=(198, 186, 164), width=3)
                im = Image.open(x['png']).convert('RGBA'); bg.paste(im, (0, 0), im)
                d.text((30, 40), '%s - %s - %s' % (st.upper(), view, PERS[st]['adj']), fill=(30, 20, 20), font=f8)
                d.text((30, 76), 'q%02d  apoio=%s %s  | pe medido: %.1f px' % (x['f'] + 1, x['A'], x['fase'], pior), fill=(30, 20, 20), font=f8)
                enc.write(bg)
            enc.close()
        res[st + '_ficha'] = ficha(st)
    json.dump(res, open(os.path.join(OUT, 'medidas_%s.json' % '_'.join(CH)), 'w'), indent=1, ensure_ascii=False, default=float)
    for k, v in res.items():
        if 'pior_px' in v: print(k, 'pior', v['pior_px'])
