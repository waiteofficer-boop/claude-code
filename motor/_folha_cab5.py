"""Folha de cabeça v5: ATUAL x NOVA x NOVA + CONSTRUÇÃO (círculo do crânio, mandíbula pendurada, olhos, pescoço)."""
import sys, json, math
from PIL import Image, ImageDraw, ImageFont
st, out = sys.argv[1], sys.argv[2]
SC = '/tmp/claude-0/-home-user-claude-code/3d865eaf-feb9-552a-a681-ae07a4af3f43/scratchpad/'
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f1, f2, f3 = ImageFont.truetype(FT, 28), ImageFont.truetype(FT, 22), ImageFont.truetype(FT, 17)
v3, v5 = Image.open(SC + 'cab_%s_v3.png' % st).convert('RGB'), Image.open(SC + 'cab_%s_v5.png' % st).convert('RGB')
G = json.load(open(SC + 'cab_%s_v5.png.json' % st))
W = v5.width; TH = v5.height
sheet = Image.new('RGB', (W + 40, 3 * (TH + 50) + 130), 'white'); d = ImageDraw.Draw(sheet)
d.text((20, 18), '%s - CABECA v5: cranio = CIRCULO, mandibula pendurada embaixo (Loomis)' % st.upper(), fill='black', font=f1)
VN = ['frente', '3/4', 'perfil', 'costas']
BL, BL2 = (30, 110, 230), (120, 160, 235)
cons = v5.copy(); dc = ImageDraw.Draw(cons)
for i, g in enumerate(G):
    hx, hy = g['head']; R = g['R']; geo = g['geo']; HD = geo['HD']
    k = 400.0 / (4 * R); ox, oy = i * 400 - (hx - 2.0 * R) * k, -(hy - 2.1 * R) * k
    T = lambda p: (ox + p[0] * k, oy + p[1] * k)
    dc.ellipse(T((hx - R, hy - R)) + T((hx + R, hy + R)), outline=BL, width=3)            # crânio: círculo de compasso
    dc.line([T((hx - 0.08 * R, hy)), T((hx + 0.08 * R, hy))], fill=BL, width=2)
    dc.line([T((hx, hy - 0.08 * R)), T((hx, hy + 0.08 * R))], fill=BL, width=2)
    dc.line([T((hx, hy)), T((hx + R * math.cos(-0.6), hy + R * math.sin(-0.6)))], fill=BL, width=2)   # raio (compasso)
    jaw = [p for p in geo['jaw'] if p[1] >= hy - 1e-6]
    jaw.sort(key=lambda p: math.atan2(p[1] - hy, p[0] - hx))
    dc.line([T(p) for p in jaw], fill=BL, width=3)                                          # mandíbula pendurada
    if len(geo['cen']) > 2 and i < 3:
        dc.line([T(p) for p in geo['cen']], fill=BL, width=2)
    ey = geo['eyeline']
    dc.line([T((hx - 1.25 * R, ey)), T((hx + 1.25 * R, ey))], fill=BL, width=2)
    for yy in (geo['top'], geo['chin']):
        dc.line([T((hx - 1.25 * R, yy)), T((hx + 1.25 * R, yy))], fill=BL2, width=1)
    w = HD['sx'] * R / 3.0
    bx, by = hx - geo['fdx'], hy + (0.68 + geo['neck']) * R
    tx, ty = hx, hy + 0.80 * R
    for s_ in (-1, 1):
        dc.line([T((bx + s_ * w, by)), T((tx + s_ * w, ty))], fill=BL2, width=2)
    dc.text(T((hx - 1.9 * R, hy + 1.45 * R)), 'L/A = %.2f' % geo['wh'], fill=BL, font=f3)
    if i == 0:
        dc.text(T((hx + 0.62 * R, hy - 0.98 * R)), 'circulo R', fill=BL, font=f3)
        dc.text(T((hx + 1.02 * R, ey - 0.22 * R)), 'olhos', fill=BL, font=f3)
        dc.text(T((hx - 1.98 * R, hy + 0.80 * R)), 'mandibula', fill=BL, font=f3)
rows = [('ATUAL', v3), ('NOVA', v5), ('NOVA + CONSTRUCAO', cons)]
for r, (lab, im) in enumerate(rows):
    y = 64 + r * (TH + 50)
    d.text((20, y), lab, fill='black', font=f2)
    sheet.paste(im, (20, y + 34))
    for j, vn in enumerate(VN):
        d.text((20 + j * 400 + 300, y), vn, fill=(90, 90, 90), font=f3)
d.text((20, sheet.height - 52), 'Ref.: Loomis, "Drawing the Head and Hands" (cabeca a partir da bola); Preston Blair, "Cartoon Animation" cap. 1.', fill=(60, 60, 60), font=f3)
sheet.save(out, quality=90)
