"""Folha de poses-chave (com o princípio e o segundo) + tira do braço quadro a quadro, a partir do plano já renderizado.
uso: python3 _folha_atua.py plano1"""
import sys, os, math, json, importlib
H = os.getcwd(); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
NOME = sys.argv[1]
M = importlib.import_module(NOME)
import personagem as PG
from PIL import Image, ImageDraw, ImageFont
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f1, f2, f3 = ImageFont.truetype(F, 30), ImageFont.truetype(F, 21), ImageFont.truetype(FR, 19)
OUT = M.OUT
T0 = getattr(M, 'T0', 0.0)
KD = M.KEYSHEET

def safe_crop(im, box):
    """recorte que passa da borda do quadro: preenche com cor de papel (nada de faixa preta)"""
    from PIL import Image as _I
    out = _I.new(im.mode, (box[2] - box[0], box[3] - box[1]), (246, 240, 228) if im.mode == 'RGB' else (246, 240, 228, 255))
    out.paste(im.crop((max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))), (max(0, -box[0]), max(0, -box[1])))
    return out

def frame(n): return os.path.join(OUT, 'q', '%04d.jpg' % (2 * n))
def lim_of(n):
    nm, P = M.drawing(n / 12.0); P['style'] = 'elad'
    _, lim = PG.draw(dict(P), 1)
    return P, lim
# ---- 1) poses-chave
TW, TH = 400, 560
cols = 4; rows = math.ceil(len(KD) / cols)
S = Image.new('RGB', (cols * (TW + 12) + 12, rows * (TH + 120) + 90), 'white'); d = ImageDraw.Draw(S)
d.text((16, 20), '%s - POSES-CHAVE (12 desenhos/s). Em cada uma: o desenho, o segundo e o principio da animacao.' % NOME.upper(), fill='black', font=f1)
for i, (n, lab, pr) in enumerate(KD):
    P, lim = lim_of(n)
    im = Image.open(frame(n)).convert('RGB')
    hx, hy = M.to_screen(2 * n, lim['head'])
    _, z = M.placement(2 * n)
    w = 3.4 * PG.R * z * getattr(M, 'SHEET_W', 1.6); h = w * TH / TW
    c = safe_crop(im, (int(hx - w / 2), int(hy - 0.22 * h), int(hx + w / 2), int(hy + 0.78 * h))).resize((TW, TH))
    x, y = 12 + (i % cols) * (TW + 12), 80 + (i // cols) * (TH + 120)
    S.paste(c, (x, y))
    d.rectangle((x, y + TH, x + TW, y + TH + 112), fill=(250, 244, 226))
    d.text((x + 8, y + TH + 6), 'desenho %d  ·  %.2f s' % (n + 1, n / 12.0 + T0), fill='black', font=f2)
    d.text((x + 8, y + TH + 36), lab, fill=(40, 30, 25), font=f3)
    d.text((x + 8, y + TH + 64), pr, fill=(200, 40, 60), font=f2)
S.save(os.path.join(OUT, 'folha_poses_chave.jpg'), quality=88)
# ---- 2) tira do braço quadro a quadro
a0, a1 = M.ARMSTRIP
ns = list(range(a0, a1 + 1))
CW, CH = 260, 300; per = 8
T = Image.new('RGB', (per * (CW + 8) + 8, math.ceil(len(ns) / per) * (CH + 70) + 80), 'white'); d = ImageDraw.Draw(T)
lens = []
for i, n in enumerate(ns):
    P, lim = lim_of(n)
    k = M.ARMKEY
    sh, el, hd = (M.to_screen(2 * n, lim[k][j]) for j in ('sh', 'el', 'hand'))
    L1 = math.dist(lim[k]['sh'], lim[k]['el']); L2 = math.dist(lim[k]['el'], lim[k]['hand']); lens.append((L1, L2))
    _, z = M.placement(2 * n)
    r = 2.6 * PG.L_ARM[0] * z
    im = Image.open(frame(n)).convert('RGB')
    cx, cy = sh[0], sh[1] + 0.15 * r
    c = safe_crop(im, (int(cx - r / 2), int(cy - r * 0.6), int(cx + r / 2), int(cy + r * 0.6)))
    sc = CW / c.size[0]; c = c.resize((CW, int(c.size[1] * sc)))
    dc = ImageDraw.Draw(c)
    pts = [((p[0] - (cx - r / 2)) * sc, (p[1] - (cy - r * 0.6)) * sc) for p in (sh, el, hd)]
    dc.line(pts, fill=(255, 0, 80), width=2)
    for p in pts: dc.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), outline=(255, 0, 80), width=2)
    x, y = 8 + (i % per) * (CW + 8), 70 + (i // per) * (CH + 70)
    T.paste(c.crop((0, 0, CW, CH)), (x, y))
    tag = 'SMEAR' if (P.get('smear_k') or P.get('smear_arms')) else ''
    d.text((x + 4, y + CH + 4), 'des.%d %.2fs %s' % (n + 1, n / 12.0 + T0, tag), fill='black', font=f3)
    d.text((x + 4, y + CH + 28), 'braco %.0f + %.0f px' % (L1, L2), fill=(90, 90, 90), font=f3)
dv = max(max(abs(a - lens[0][0]), abs(b - lens[0][1])) for a, b in lens)
d.text((10, 18), '%s - braco %s quadro a quadro (cada quadrinho = 1 desenho, 2 quadros de 24). Comprimento fixo: variacao maxima %.2f px' % (NOME.upper(), 'da frente', dv), fill='black', font=f2)
T.save(os.path.join(OUT, 'tira_braco.jpg'), quality=88)
print('braco: variacao max', dv)
