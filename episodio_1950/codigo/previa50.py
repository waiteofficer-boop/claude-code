"""prévia: renderiza 3 quadros de cada plano (começo, meio, fim) e monta uma folha"""
import sys, os; sys.path[:0] = ['.', 'kit']
import bc_planos as C, plano_gen as PGN, render_rapido as RR
from PIL import Image, ImageDraw
so = sys.argv[1:] or C.ORDEM
tiles = []
for k in so:
    sh = C.SH[k]; sh.bg()
    rr = RR.Renderer(os.path.join(PGN.H, 'cache_' + sh.nome), os.path.join(PGN.H, 'synfig_tmp'))
    fs = sorted(set([0, sh.N // 3, 2 * sh.N // 3, sh.N - 1]))
    Q = []
    for f in fs:
        lay, info = sh.layers_at(f); info['png'] = rr.render(PGN.sif.canvas(lay), nome='%s_%03d' % (sh.nome, f)); Q.append(info)
    rr.finish(); sh.Q = Q; sh.compose()
    for q in Q:
        im = Image.open(q['jpg']).resize((270, 480)); ImageDraw.Draw(im).text((8, 8), '%s %.2f' % (k, sh.t0 + q['f'] / 24), fill=(255, 0, 0)); tiles.append(im)
    print(k, 'ok', flush=True)
cols = 8; rows = (len(tiles) + cols - 1) // cols
o = Image.new('RGB', (cols * 270, rows * 480))
for i, t in enumerate(tiles): o.paste(t, ((i % cols) * 270, (i // cols) * 480))
o.save('_rev/previa50_%s.jpg' % ('_'.join(so) if sys.argv[1:] else 'todos'), quality=85)
