"""Folha de cabeça: 4 vistas (frente, 3/4, perfil, costas) de um personagem, cabeça e ombros.
uso: python3 _cabeca.py estilo saida.png [v4] [expr]"""
import sys, os, json
H = os.getcwd(); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style, corpo_v3, cabelo_v3, perfil_v3
V4 = 'v4' in sys.argv[3:] or 'v5' in sys.argv[3:]
if 'v6' in sys.argv[3:]:
    import cabeca_antiga, corpo_v5
if V4:
    import cabeca_v4
if 'v5' in sys.argv[3:]:
    import cabeca_v5
import sif, personagem as PG, animacao as A, render_rapido as RR
import comp_teste as CT
from PIL import Image
st, out = sys.argv[1], sys.argv[2]
extra = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
G = CT.G
VIS = [('frente', 0, 0), ('3/4', 35, 40), ('perfil', 90, 90), ('costas', 180, 180)] if 'views' not in extra else [tuple(v) for v in extra.pop('views')]
rr = RR.Renderer(os.path.join(H, 'cache_cabeca'), os.path.join(H, 'synfig_tmp'))
outs = []
for i, (nm, th, hth) in enumerate(VIS):
    h0, f0 = A.idle_targets(0, 0)
    h0 = {k: (v[0] + 540.0, v[1]) for k, v in h0.items()}; f0 = {k: (v[0] + 540.0, v[1]) for k, v in f0.items()}
    P = dict(th=float(th), hth=float(hth), G=G, hip=A.HIP0, hands=h0, feet=f0, x=540.0, style=st, expr='neutral')
    P.update(extra)
    lay, lim = PG.draw(dict(P), 300 + i)
    png = rr.render(sif.canvas([sif.group(lay, dx_px=0.0)]), nome='cab_%s_%s_%d_%d' % (st, (sys.argv[3] if len(sys.argv) > 3 else 'v3'), i, abs(hash(json.dumps(extra, sort_keys=True))) % 10000))
    import math, elad_style as ES2
    hc = lim['head']; R = PG.R; HD = dict(ES2.HEAD); hthr = math.radians(hth); yw = PG.face_yaw(hthr)
    def sc(p):
        x, y = p
        return (hc[0] + (x - hc[0]) * HD['sx'], hc[1] + (y - hc[1]) * (HD['sy_top'] if y < hc[1] else HD['sy_bot']))
    cen = [sc(PG.hpt(hc, hthr, 0.0, 0.98 - 1.96 * j / 30, 0.0)[0]) for j in range(31) if PG.hpt(hc, hthr, 0.0, 0.98 - 1.96 * j / 30, 0.0)[1] > 0]
    ev = ES2.CC.get('eye_vy', -0.04) if ES2.CC.get('glasses', True) else ES2.CC.get('eye_vy0', 0.0)
    eye = [sc(PG.hpt(hc, hthr, -math.pi / 2 + math.pi * j / 30 - yw, ev, 0.0)[0]) for j in range(31)]
    fdx = (0.34 * math.sin(yw) * R) if V4 else 0.0
    geo = dict(R=R, HD=HD, cen=cen, eye=eye, neck=ES2.CC.get('neck', 0.42), fdx=fdx, top=hc[1] - HD['sy_top'] * R, chin=hc[1] + HD['sy_bot'] * R,
               eyeline=(hc[1] - HD['sy_top'] * R + hc[1] + HD['sy_bot'] * R) / 2, brow=hc[1] - ES2.CC.get('brow_vy', 0.36) * R * HD['sy_top'])
    ring = [(hc[0] + R * math.cos(2 * math.pi * j / 120), hc[1] + R * math.sin(2 * math.pi * j / 120)) for j in range(121)]
    if 'v5' in sys.argv[3:]:
        cabeca_v5.YAW[0] = yw
    ES2.XF.clear(); ES2.XF.update(c=hc, sx=HD['sx'], sy_top=HD['sy_top'], sy_bot=HD['sy_bot'], pinch=0.0, bulge=0.0)
    hr = ES2.xf(ring)
    xs = [p[0] for p in hr]; ys = [p[1] for p in hr]
    geo.update(jaw=hr, wh=(max(xs) - min(xs)) / (max(ys) - min(ys)), top=min(ys), chin=max(ys), eyeline=(min(ys) + max(ys)) / 2)
    outs.append((png, lim['head'], PG.R, geo))
rr.finish()
tiles = []
for png, (hx, hy), R, _g in outs:
    im = Image.open(png).convert('RGBA')
    c = im.crop((int(hx - 2.0 * R), int(hy - 2.1 * R), int(hx + 2.0 * R), int(hy + 2.9 * R)))
    b = Image.new('RGB', c.size, (246, 241, 230)); b.paste(c, (0, 0), c)
    tiles.append(b.resize((400, 490)))
T = Image.new('RGB', (400 * len(tiles), 490), 'white')
for i, t in enumerate(tiles): T.paste(t, (i * 400, 0))
T.save(out)
json.dump([dict(head=o[1], R=o[2], geo=o[3]) for o in outs], open(out + '.json', 'w'), default=float)
