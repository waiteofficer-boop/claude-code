"""prévia barata: 2 quadros por plano (fundo do Blender só desses quadros)"""
import sys, os, json, subprocess, shutil; sys.path[:0] = ['.', 'kit']
import b87_planos as C, plano_gen as PGN, render_rapido as RR
from PIL import Image, ImageDraw
so = sys.argv[1:] or C.ORDEM
tiles = []
for k in so:
    sh = C.SH[k]
    fs = sorted(set([sh.N // 4, 3 * sh.N // 4]))
    d = os.path.join(PGN.H, 'prev_' + k); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    js = dict(scene=sh.scene, cams=[sh.cams[f] for f in fs], hide=sh.hide or [], **dict(getattr(sh, 'bl', {}), blur=False))
    json.dump(js, open(os.path.join(d, 'shot.json'), 'w'))
    pg = getattr(sh, 'page', None) or PGN.PAGE
    if pg.endswith('.py'):
        subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 1280x1024x24', 'blender', '-b', '-P', 'bl_render.py', '--', pg, os.path.join(d, 'shot.json'), os.path.join(d, 'bg')], cwd=PGN.V2D, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        subprocess.run(['node', 'rec_shot.js', pg, os.path.join(d, 'shot.json'), os.path.join(d, 'bg')], cwd=PGN.V2D, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cj = json.load(open(os.path.join(d, 'bg', 'cam.json')))
    CAM = [cj[0]] * sh.N
    for i, f in enumerate(fs):
        CAM[f] = cj[i]; os.rename(os.path.join(d, 'bg', '%04d.jpg' % i), os.path.join(d, 'bg', 'f%04d.jpg' % f))
    for f in fs: os.rename(os.path.join(d, 'bg', 'f%04d.jpg' % f), os.path.join(d, 'bg', '%04d.jpg' % f))
    sh.CAM, sh.BGD, sh.OUT = CAM, os.path.join(d, 'bg'), d
    rr = RR.Renderer(os.path.join(PGN.H, 'cache_' + sh.nome), os.path.join(PGN.H, 'synfig_tmp'))
    Q = []
    for f in fs:
        lay, info = sh.layers_at(f); info['png'] = rr.render(PGN.sif.canvas(lay), nome='%s_%03d' % (sh.nome, f)); Q.append(info)
    rr.finish(); sh.Q = Q; sh.compose()
    for q in Q:
        im = Image.open(q['jpg']).resize((270, 480)); ImageDraw.Draw(im).text((8, 8), '%s %.2f' % (k, sh.t0 + q['f'] / 24), fill=(255, 0, 0)); tiles.append(im)
    print(k, 'ok', flush=True)
cols = 8; rows = (len(tiles) + cols - 1) // cols
o = Image.new('RGB', (cols * 270, rows * 480))
for i, t in enumerate(tiles): o.paste(t, ((i % cols) * 270, (i // cols) * 480))
o.save('_rev/previa87_%s.jpg' % so[0], quality=85)
