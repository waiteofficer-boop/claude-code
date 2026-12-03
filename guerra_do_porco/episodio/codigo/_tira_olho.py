import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
d = sorted(glob.glob('saida_plano1*'))[0] if len(sys.argv) < 2 else sys.argv[1]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
NOTE = {36: 'PORCO: sai esticado (smear)', 37: 'pico: aro vazio + talo', 38: 'balança', 39: 'balança', 40: 'balança', 41: 'volta esticado', 42: 'encaixa: ACHATA', 43: 'quique', 44: 'assenta'}
ds = list(range(int(sys.argv[2]) if len(sys.argv) > 2 else 36, (int(sys.argv[3]) if len(sys.argv) > 3 else 46)))
W, Hc = 420, 428
out = Image.new('RGB', (W * len(ds), Hc + 60), (246, 240, 228))
for i, dd in enumerate(ds):
    im = Image.open(os.path.join(d, 'q', '%04d.jpg' % (2 * dd)))
    crop = im.crop((0, 0, 1080, 1100)).resize((W, int(W * 1100 / 1080)))       # rosto/tronco
    out.paste(crop, (i * W, 0))
    dr = ImageDraw.Draw(out)
    dr.text((i * W + 10, Hc + 4), 'desenho %d' % dd, fill='black', font=F)
    dr.text((i * W + 10, Hc + 32), NOTE.get(dd, ''), fill=(150, 30, 30), font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20))
out.save('pagina/tira_olho_36_42.jpg', quality=90)
print(out.size)
