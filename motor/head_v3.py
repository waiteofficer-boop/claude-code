import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style as ES2, corpo_v3, cabelo_v3, perfil_v3, pose_v3
import sif, personagem as PG, animacao as A, render_rapido as RR
from PIL import Image
rr = RR.Renderer(os.path.join(H, 'cache_v3'), os.path.join(H, 'synfig_tmp'))
CH = sys.argv[2].split(','); VI = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else [0, 35, 90, 180]
ps = {}
for st in CH:
    for th in VI:
        lay, _ = PG.draw(pose_v3.stand(st, th), 11)
        ps[(st, th)] = rr.render(sif.canvas([sif.group(lay, dx_px=540.0)]), nome='h_%s_%d' % (st, th))
rr.finish()
CW = 330
T = Image.new('RGB', (CW * len(VI), CW * len(CH)), (243, 238, 228))
for r, st in enumerate(CH):
    for c, th in enumerate(VI):
        im = Image.open(ps[(st, th)]).convert('RGBA'); bb = im.getbbox()
        im = im.crop((bb[0], bb[1], bb[2], bb[1] + int(0.50 * (bb[3] - bb[1]))))
        k = min((CW - 10) / im.width, (CW - 10) / im.height); im = im.resize((int(im.width * k), int(im.height * k)))
        T.paste(im, (c * CW + (CW - im.width) // 2, r * CW + (CW - im.height) // 2), im)
T.save(sys.argv[1], quality=88)
