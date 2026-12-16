import sys; sys.path[:0] = ['.', 'kit']
import plano_gen as PGN, jk_base as B, comp_teste as CT, sif, render_rapido as RR
import personagem as PG
from PIL import Image
rr = RR.Renderer('cache_teste', 'synfig_tmp')
outs = []
for th, ex in ((20.0, dict(expr='happy')), (60.0, dict(expr='shock', pop=0.9, arm_fk={'R': (-60.0, -35.0), 'L': (60.0, 35.0)}, hand_shape={'R': 'open', 'L': 'open'})),
               (-40.0, dict(expr='neutral', arm_fk={'R': (-150.0, 30.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'}))):
    e = B.elad_base(th=th, hth=th * 0.8, **ex); e.setdefault('feet', dict(R=(480.0, PGN.G), L=(590.0, PGN.G)))
    P = CT.take_pose(0, e); P['style'] = 'elad'
    lay, lim = PG.draw(P, 3)
    outs.append(rr.render(sif.canvas([sif.group(lay)]), nome='t'))
print(rr.finish())
S = Image.new('RGB', (3 * 540, 960), (240, 232, 214))
for i, p in enumerate(outs):
    im = Image.open(p).convert('RGBA').resize((540, 960)); S.paste(im, (i * 540, 0), im)
S.save('_rev/teste_elad.jpg')
