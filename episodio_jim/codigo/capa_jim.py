"""Capa do STATION JIM: o Jim empalhado na vitrine (olho de vidro brilhando) + o Elad do lado de fora com o OLHÃO, sem tapar o rosto do Jim.
Texto no topo: MORREU EM 1896… E AINDA TRABALHA."""
import os, sys
sys.path[:0] = ['.', 'kit']
import jm_base as B, plano_gen as PGN, sif, personagem as PG, render_rapido as RR
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import plano1 as P1
im = Image.open('saida_j01/q/0003.jpg').convert('RGB')
# o Elad de susto (olhão), do lado de fora do vidro, embaixo à esquerda
rr = RR.Renderer('cache_capa', 'synfig_tmp')
e = B.elad_base(th=-30.0, hth=-14.0, expr='shock', brow_up=1.0, arm_fk={'R': (-150.0, 30.0), 'L': (4.0, 12.0)}, hand_shape={'R': 'open', 'L': 'lado'})
e['feet'] = dict(R=(480.0, PGN.G), L=(590.0, PGN.G)); e['mouth'] = 'BIG'; e['jaw'] = 0.8
P = PGN.CT.take_pose(0, e); P['style'] = 'elad'
lay, lim = PG.draw(dict(P), 3)
_p = rr.render(sif.canvas(lay)); rr.finish(); el = Image.open(_p).convert('RGBA')
bb = el.getbbox(); el = el.crop(bb); k = 1000 / el.height; el = el.resize((int(el.width * k), 1000))
sh = Image.new('RGBA', el.size, (0, 0, 0, 0)); sh.putalpha(el.getchannel('A').point(lambda v: int(v * 0.45))); sh = sh.filter(ImageFilter.GaussianBlur(10))
im.paste((0, 0, 0), (-30 + 14, 960 + 14), sh); im.paste(el, (-30, 960), el)
# brilho no olho de vidro do Jim
d = ImageDraw.Draw(im, 'RGBA')
for (x, y) in ((482, 590), (642, 590)):
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 255, 255, 230))
    d.line((x - 34, y, x + 34, y), fill=(255, 255, 255, 160), width=4); d.line((x, y - 34, x, y + 34), fill=(255, 255, 255, 160), width=4)
def big(txt, y, size, fill, rot=0, x=540):
    F = ImageFont.truetype(P1.FT, size)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.text((x, y), txt, font=F, fill=fill, stroke_width=int(size * 0.12), stroke_fill=(25, 18, 15), anchor='mm')
    L = L.rotate(rot, center=(x, y), resample=Image.BICUBIC); im.paste(L, (0, 0), L)
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
do.rectangle((0, 0, 1080, 400), fill=(20, 14, 12, 150)); im.paste(ov, (0, 0), ov)
big('MORREU EM 1896...', 130, 84, (255, 255, 255), -2)
big('E AINDA TRABALHA', 270, 92, (255, 214, 40), -2)
os.makedirs('entrega_jim', exist_ok=True)
im.save('entrega_jim/CAPA_O_JIM.jpg', quality=93); print(im.size)
