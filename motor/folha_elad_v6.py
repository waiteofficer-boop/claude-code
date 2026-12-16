"""Folha de modelo do ELAD v6 (redesenho pela referência oficial): 4 vistas + 3 poses de atuação, com o recorte de papel."""
import sys, os; sys.path[:0] = ['.', 'kit']
import jk_base as B
import plano_gen as PGN
import elad_v6
import pose_v3, sif, personagem as PG, render_rapido as RR
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
rr = RR.Renderer(os.path.join(H, 'cache_folha_v6'), os.path.join(H, 'synfig_tmp'))
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'folha_elad_v6.jpg'

def P0(th, **k):
    P = pose_v3.stand('elad', th); P.update(k); return P

VIS = [('FRENTE', P0(0.0)), ('3/4', P0(35.0)), ('PERFIL', P0(90.0)), ('COSTAS', P0(160.0))]
ACT = [('CONTANDO (aponta)', P0(25.0, hth=18.0, expr='happy', mouth='A', arm_fk={'R': (-145.0, 25.0), 'L': (35.0, 75.0)}, hand_shape={'R': 'point', 'L': 'fist'}, htilt=-6.0)),
       ('FELIZ (ri)', P0(15.0, expr='happy', eye_arc='up', teeth='grin', arm_fk={'R': (30.0, 100.0), 'L': (30.0, 100.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, htilt=8.0)),
       ('SUSTO (TAKE)', P0(10.0, expr='shock', mouth='O', jaw=0.5, brow_up=0.6, arm_fk={'R': (-60.0, -40.0), 'L': (60.0, 40.0)}, hand_shape={'R': 'open', 'L': 'open'}, spike=0.8))]
jobs = [(n, rr.render(sif.canvas([sif.group(PG.draw(dict(p), 5)[0], dx_px=540.0)]))) for n, p in VIS + ACT]
print(rr.finish())
TW, TH_ = 360, 720
sheet = Image.new('RGB', (TW * 4, TH_ * 2 + 130), (244, 237, 222))
d = ImageDraw.Draw(sheet)
d.text((24, 18), 'ELAD v6 — folha de modelo (pela referência oficial)', font=ImageFont.truetype(FT, 40), fill=(40, 30, 25))
ref = Image.open('/home/user/claude-code/proximo_episodio/referencias/elad_referencia_oficial.jpg').convert('RGB').crop((0, 150, 760, 1670)).resize((TW, TH_))
for i, (n, p) in enumerate(jobs):
    ch = PGN.recorte(Image.open(p).convert('RGBA'))
    t = Image.new('RGBA', ch.size, (244, 237, 222, 255)); t.alpha_composite(ch)
    t = t.convert('RGB').crop((150, 360, 930, 1920)).resize((TW, TH_))
    col, row = (i % 4, i // 4)
    sheet.paste(t, (col * TW, 90 + row * TH_))
    d.text((col * TW + 14, 96 + row * TH_), n, font=ImageFont.truetype(FT, 22), fill=(170, 40, 40))
sheet.paste(ref, (3 * TW, 90 + TH_)); d.text((3 * TW + 14, 96 + TH_), 'REFERÊNCIA', font=ImageFont.truetype(FT, 22), fill=(255, 255, 255))
sheet.save(OUT, quality=92); print(sheet.size)
