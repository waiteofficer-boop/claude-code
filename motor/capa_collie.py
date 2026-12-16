"""Capa do COLLIE: o menino acordando com o collie do lado (clímax), sem carimbo, título longe dos rostos."""
import os
from PIL import Image, ImageDraw, ImageFont
import plano1 as P1
f = sorted(os.listdir('saida_c12/q'))[105]
im = Image.open('saida_c12/q/' + f).convert('RGB')
def big(txt, y, size, fill, rot=0, x=540):
    F = ImageFont.truetype(P1.FT, size)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.text((x, y), txt, font=F, fill=fill, stroke_width=int(size * 0.12), stroke_fill=(25, 18, 15), anchor='mm')
    L = L.rotate(rot, center=(x, y), resample=Image.BICUBIC); im.paste(L, (0, 0), L)
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
do.rectangle((0, 1290, 1080, 1920), fill=(20, 14, 12, 120)); im.paste(ov, (0, 0), ov)
big('SUMIU POR', 1380, 92, (255, 255, 255), -2)
big('3 NOITES', 1530, 190, (255, 214, 40), -3)
big('e um cachorro DESOBEDECEU', 1700, 62, (255, 255, 255), 0)
big('ESCÓCIA, 1923 · HISTÓRIA REAL', 1840, 46, (255, 214, 40), 0)
os.makedirs('entrega_collie', exist_ok=True)
im.save('entrega_collie/CAPA_O_COLLIE.jpg', quality=93); print(f, im.size)
