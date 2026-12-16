"""Teste do ombro/manga: python3 _ombro_teste.py saida.jpg plano1 20,21,...  (desenhos do plano, sem cenário)"""
import sys, os, math, importlib
H = os.getcwd(); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
out, nome, ns = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
M = importlib.import_module(nome)
import personagem as PG, render_rapido as RR, sif
from PIL import Image, ImageDraw
rr = RR.Renderer(os.path.join(H, 'cache_pt'), os.path.join(H, 'synfig_tmp'))
res = []
for n in ns:
    nm, P = M.drawing(n / 12.0); P['style'] = 'elad'
    lay, lim = PG.draw(dict(P), 100 + n)
    res.append((n, rr.render(sif.canvas([sif.group(lay)]), nome='om_%d' % n), lim))
rr.finish()
W = 600
S = Image.new("RGB", (len(res) * (W + 8), 830), (246, 241, 230)); d = ImageDraw.Draw(S)
for i, (n, png, lim) in enumerate(res):
    im = Image.open(png).convert('RGBA'); hx, hy = lim['head']
    c = im.crop((int(hx - 300), int(hy - 220), int(hx + 300), int(hy + 560))).resize((W, 780))
    bgc = Image.new('RGBA', c.size, (246, 241, 230, 255)); bgc.alpha_composite(c)
    S.paste(bgc.convert('RGB'), (4 + i * (W + 8), 40))
    d.text((8 + i * (W + 8), 12), 'desenho %d' % (n + 1), fill='black')
S.save(out, quality=90)
