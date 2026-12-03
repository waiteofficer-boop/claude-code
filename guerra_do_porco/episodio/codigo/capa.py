from PIL import Image, ImageDraw, ImageFont, ImageFilter
import plano1 as P1
base = Image.open('saida_plano1/q/0074.jpg').convert('RGB')          # desenho 37: o olhão (take do PORCO)
im = base.copy()
d = ImageDraw.Draw(im)
def big(txt, y, size, fill, rot=0, x=540):
    f = ImageFont.truetype(P1.FT, size)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.text((x, y), txt, font=f, fill=fill, stroke_width=int(size * 0.12), stroke_fill=(25, 18, 15), anchor='mm')
    L = L.rotate(rot, center=(x, y), resample=Image.BICUBIC)
    im.paste(L, (0, 0), L)
# faixa de cima
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
do.rectangle((0, 1180, 1080, 1920), fill=(20, 14, 12, 150))
im.paste(ov, (0, 0), ov)
big('QUASE', 1290, 120, (255, 255, 255), 3)
big('GUERRA', 1450, 210, (255, 214, 40), 3)
big('POR UM PORCO', 1640, 120, (255, 255, 255), -2)
# selo com o porco tonto
pig = Image.open('saida_plano7b/q/0030.jpg').convert('RGB').crop((80, 600, 1000, 1520)).resize((360, 360))
m = Image.new('L', (360, 360), 0); ImageDraw.Draw(m).ellipse((0, 0, 359, 359), fill=255)
d = ImageDraw.Draw(im)
d.ellipse((690, 760, 1070, 1140), fill=(25, 18, 15)); im.paste(pig, (700, 770), m)
d.ellipse((700, 770, 1060, 1130), outline=(255, 214, 40), width=10)
big('1859', 1110, 100, (230, 60, 50), 6, x=190)
im.save('entrega/CAPA_A_GUERRA_DO_PORCO.jpg', quality=93)
print(im.size)
