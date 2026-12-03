"""Folha de corpo: ATUAL | CONSTRUÇÃO (azul, por baixo do desenho novo clareado) | FINAL, 4 vistas."""
import sys, json, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
st, out = sys.argv[1], sys.argv[2]
SC = '/tmp/claude-0/-home-user-claude-code/3d865eaf-feb9-552a-a681-ae07a4af3f43/scratchpad/'
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f1, f2, f3, f4 = ImageFont.truetype(FT, 28), ImageFont.truetype(FT, 21), ImageFont.truetype(FT, 15), ImageFont.truetype(FR, 15)
v3 = Image.open(SC + 'corpo_%s_v3.png' % st).convert('RGB')
v5 = Image.open(SC + 'corpo_%s_v5.png' % st).convert('RGB')
G = json.load(open(SC + 'corpo_%s_v5.png.json' % st))
G3 = json.load(open(SC + 'corpo_%s_v3.png.json' % st))
W, Hh = 330, 640
BL, BL2, RD = (25, 100, 225), (110, 155, 235), (215, 60, 60)
cons = Image.blend(v5, Image.new('RGB', v5.size, (246, 241, 230)), 0.62)
dc = ImageDraw.Draw(cons)


def heads(g):
    hh = (g['HD']['sy_top'] + g['HD']['sy_bot']) * g['R']
    return (g['G'] - (g['head'][1] - g['HD']['sy_top'] * g['R'])) / hh, hh


for i, g in enumerate(G):
    x0, y0, sc = g['crop']
    T = lambda p: (i * W + (p[0] - x0) / sc, (p[1] - y0) / sc)
    R = g['R']; hx, hy = g['head']; J = g['J']; th = g['th']
    ct, sth = math.cos(math.radians(th)), math.sin(math.radians(th))
    n, hh = heads(g)
    top = hy - R
    # régua de cabeças
    rx = i * W + 18
    for j in range(int(n) + 1):
        yy = T((0, top + j * hh))[1]
        dc.line([(rx - 6, yy), (rx + 6, yy)], fill=BL, width=2)
        if j < int(n):
            dc.text((rx + 4, yy + hh / sc / 2 - 8), str(j + 1), fill=BL, font=f3)
    dc.line([(rx, T((0, top))[1]), (rx, T((0, g['G']))[1])], fill=BL, width=2)
    # meio da altura (quadril) e chão
    ym = T((0, (top + g['G']) / 2))[1]
    dc.line([(i * W + 30, ym), (i * W + W - 10, ym)], fill=RD, width=1)
    dc.line([(i * W + 30, T((0, g['G']))[1]), (i * W + W - 10, T((0, g['G']))[1])], fill=BL2, width=1)
    # cabeça: círculo + mandíbula
    dc.ellipse(T((hx - R, hy - R)) + T((hx + R, hy + R)), outline=BL, width=2)
    dc.arc(T((hx - R, hy - g['HD']['sy_bot'] * R)) + T((hx + R, hy + g['HD']['sy_bot'] * R)), 0, 180, fill=BL, width=2)
    sh = [J['R']['sh'], J['L']['sh']]; hp = [J['R']['hp'], J['L']['hp']]
    shc = ((sh[0][0] + sh[1][0]) / 2, (sh[0][1] + sh[1][1]) / 2); hpc = ((hp[0][0] + hp[1][0]) / 2, (hp[0][1] + hp[1][1]) / 2)
    # pescoço
    nk = (hx, hy + 0.85 * R)
    dc.line([T(nk), T((shc[0], shc[1] - 0.05 * R))], fill=BL2, width=4)
    # caixa do peito e caixa da pélvis (de perfil viram cunhas; de 3/4 encurtam)
    hw_sh = max(abs(sh[0][0] - sh[1][0]) / 2, 0.42 * R) + 0.10 * R
    hw_hp = max(abs(hp[0][0] - hp[1][0]) / 2, 0.40 * R) + 0.32 * R
    tor = hpc[1] - shc[1]
    fs = 1 if sth >= 0 else -1
    lean = 0.10 * R * abs(sth) * fs
    def box(c, hw, y_a, y_b, dx_top, dx_bot, w_bot):
        pts = [(c[0] - hw + dx_top, y_a), (c[0] + hw + dx_top, y_a), (c[0] + hw * w_bot + dx_bot, y_b), (c[0] - hw * w_bot + dx_bot, y_b)]
        dc.polygon([T(p) for p in pts], outline=BL, width=2)
        return pts
    box(shc, hw_sh, shc[1] - 0.05 * R, shc[1] + 0.62 * tor, lean, lean * 0.5, 0.82)
    box(hpc, hw_hp * (0.55 + 0.45 * abs(ct)), hpc[1] - 0.22 * tor, hpc[1] + 0.40 * R, -lean * 0.3, -lean * 0.6, 1.0)
    # coluna em S (de perfil e 3/4): nuca -> costas do peito -> lombar entra -> sacro sai
    if abs(sth) > 0.3:
        bk = -fs
        ctrl = [(shc[0] + bk * 0.20 * R, shc[1] - 0.15 * R), (shc[0] + bk * 0.48 * R, shc[1] + 0.35 * tor),
                (hpc[0] + bk * 0.22 * R, hpc[1] - 0.25 * tor), (hpc[0] + bk * 0.50 * R, hpc[1] + 0.05 * R)]
        sp = []
        for k in range(21):
            t = k / 20
            a, b, c, d = ctrl
            sp.append(tuple((1 - t) ** 3 * a[m] + 3 * (1 - t) ** 2 * t * b[m] + 3 * (1 - t) * t * t * c[m] + t ** 3 * d[m] for m in (0, 1)))
        dc.line([T(p) for p in sp], fill=RD, width=3)
    # eixos dos membros + juntas
    for k in 'RL':
        for chain in (('sh', 'el', 'hand'), ('hp', 'kn', 'ankle', 'foot')):
            pts = [T(J[k][c]) for c in chain]
            dc.line(pts, fill=BL, width=2)
            for c in chain[:-1]:
                x, y = T(J[k][c]); r = 4
                dc.ellipse((x - r, y - r, x + r, y + r), outline=BL, width=2)
    if i == 0:
        dc.text((i * W + 34, ym - 20), 'metade', fill=RD, font=f3)
    if i == 2:
        dc.text(T((hpc[0] - 1.6 * R, hpc[1] - 0.55 * tor)), 'coluna S', fill=RD, font=f3)
    dc.text((i * W + 34, T((0, top - 1.75 * R))[1]), '%.1f cabecas' % n, fill=BL, font=f2)
n5, _ = heads(G[0]); n3, _ = heads(G3[0])
ytop = min((g['head'][1] - 1.9 * g['R'] - g['crop'][1]) / g['crop'][2] for g in G + G3)
ytop = max(0, int(ytop) - 40)
K = 1.3
v3, cons, v5 = [im.crop((0, ytop, im.width, Hh)).resize((int(im.width * K), int((Hh - ytop) * K))) for im in (v3, cons, v5)]
W, Hh = int(W * K), int((Hh - ytop) * K)
sheet = Image.new('RGB', (4 * W + 40, 3 * (Hh + 46) + 210), 'white'); d = ImageDraw.Draw(sheet)
d.text((20, 16), '%s - CORPO: atual (%.1f cabecas) x novo (%.1f cabecas)' % (st.upper(), n3, n5), fill='black', font=f1)
rows = [('ATUAL', v3), ('CONSTRUCAO (azul)', cons), ('FINAL', v5)]
VN = ['frente', '3/4', 'perfil', 'costas']
for r, (lab, im) in enumerate(rows):
    y = 60 + r * (Hh + 46)
    d.text((20, y), lab, fill='black', font=f2)
    for j, vn in enumerate(VN):
        d.text((20 + j * W + 250, y + 4), vn, fill=(90, 90, 90), font=f3)
    sheet.paste(im, (20, y + 30))
y = 60 + 3 * (Hh + 46)
notas = ['Proporcao: %.1f cabecas (cranio+mandibula); quadril na METADE da altura (linha vermelha); braco esticado: mao no meio da coxa.' % n5,
         'Tronco: caixa do peito + caixa da pelvis, coluna em S de perfil (peito a frente, lombar entra, gluteo sai); ombro sai do alto do peito.',
         'Braco: deltoide > biceps > cotovelo fino > antebraco estufa > pulso fino. Perna: coxa > canela, joelho, panturrilha atras; sapato c/ calcanhar e bico.',
         'Roupa: manga cai do ombro e alarga na barra; dobras na axila, cotovelo, cintura, virilha e atras do joelho. Linha mais grossa embaixo/na sombra.',
         'Ref.: Preston Blair "Cartoon Animation" cap.1-2 e 4; Animation Resources 100K aula 04; Clip Studio Tips 157926 (dobras);',
         '      John K Stuff (andar, quadril); Loomis "Figure Drawing for All It\'s Worth".']
for j, t in enumerate(notas):
    d.text((20, y + j * 26), t, fill=(40, 40, 40), font=ImageFont.truetype(FR, 18))
sheet.save(out, quality=90)
print(st, round(n3, 2), round(n5, 2))
