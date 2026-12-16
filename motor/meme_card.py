"""Cartão de meme no estilo do canal (reescrito em 16/12/2026):
fundo preto, clipe num cartão de borda branca com cantos redondos, entra com pop (0,86 -> 1 com overshoot e leve giro),
tremida que some em 0,3 s, zoom lento, flash branco no 1º quadro e texto curto em cima com a última palavra em verde.
uso: python3 meme_card.py entrada.mp4 saida.mp4 --texto "PELO RÁDIO?!" --inicio 0 --dur 1.4 [--formato 9:16] [--fps 24]"""
import argparse, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--texto', default=''); ap.add_argument('--inicio', type=float, default=0.0)
ap.add_argument('--dur', type=float, default=1.5); ap.add_argument('--formato', default='9:16'); ap.add_argument('--fps', type=int, default=24)
a = ap.parse_args()
W, H = (1080, 1920) if a.formato == '9:16' else (1920, 1080)
w0, h0 = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', a.inp], capture_output=True, text=True).stdout.strip().split(','))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-stream_loop', '-1', '-ss', str(a.inicio), '-i', a.inp, '-t', str(a.dur + 0.1), '-vf', 'fps=%d' % a.fps, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h0, w0, 3)
N = int(round(a.dur * a.fps))
cw = int(W * 0.87) if a.formato == '9:16' else int(H * 0.8 * w0 / h0)
ch = int(cw * h0 / w0)
if a.formato == '9:16' and ch > H * 0.55: ch = int(H * 0.55); cw = int(ch * w0 / h0)
B = 14; RAD = 46
mask = Image.new('L', (cw + 2 * B, ch + 2 * B), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw + 2 * B - 1, ch + 2 * B - 1), RAD, fill=255)
inner = Image.new('L', (cw, ch), 0); ImageDraw.Draw(inner).rounded_rectangle((0, 0, cw - 1, ch - 1), RAD - B, fill=255)
pal = a.texto.split(); fs = 96
F = ImageFont.truetype(FT, fs)
d0 = ImageDraw.Draw(Image.new('RGB', (10, 10)))
while fs > 50 and d0.textlength(a.texto, font=F) > W * 0.9: fs -= 4; F = ImageFont.truetype(FT, fs)
cy = int(H * 0.53) if a.formato == '9:16' else H // 2 + 60
ty = cy - (ch + 2 * B) // 2 - 110
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(a.fps), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', a.out], stdin=subprocess.PIPE)
for i in range(N):
    t = i / a.fps
    k = min(1.0, t / 0.22)
    pop = 0.86 + 0.14 * (1 - math.cos(k * math.pi * 1.5) * math.exp(-k * 3.0)) if k < 1 else 1.0
    pop = min(pop, 1.06)
    # regra geral (16/12): meme parado também precisa de movimento (janela >= 2,0) -> zoom 12% + balanço leve
    zoom = 1.0 + 0.20 * (t / max(a.dur, 0.1))
    rot = -3.0 * (1 - k) + 1.6 * math.sin(t * 2.6)
    sh = 18 * math.exp(-t / 0.1) if t < 0.3 else 0.0
    sx, sy = sh * math.sin(t * 90), sh * math.cos(t * 77)
    im = Image.new('RGB', (W, H), (0, 0, 0))
    c = Image.fromarray(fr[min(i, len(fr) - 1)]).resize((cw, ch), Image.LANCZOS)
    card = Image.new('RGB', (cw + 2 * B, ch + 2 * B), (255, 255, 255)); card.paste(c, (B, B), inner)
    s = pop * zoom
    cr = card.resize((int(card.width * s), int(card.height * s)), Image.LANCZOS); mk = mask.resize(cr.size)
    cr = cr.rotate(rot, resample=Image.BICUBIC, expand=True); mk = mk.rotate(rot, resample=Image.BICUBIC, expand=True)
    im.paste(cr, (int(W / 2 - cr.width / 2 + sx), int(cy - cr.height / 2 + sy)), mk)
    if pal:                                                     # texto: entra com pop junto do cartão; última palavra em verde
        d = ImageDraw.Draw(im)
        tw = d.textlength(a.texto, font=F); x = W / 2 - tw / 2
        for j, w in enumerate(pal):
            col = (60, 230, 90) if j == len(pal) - 1 else (255, 255, 255)
            d.text((x, ty + (1 - k) * 30), w, font=F, fill=col, stroke_width=8, stroke_fill=(0, 0, 0), anchor='ls')
            x += d.textlength(w + ' ', font=F)
    if i == 0:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), 0.85)
    elif i == 1:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), 0.35)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('ok', a.out, N)
