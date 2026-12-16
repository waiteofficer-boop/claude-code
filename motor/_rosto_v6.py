import sys, os; sys.path[:0] = ['.', 'kit']
import jk_base as B
import plano_gen as PGN
import elad_v6
import pose_v3, sif, personagem as PG, render_rapido as RR
from PIL import Image
rr = RR.Renderer('cache_rosto_v6', 'synfig_tmp')
def P0(th, **k):
    P = pose_v3.stand('elad', th); P.update(k); return P
PS = [P0(20.0, hth=15.0, expr='happy', mouth='A', look=(0.4, 0.0)), P0(0.0), P0(20.0, expr='shock', mouth='O', jaw=0.5)]
js = [rr.render(sif.canvas([sif.group(PG.draw(dict(p), 5)[0], dx_px=540.0)])) for p in PS]
rr.finish()
ims = []
for j in js:
    ch = PGN.recorte(Image.open(j).convert('RGBA')); t = Image.new('RGBA', ch.size, (244, 237, 222, 255)); t.alpha_composite(ch)
    ims.append(t.convert('RGB').crop((240, 700, 840, 1300)).resize((420, 420)))
ref = Image.open('/home/user/claude-code/proximo_episodio/referencias/elad_referencia_oficial.jpg').convert('RGB').crop((20, 230, 520, 730)).resize((420, 420))
W = Image.new('RGB', (420 * 4, 420)); W.paste(ref, (0, 0)); [W.paste(x, (420 * (i + 1), 0)) for i, x in enumerate(ims)]
W.save(sys.argv[1])
