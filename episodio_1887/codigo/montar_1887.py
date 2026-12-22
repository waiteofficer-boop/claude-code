"""Monta E SE VOCÊ ACORDASSE NO BRASIL DE 1887? (62,2 s, 1080x1920, 24 fps): planos g01-g19 + legenda palavra a palavra + memes (cartões) -> entrega_1887/E_SE_1887.mp4"""
import os, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import plano1 as P1
FPS = 24; NT = int(round(62.2 * FPS))
import sys; sys.path[:0] = ['.', 'kit']
import b87_planos as _C
_SH = [(k, _C.SH[k].t0) for k in _C.ORDEM]
SEG = [('saida_' + n, int(round(t * FPS)), -int(round(t * FPS))) for n, t in _SH]
FIX = {}
W = json.load(open('vo_1887/palavras_final.json'))
for _m in json.load(open('vo_1887/memes_tempos.json')):          # palavra que o alinhador pôs antes da pausa do meme: começa depois dela
    for _w in W:
        if _m['t0'] - 0.15 <= _w['s'] < _m['t1']:
            _d = _w['e'] - _w['s']; _w['s'] = _m['t1'] + 0.02; _w['e'] = _w['s'] + _d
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
AMARELO = {'mil', 'oitocentos', 'oitenta', 'sete', 'sertão', 'bahia', 'caatinga', 'pedra', 'metal', 'dois', 'céu', 'menino', 'gado', 'carro', 'boi', 'quebrou', 'riacho', 'cem', 'pedro', 'cinco', 'toneladas', 'trilho', 'bois', 'treze', 'trem', 'dias', 'menos', 'quilômetro', 'caiu', 'várias', 'museu', 'nacional', 'incêndio', 'sobreviveu', 'empurro'}


def sub(im, t):
    y = 1600
    for ci, ch in enumerate(chunks):
        t0 = words[ch[0]]['s'] - 0.05
        t1 = words[chunks[ci + 1][0]]['s'] - 0.05 if ci + 1 < len(chunks) else words[ch[-1]]['e'] + 0.4
        if not (t0 <= t < t1): continue
        d = ImageDraw.Draw(im)
        txt = [words[i]['w'] for i in ch]
        fs = 76
        while True:                                                     # cabe na largura (margem de 50 px de cada lado)
            Fz = F if fs == 76 else ImageFont.truetype(P1.FT, fs)
            ws = [d.textlength(x, font=Fz) + int(54 * fs / 76) for x in txt]
            if sum(ws) <= 980 or fs <= 50: break
            fs -= 4
        x = 540 - (sum(ws) - int(54 * fs / 76)) / 2
        for i, tx, wd in zip(ch, txt, ws):
            on = words[i]['s'] - 0.05 <= t
            act = on and (t < words[i]['e'] + 0.05 or i == ch[-1] and t < t1)
            chave = ''.join(c for c in tx.lower() if c.isalpha()) in AMARELO
            col = (255, 214, 40) if (act or chave) else (255, 255, 255)
            k = t - words[i]['s']
            sc = 1.0 + (0.18 * max(0.0, 1 - k / 0.10) if 0 <= k < 0.1 else 0.0)
            f = Fz if sc == 1.0 else ImageFont.truetype(P1.FT, int(fs * sc))
            wn = d.textlength(tx, font=Fz)
            d.text((x + wn / 2, y), tx, font=f, fill=col, stroke_width=9, stroke_fill=(25, 18, 15), anchor='ms')   # o pulo da palavra cresce do centro dela
            x += wd
        return


def frame(g):
    for nm, a, off in SEG[::-1]:
        if g >= a:
            n = len(os.listdir(os.path.join(nm, 'q')))
            return Image.open(os.path.join(nm, 'q', '%04d.jpg' % min(g + off, n - 1))).convert('RGB')   # arredondamento de 1 quadro: segura o último


# ---------- MEMES (regra do canal: meme real do Giphy, tela cheia, cru; flash de barras de TV + leve zoom + som) ----------
MD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'memes_1887')
MEMES = [(t['t0'], t['t1'], m['card'], 0.0, 0.5, m['txt']) for m, t in zip(json.load(open('memes_1887.json')), json.load(open('vo_1887/memes_tempos.json')))]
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


CD = os.path.join(MD, 'cards')
_CC = {}


def card_frames(fn):
    """cartão de meme pronto (estilo do canal: borda branca, pop, tremida, flash, texto com a última palavra em verde)"""
    if fn not in _CC:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(CD, fn), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        _CC[fn] = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    return _CC[fn]


def meme_at(g):
    t = g / FPS
    for t0, t1, fn, ss, cx, _ in MEMES:
        if t0 <= t < t1:
            fr = card_frames(fn)
            k = g - int(round(t0 * FPS))
            return Image.fromarray(fr[min(k, len(fr) - 1)])
    return None


def punch(im, t):
    """na volta do meme: punch de câmera (zoom rápido 1,10 -> 1 que assenta em 0,25 s)"""
    for t0, t1, *_ in MEMES:
        if t1 <= t < t1 + 0.25:
            k = (t - t1) / 0.25; z = 1.0 + 0.10 * (1 - k) ** 2
            cw, ch = int(1080 / z), int(1920 / z)
            return im.crop(((1080 - cw) // 2, (1920 - ch) // 2, (1080 + cw) // 2, (1920 + ch) // 2)).resize((1080, 1920))
    return im


os.makedirs('entrega_1887', exist_ok=True)
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', 'audio1887/mix_1887.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,aresample=48000',
                      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                      'entrega_1887/E_SE_1887.mp4'], stdin=subprocess.PIPE)
os.makedirs('entrega_1887/fr', exist_ok=True)
def efeitos(im, t):
    return im


for g in range(NT):
    im = meme_at(g) or punch(efeitos(frame(g), g / FPS), g / FPS); sub(im, g / FPS) if not meme_at(g) else None
    if g % 24 == 0: im.save('entrega_1887/fr/%04d.jpg' % g, quality=88)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('ok', NT)
