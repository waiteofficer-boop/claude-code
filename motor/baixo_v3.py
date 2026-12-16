"""Close da parte de baixo (perfil e costas) do elenco. Uso: python3 baixo_v3.py saida.jpg [nomes] [views]"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style as ES2
import corpo_v3, cabelo_v3
import sif, personagem as PG, animacao as A, render_rapido as RR
from PIL import Image
rr = RR.Renderer(os.path.join(H, 'cache_v3'), os.path.join(H, 'synfig_tmp'))
CH = sys.argv[2].split(',') if len(sys.argv) > 2 else ['elad', 'cutlar', 'griffin', 'pickett', 'hornby', 'kaiser']
VI = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else [90, 180, 0]
ps = {}
for st in CH:
    for th in VI:
        h, f = A.idle_targets(th, 0.0)
        lay, _ = PG.draw(dict(th=th, hth=th, G=A.G, hip=A.HIP0, hands=h, feet=f, x=0.0, style=st, expr='neutral', boil=1.5), 11)
        ps[(st, th)] = rr.render(sif.canvas([sif.group(lay, dx_px=540.0)]), nome='b_%s_%d' % (st, th))
rr.finish()
CW, CHh = 330, 420
T = Image.new('RGB', (CW * len(VI), CHh * len(CH)), (243, 238, 228))
for r, st in enumerate(CH):
    for c, th in enumerate(VI):
        im = Image.open(ps[(st, th)]).convert('RGBA'); bb = im.getbbox()
        im = im.crop((bb[0], bb[1] + int(0.42 * (bb[3] - bb[1])), bb[2], bb[3]))
        k = min((CW - 10) / im.width, (CHh - 10) / im.height); im = im.resize((int(im.width * k), int(im.height * k)))
        T.paste(im, (c * CW + (CW - im.width) // 2, r * CHh + CHh - 5 - im.height), im)
T.save(sys.argv[1], quality=88)
