"""Monta o episódio inteiro (61,6 s, 1080x1920, 24 fps): planos na ordem + legenda palavra a palavra + mix.wav -> entrega/A_GUERRA_DO_PORCO.mp4"""
import os, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import plano1 as P1
FPS = 24; NT = int(round(61.6 * FPS))
# (pasta, início global em quadros, deslocamento local)
SEG = [('saida_plano1', 0, 0), ('saida_plano2', 88, -84), ('saida_plano3', 228, -228), ('saida_plano4', 331, -331), ('saida_plano5', 382, -382),
       ('saida_plano6a', 518, -518), ('saida_plano6b', 650, -650), ('saida_plano7a', 785, -785), ('saida_plano7b', 866, -866),
       ('saida_plano8a', 917, -917), ('saida_plano8b', 1051, -1051), ('saida_plano10', 1200, -1200), ('saida_plano11', 1368, -1368)]
FIX = {'cutler': 'Cutlar', 'bahia': 'Baía', 'c,': 'Cê', 'eua': 'EUA', 'san': 'San'}
W = json.load(open('vo/palavras.json'))
words = []
for w in W:
    s = w['w'].strip()
    k = s.lower()
    s = FIX.get(k, s)
    words.append(dict(w=s.upper(), s=w['s'], e=w['e']))
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(i)
    if len(cur) >= 3 or w['w'][-1] in '.,!?' or (i + 1 < len(words) and words[i + 1]['s'] - w['e'] > 0.35):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
F = ImageFont.truetype(P1.FT, 76)


def sub(im, t):
    y = 1290 if 38.2 <= t < 43.8 else 1440
    for ci, ch in enumerate(chunks):
        t0 = words[ch[0]]['s'] - 0.05
        t1 = words[chunks[ci + 1][0]]['s'] - 0.05 if ci + 1 < len(chunks) else words[ch[-1]]['e'] + 0.4
        if not (t0 <= t < t1): continue
        d = ImageDraw.Draw(im)
        txt = [words[i]['w'] for i in ch]
        ws = [d.textlength(x + ' ', font=F) for x in txt]
        x = 540 - (sum(ws) - d.textlength(' ', font=F)) / 2
        for i, tx, wd in zip(ch, txt, ws):
            on = words[i]['s'] - 0.05 <= t
            act = on and (t < words[i]['e'] + 0.05 or i == ch[-1] and t < t1)
            col = (255, 214, 40) if act else ((255, 255, 255) if on else (255, 255, 255))
            k = t - words[i]['s']
            sc = 1.0 + (0.18 * max(0.0, 1 - k / 0.10) if 0 <= k < 0.1 else 0.0)
            f = F if sc == 1.0 else ImageFont.truetype(P1.FT, int(76 * sc))
            wn = d.textlength(tx, font=F)
            d.text((x + wn / 2, y), tx, font=f, fill=col, stroke_width=9, stroke_fill=(25, 18, 15), anchor='ms')   # o pulo da palavra cresce do centro dela
            x += wd
        return


def frame(g):
    for nm, a, off in SEG[::-1]:
        if g >= a:
            n = len(os.listdir(os.path.join(nm, 'q')))
            return Image.open(os.path.join(nm, 'q', '%04d.jpg' % min(g + off, n - 1))).convert('RGB')   # arredondamento de 1 quadro: segura o último


os.makedirs('entrega', exist_ok=True)
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', 'audio/mix.wav',
                      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                      'entrega/A_GUERRA_DO_PORCO.mp4'], stdin=subprocess.PIPE)
os.makedirs('entrega/fr', exist_ok=True)
for g in range(NT):
    im = frame(g); sub(im, g / FPS)
    if g % 24 == 0 or g in (72, 74, 76, 78, 80, 82, 84, 86): im.save('entrega/fr/%04d.jpg' % g, quality=88)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('ok', NT)
