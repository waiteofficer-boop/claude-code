from PIL import Image, ImageDraw, ImageFont
import plano1 as P1
import os
q = sorted(os.listdir('saida_j05/q'))[90]
im = Image.open('saida_j05/q/' + q).convert('RGB')
def big(txt, y, size, fill, rot=0, x=540):
    f = ImageFont.truetype(P1.FT, size)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.text((x, y), txt, font=f, fill=fill, stroke_width=int(size * 0.12), stroke_fill=(25, 18, 15), anchor='mm')
    L = L.rotate(rot, center=(x, y), resample=Image.BICUBIC)
    im.paste(L, (0, 0), L)
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
do.rectangle((0, 0, 1080, 125), fill=(20, 14, 12, 170)); do.rectangle((0, 1790, 1080, 1920), fill=(20, 14, 12, 160))
im.paste(ov, (0, 0), ov)
big('13', 820, 300, (255, 214, 40), -6, x=815)
big('ANOS', 1010, 140, (255, 255, 255), -6, x=815)
big('ESSE CACHORRO PAGOU UM CURATIVO', 46, 44, (255, 255, 255), 0)
big('POR...', 100, 44, (255, 255, 255), 0)
big('LONDRES, 1900 · HISTÓRIA REAL', 1855, 54, (255, 214, 40), 0)
im.save('entrega_jack/CAPA_O_CACHORRO_JACK.jpg', quality=93)
print(im.size, q)
