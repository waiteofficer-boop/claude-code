import subprocess, os
from PIL import Image, ImageDraw, ImageFont
import plano1 as P1
# 1 quadro por plano (do vídeo final, com legenda), no momento mais forte de cada plano
SH = [('1', 3.10, 'take do PORCO'), ('2', 5.0, 'mirante + mapa'), ('3', 12.4, 'porco cava'), ('4', 15.6, 'PÁ!'), ('5', 20.75, 'Griffin furioso'),
      ('6a', 22.5, '461 soldados'), ('6b', 31.6, '+2.000 homens'), ('7a', 35.6, 'NENHUM'), ('7b', 37.7, 'a única vítima'), ('8a', 42.2, '1860 -> 1872'),
      ('8b', 46.6, 'Guilherme I'), ('9', 48.8, 'TUM! (EUA)'), ('10', 55.9, 'Kaiser Wil-HAM'), ('11', 59.9, 'EUA ou Inglaterra?')]
W, H = 270, 480
out = Image.new('RGB', (W * 7, (H + 40) * 2), (246, 240, 228)); d = ImageDraw.Draw(out)
f = ImageFont.truetype(P1.FT, 17)
for i, (n, t, txt) in enumerate(SH):
    p = '/tmp/_c%02d.jpg' % i
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.3f' % t, '-i', 'entrega/A_GUERRA_DO_PORCO.mp4', '-frames:v', '1', p], check=True)
    im = Image.open(p).resize((W, H))
    x, y = (i % 7) * W, (i // 7) * (H + 40)
    out.paste(im, (x, y))
    d.text((x + 8, y + H + 2), 'plano %s · %.1f s' % (n, t), fill=(30, 20, 15), font=f); d.text((x + 8, y + H + 20), txt, fill=(150, 30, 30), font=f)
out.save('entrega/tira_contato_1_por_plano.jpg', quality=90)
print(out.size)
