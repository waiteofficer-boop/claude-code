"""Tira do braço subindo (plano 1), quadro a quadro, com o eixo do ombro em azul."""
import sys, os, math
H = os.getcwd(); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import plano1 as M, personagem as PG
from PIL import Image, ImageDraw, ImageFont
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f1, f2, f3 = ImageFont.truetype(F, 28), ImageFont.truetype(F, 20), ImageFont.truetype(FR, 17)
def safe_crop(im, box):
    out = Image.new('RGB', (box[2] - box[0], box[3] - box[1]), (246, 240, 228))
    out.paste(im.crop((max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))), (max(0, -box[0]), max(0, -box[1])))
    return out


ROWS = [list(range(20, 28)), list(range(35, 41))]
CW, CH = 300, 380
T = Image.new('RGB', (8 * (CW + 10) + 10, 120 + len(ROWS) * (CH + 90)), 'white'); d = ImageDraw.Draw(T)
d.text((12, 14), 'PLANO 1 - braco subindo quadro a quadro (1 quadrinho = 1 desenho). Azul: eixo dos ombros; laranja: ombro -> cotovelo -> mao.', fill='black', font=f2)
d.text((12, 44), 'O braco gira na lateral do tronco; acima de 90 graus o ombro inteiro sobe e inclina. Braco de cima = antebraco em todos os desenhos.', fill=(60, 60, 60), font=f3)
d.text((12, 68), 'Manga presa ao braco (sobe e mostra mais pele), dobras na axila, contorno continuo tronco-ombro-manga.', fill=(60, 60, 60), font=f3)
for r, ns in enumerate(ROWS):
    for i, n in enumerate(ns):
        nm, P = M.drawing((n - 1) / 12.0); P['style'] = 'elad'
        _, lim = PG.draw(dict(P), 1)
        f = 2 * (n - 1)
        sR, sL = M.to_screen(f, lim['R']['sh']), M.to_screen(f, lim['L']['sh'])
        el, hd = M.to_screen(f, lim['R']['el']), M.to_screen(f, lim['R']['hand'])
        L1 = math.dist(lim['R']['sh'], lim['R']['el']); L2 = math.dist(lim['R']['el'], lim['R']['hand'])
        _, z = M.placement(f)
        rad = 3.0 * PG.L_ARM[0] * z
        cx, cy = (sR[0] + sL[0]) / 2, (sR[1] + sL[1]) / 2 - 0.25 * rad
        im = Image.open(os.path.join(M.OUT, 'q', '%04d.jpg' % f)).convert('RGB')
        box = (int(cx - rad * 0.62), int(cy - rad * 0.78), int(cx + rad * 0.62), int(cy + rad * 0.78))
        c = safe_crop(im, box); sc = CW / c.size[0]; c = c.resize((CW, int(c.size[1] * sc)))
        dc = ImageDraw.Draw(c)
        P2 = lambda p: ((p[0] - box[0]) * sc, (p[1] - box[1]) * sc)
        a, b = P2(sR), P2(sL)
        dx, dy = b[0] - a[0], b[1] - a[1]
        dc.line([(a[0] - 0.4 * dx, a[1] - 0.4 * dy), (b[0] + 0.4 * dx, b[1] + 0.4 * dy)], fill=(20, 90, 255), width=3)
        for p in (a, b): dc.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), outline=(20, 90, 255), width=3)
        dc.line([a, P2(el), P2(hd)], fill=(255, 120, 0), width=2)
        tilt = math.degrees(math.atan2(-(sL[1] - sR[1]), sL[0] - sR[0]))
        x, y = 10 + i * (CW + 10), 100 + r * (CH + 90)
        T.paste(c.crop((0, 0, CW, CH)), (x, y))
        d.text((x + 4, y + CH + 4), 'desenho %d  %.2f s' % (n, (n - 1) / 12.0), fill='black', font=f2)
        d.text((x + 4, y + CH + 30), 'braco %.0f / antebraco %.0f px' % (L1, L2), fill=(70, 70, 70), font=f3)
        d.text((x + 4, y + CH + 52), 'ombro inclina %+.0f graus' % (-tilt), fill=(20, 90, 255), font=f3)
out = os.path.join('entrega', 'tira_braco_ombro_v23.jpg')
T.save(out, quality=90); print(out)
