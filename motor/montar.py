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
    y = 1850 if 38.2 <= t < 43.8 else 1440            # no mapa a legenda vai para baixo do calendário (não cobre o SAN JUAN)
    for ci, ch in enumerate(chunks):
        t0 = words[ch[0]]['s'] - 0.05
        t1 = words[chunks[ci + 1][0]]['s'] - 0.05 if ci + 1 < len(chunks) else words[ch[-1]]['e'] + 0.4
        if not (t0 <= t < t1): continue
        d = ImageDraw.Draw(im)
        txt = [words[i]['w'] for i in ch]
        ws = [d.textlength(x, font=F) + 34 for x in txt]
        x = 540 - (sum(ws) - 34) / 2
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


# ---------- MEMES (regra do canal: meme real do Giphy, tela cheia, cru; flash de barras de TV + leve zoom + som) ----------
MD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'memes_porco')
MEMES = [  # (t0, t1, arquivo, início no clipe, centro x do recorte 0-1, o que diz)
    (3.67, 4.29, 'm1_6nWhy3ulBL7GSCvKw6.mp4', 0.0, 0.50, 'Pikachu surpreso: "por causa de um PORCO?!"'),
    (15.70, 16.50, 'm2_80TEu4wOBdPLG.mp4', 0.3, 0.45, 'cara de "ops..." depois do PÁ!'),
    (20.95, 21.70, 'm3_J3T9b6JFfxFT2.mp4', 0.0, 0.50, 'Raiva (Divertida Mente): o Griffin furioso'),
    (32.22, 33.10, 'm4_10YsGybIFic6Z2.mp4', 0.2, 0.55, '"That escalated quickly": a escalada militar'),
    (35.75, 36.55, 'm5_evVKsrjZEqVVWvE2VR.mp4', 0.6, 0.55, 'torcedor decepcionado: NENHUM tiro (anticlímax)'),
    (56.30, 57.05, 'm6_kPIswn0RfPTGxOvDj5.mp4', 0.3, 0.45, '"ba dum tss": a piada do Ham'),
    (60.15, 60.95, 'm7_APqEbxBsVlkWSuFpth.mp4', 1.0, 0.50, 'menina fazendo conta: EUA ou Inglaterra?'),
]
_MC = {}


def meme_frames(fn, ss, cx):
    if fn in _MC: return _MC[fn]
    p = os.path.join(MD, fn)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', p, '-vf', 'fps=24,scale=-2:1920:flags=bicubic', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    w = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')
    W_ = int(round(int(w[0]) * 1920 / int(w[1]) / 2) * 2)
    a = np.frombuffer(raw, np.uint8).reshape(-1, 1920, W_, 3)
    if W_ < 1080:                                                   # clipe estreito: aumenta para cobrir a largura
        a = np.stack([np.asarray(Image.fromarray(f).resize((1080, int(1920 * 1080 / W_)))) for f in a])
        y0 = (a.shape[1] - 1920) // 2; a = a[:, y0:y0 + 1920]
    else:
        x0 = int(min(max(0, cx * W_ - 540), W_ - 1080)); a = a[:, :, x0:x0 + 1080]
    _MC[fn] = a
    return a


BARS = np.zeros((1920, 1080, 3), np.uint8)
for i, c in enumerate([(192, 192, 192), (192, 192, 0), (0, 192, 192), (0, 192, 0), (192, 0, 192), (192, 0, 0), (0, 0, 192)]):
    BARS[:1400, i * 1080 // 7:(i + 1) * 1080 // 7] = c
BARS[1400:] = 20


def meme_at(g):
    t = g / FPS
    for t0, t1, fn, ss, cx, _ in MEMES:
        if t0 <= t < t1:
            fr = meme_frames(fn, ss, cx)
            k = g - int(round(t0 * FPS))
            if k < 2: return Image.fromarray(BARS)                     # barras de TV / sem sinal (0,08 s)
            f = fr[min(k - 2, len(fr) - 1)]
            im = Image.fromarray(f)
            z = 1.0 + 0.08 * (t - t0) / (t1 - t0)                      # leve zoom
            cw, ch = int(1080 / z), int(1920 / z)
            im = im.crop(((1080 - cw) // 2, (1920 - ch) // 2, (1080 + cw) // 2, (1920 + ch) // 2)).resize((1080, 1920))
            if k < 4:                                                  # flash branco curto
                im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.6 if k == 2 else 0.3)
            return im
    return None


os.makedirs('entrega', exist_ok=True)
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', 'audio/mix.wav',
                      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                      'entrega/A_GUERRA_DO_PORCO.mp4'], stdin=subprocess.PIPE)
os.makedirs('entrega/fr', exist_ok=True)
for g in range(NT):
    im = meme_at(g) or frame(g); sub(im, g / FPS)
    if g % 24 == 0 or g in (72, 74, 76, 78, 80, 82, 84, 86): im.save('entrega/fr/%04d.jpg' % g, quality=88)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('ok', NT)
