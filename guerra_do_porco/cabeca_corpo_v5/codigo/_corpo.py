"""Folha de corpo: 4 vistas (frente, 3/4, perfil, costas), corpo inteiro. Salva a geometria (juntas) para a construção.
uso: python3 _corpo.py estilo saida.png [v4] [v5]"""
import sys, os, json, math
H = os.getcwd(); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style, corpo_v3, cabelo_v3, perfil_v3
if 'v6' in sys.argv[3:]:
    import cabeca_antiga, corpo_v5
if 'v4' in sys.argv[3:] or 'v5' in sys.argv[3:]:
    import cabeca_v4
if 'v5' in sys.argv[3:]:
    import cabeca_v5, corpo_v5
import sif, personagem as PG, animacao as A, render_rapido as RR
import comp_teste as CT
import pose_v3
from PIL import Image
st, out = sys.argv[1], sys.argv[2]
G = CT.G
VIS = [('frente', 0), ('3/4', 35), ('perfil', 90), ('costas', 180)]
rr = RR.Renderer(os.path.join(H, 'cache_corpo'), os.path.join(H, 'synfig_tmp'))
res = []
for i, (nm, th) in enumerate(VIS):
    P = pose_v3.stand(st, float(th)) if hasattr(pose_v3, 'stand') else None
    P = dict(P, style=st, expr='neutral', x=540.0, G=G)
    P['hands'] = {k: (v[0] + 540.0, v[1]) for k, v in P['hands'].items()}; P['feet'] = {k: (v[0] + 540.0, v[1]) for k, v in P['feet'].items()}
    lay, lim = PG.draw(dict(P), 400 + i)
    if 'v5' in sys.argv[3:] or 'v6' in sys.argv[3:]:   # folha: braço solto ao lado do corpo, a mão no meio da coxa
        ct = math.cos(math.radians(th)); cx_ = (lim['R']['sh'][0] + lim['L']['sh'][0]) / 2
        hd = {}
        for k in 'RL':
            sx_, hy_ = lim[k]['sh'][0], (lim[k]['hp'][1] + lim[k]['kn'][1]) / 2
            sg = 1 if sx_ >= cx_ else -1
            oy = lim[k]['hand'][1] - P['hands'][k][1]          # a mão desenhada sai deslocada do alvo (escala do corpo)
            hd[k] = (sx_ + sg * 0.030 * PG.S * abs(ct) + 0.02 * PG.S * (1 - abs(ct)) * (1 if k == 'L' else 0), hy_ - oy)
        P['hands'] = hd
        P['hand_shape'] = {'R': 'lado', 'L': 'lado'}
        lay, lim = PG.draw(dict(P), 400 + i)
    import elad_style as ES2
    HD = dict(ES2.HEAD); R = PG.R
    geo = dict(R=R, HD=HD, head=lim['head'], top=lim['head'][1] - HD['sy_top'] * R, chin=lim['head'][1] + HD['sy_bot'] * R,
               J={k: {j: lim[k][j] for j in ('sh', 'el', 'hand', 'hp', 'kn', 'ankle', 'foot')} for k in 'RL'}, G=G, th=th)
    png = rr.render(sif.canvas([sif.group(lay, dx_px=0.0)]), nome='corpo_%s_%s_%d' % (st, '_'.join(sys.argv[3:]) or 'v3', i))
    res.append((png, geo))
rr.finish()
W, Hh = 330, 640
T = Image.new('RGB', (W * 4, Hh), (246, 241, 230))
for i, (png, g) in enumerate(res):
    im = Image.open(png).convert('RGBA')
    y0, y1 = 300, G + 60; x0 = 540 - (y1 - y0) * W / Hh / 2
    c = im.crop((int(x0), y0, int(x0 + (y1 - y0) * W / Hh), y1)).resize((W, Hh))
    T.paste(c, (i * W, 0), c)
    g['crop'] = (x0, y0, (y1 - y0) / Hh)
T.save(out)
json.dump([g for _, g in res], open(out + '.json', 'w'), default=float)
