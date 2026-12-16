"""Turnaround (frente, 3/4, perfil, costas) do elenco. Uso: python3 turn_v3.py v3|v2 saida.jpg"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style as ES2
if sys.argv[1] == 'v3':
    import corpo_v3
    try:
        import cabelo_v3
    except ImportError:
        pass
import sif, personagem as PG, animacao as A, render_rapido as RR
from PIL import Image, ImageDraw, ImageFont
rr = RR.Renderer(os.path.join(H, 'cache_' + sys.argv[1]), os.path.join(H, 'synfig_tmp'))
CH = sys.argv[3].split(',') if len(sys.argv) > 3 else ['elad', 'cutlar', 'griffin', 'pickett', 'hornby', 'kaiser']
VI = [0, 35, 90, 180]
ps = {}
for st in CH:
    for th in VI:
        h, f = A.idle_targets(th, 0.0)
        lay, _ = PG.draw(dict(th=th, hth=th, G=A.G, hip=A.HIP0, hands=h, feet=f, x=0.0, style=st, expr='neutral', boil=1.5), 11)
        ps[(st, th)] = rr.render(sif.canvas([sif.group(lay, dx_px=540.0)]), nome='%s_%d' % (st, th))
rr.finish()
CW, CHh = 300, 520
T = Image.new('RGB', (CW * 4 + 20, CHh * len(CH) + 20), (243, 238, 228))
for r, st in enumerate(CH):
    for c, th in enumerate(VI):
        im = Image.open(ps[(st, th)]).convert('RGBA')
        im = im.crop((540 - 330, 700, 540 + 330, 1920 - 300)) if False else im
        bb = im.getbbox(); im = im.crop(bb)
        k = min((CW - 10) / im.width, (CHh - 10) / im.height, 0.5); im = im.resize((int(im.width * k), int(im.height * k)))
        T.paste(im, (10 + c * CW + (CW - im.width) // 2, 10 + r * CHh + CHh - 10 - im.height), im)
T.save(sys.argv[2], quality=90)
