import sys, os; sys.path[:0] = ['.', 'kit']
src = open('folha_jim2.py').read().split('ROWS = []')[0]
G = {}; exec(compile(src, 'folha_head', 'exec'), G)
from PIL import Image, ImageDraw
A = dict(rabo=0.25, feliz=0.2); F = dict(filhote=1, triste=0.6)
cao = [('Jim de frente', dict(A, th=5)), ('Jim de costas', dict(A, th=172)), ('Jim sentado de frente', dict(th=4, pose='sentado')),
       ('filhote de frente', dict(F, th=5)), ('filhote 3/4', dict(F, th=40, pose='sentado'))]
gen = [('cavalheiro de cartola', ('cartola', 30)), ('guarda de frente', ('guarda', 5)), ('guarda 3/4', ('guarda', 40)), ('guarda perfil', ('guarda', 90))]
rc = [(l, G['cao'](p), 'cao') for l, p in cao] + [(l, G['gente'](*x), 'gente') for l, x in gen]
G['rr'].finish()
BG = (244, 237, 222); CW, CH = 360, 470
W = Image.new('RGB', (CW * 5, 110 + 2 * (CH + 40)), BG); d = ImageDraw.Draw(W)
d.text((24, 26), 'STATION JIM · PROVA 4 · recortes corrigidos', fill=(60, 30, 20), font=G['F1'])
for i, (lab, j, tipo) in enumerate(rc):
    im = Image.open(j).convert('RGBA'); t = Image.new('RGBA', im.size, BG + (255,)); t.alpha_composite(im)
    if tipo == 'gente':
        cr = t.convert('RGB').crop((190, 300, 890, 1700))
    else:
        x0, y0, x1, y1 = im.split()[3].getbbox(); cr = t.convert('RGB').crop((x0 - 20, y0 - 20, x1 + 20, y1 + 20))
    k_ = min((CW - 16) / cr.width, (CH - 34) / cr.height); cr = cr.resize((int(cr.width * k_), int(cr.height * k_)))
    x, y = (i % 5) * CW, 110 + (i // 5) * (CH + 40)
    W.paste(cr, (x + (CW - cr.width) // 2, y + (CH - 34 - cr.height))); d.text((x + 14, y + CH - 28), lab, fill=(120, 90, 60), font=G['F3'])
W.save(sys.argv[1], quality=92)
