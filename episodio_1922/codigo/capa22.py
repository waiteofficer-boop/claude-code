"""Capa do episódio 1922: Elad de olhão (susto do rádio sem fio) + título em cima, sem encostar na cabeça."""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import plano1 as P1
im = Image.open('saida_c12/q/0024.jpg').convert('RGB')
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.06)
d = ImageDraw.Draw(im)
def txt(s, y, size, fill):
    f = ImageFont.truetype(P1.FT, size)
    while d.textlength(s, font=f) > 1000: size -= 4; f = ImageFont.truetype(P1.FT, size)
    w = d.textlength(s, font=f)
    d.text(((1080 - w) / 2, y), s, font=f, fill=fill, stroke_width=max(6, size // 12), stroke_fill=(10, 10, 10))
    return f.getbbox(s)
txt('E SE VOCÊ ACORDASSE EM', 70, 92, (255, 255, 255))
txt('1922?', 175, 260, (255, 214, 40))
im.save('entrega_1922/CAPA_1922.jpg', quality=92)
