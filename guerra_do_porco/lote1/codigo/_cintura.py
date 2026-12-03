"""Folha das 4 vistas de cada personagem + detalhe ampliado da cintura. uso: python3 _cintura.py saida.jpg [estilos...]"""
import sys, os, math
H = os.getcwd(); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style, corpo_v3, cabelo_v3, perfil_v3, cabeca_antiga, corpo_v5
import sif, personagem as PG, render_rapido as RR, comp_teste as CT, pose_v3
from PIL import Image, ImageDraw, ImageFont
G = CT.G
out = sys.argv[1]; STS = sys.argv[2:] or ['elad', 'cutlar', 'griffin', 'pickett', 'hornby', 'kaiser']
VIS = [('frente', 0), ('3/4', 35), ('perfil', 90), ('costas', 180)]
rr = RR.Renderer(os.path.join(H, 'cache_cint'), os.path.join(H, 'synfig_tmp'))
jobs = []
for st in STS:
    for i, (nm, th) in enumerate(VIS):
        P = pose_v3.stand(st, float(th)); P = dict(P, style=st, expr='neutral', x=540.0, G=G)
        P['hands'] = {k: (v[0] + 540.0, v[1]) for k, v in P['hands'].items()}; P['feet'] = {k: (v[0] + 540.0, v[1]) for k, v in P['feet'].items()}
        lay, lim = PG.draw(dict(P), 400 + i)
        ct = math.cos(math.radians(th)); cx_ = (lim['R']['sh'][0] + lim['L']['sh'][0]) / 2; hd = {}
        for k in 'RL':
            sx_, hy_ = lim[k]['sh'][0], (lim[k]['hp'][1] + lim[k]['kn'][1]) / 2
            sg = 1 if sx_ >= cx_ else -1; oy = lim[k]['hand'][1] - P['hands'][k][1]
            hd[k] = (sx_ + sg * 0.030 * PG.S * abs(ct) + 0.02 * PG.S * (1 - abs(ct)) * (1 if k == 'L' else 0), hy_ - oy)
        P['hands'] = hd; P['hand_shape'] = {'R': 'lado', 'L': 'lado'}
        lay, lim = PG.draw(dict(P), 400 + i)
        hp = ((lim['R']['hp'][0] + lim['L']['hp'][0]) / 2, (lim['R']['hp'][1] + lim['L']['hp'][1]) / 2)
        jobs.append((st, nm, rr.render(sif.canvas([sif.group(lay, dx_px=0.0)]), nome='cint_%s_%d' % (st, i)), hp))
rr.finish()
W, Hh, Z = 230, 450, 230
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
T = Image.new('RGB', (4 * W + 4 * Z + 40, len(STS) * (Hh + 30) + 10), 'white'); d = ImageDraw.Draw(T)
for j, (st, nm, png, hp) in enumerate(jobs):
    r, c = j // 4, j % 4
    im = Image.open(png).convert('RGBA'); bg = Image.new('RGBA', im.size, (246, 241, 230, 255)); bg.alpha_composite(im)
    y0, y1 = 300, G + 60; x0 = 540 - (y1 - y0) * W / Hh / 2
    full = bg.crop((int(x0), y0, int(x0 + (y1 - y0) * W / Hh), y1)).resize((W, Hh))
    T.paste(full.convert('RGB'), (c * W, 30 + r * (Hh + 30)))
    s = 300; wz = bg.crop((int(hp[0] - s / 2), int(hp[1] - s * 0.55), int(hp[0] + s / 2), int(hp[1] + s * 0.45))).resize((Z, Z))
    T.paste(wz.convert('RGB'), (4 * W + 30 + c * Z, 30 + r * (Hh + 30) + 60))
    d.text((c * W + 6, 8 + r * (Hh + 30)), '%s %s' % (st.upper(), nm), fill='black', font=f)
    d.text((4 * W + 34 + c * Z, 30 + r * (Hh + 30) + 34), 'cintura %s' % nm, fill='black', font=f)
T.save(out, quality=88)
