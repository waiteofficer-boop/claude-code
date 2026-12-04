"""Trilha + efeitos das ABÓBORAS DIFAMADORAS (sintetizados em numpy) + narração -> audio/mix_abobora.wav (-14 LUFS)."""
import numpy as np, wave, math, subprocess, os
SR = 44100; DUR = 58.8; N = int(SR * DUR)
rng = np.random.default_rng(7)


def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a


vo = rd('vo_abobora/narracao.wav')[:N]; vo = np.pad(vo, (0, N - len(vo)))
T = lambda d: np.arange(int(SR * d)) / SR
env = lambda d, a=0.005, r=None: np.minimum(1, T(d) / a) * (np.exp(-T(d) / r) if r else np.clip(1 - T(d) / d, 0, 1))


def note(f, d, kind='pluck', v=1.0):
    t = T(d)
    if kind == 'pluck':
        s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t); s *= env(d, 0.003, 0.12)
    elif kind == 'tuba':
        s = np.tanh(1.8 * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t))); s *= env(d, 0.02, 0.18)
    elif kind == 'glock':
        s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t); s *= env(d, 0.002, 0.35)
    return v * s


def noise(d): return rng.standard_normal(int(SR * d))


def lp(x, a):                                    # passa-baixa simples de 1 polo
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


def snare(d=0.18): return noise(d) * env(d, 0.001, 0.05) * 0.6 + note(190, d, 'pluck', 0.3)



# ---------------- música: musette francesa boba (acordeão em valsa 3/4), 150 bpm, Dó maior ----------------
mus = np.zeros(N)
bpm = 150; beat = 60 / bpm


def acc(f, d, v):
    t = T(d); s_ = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.003 * j)) / k for k in (1, 2, 3) for j in (-1, 1)) * 0.5
    return v * np.tanh(1.5 * s_) * np.minimum(1, t / 0.02) * np.clip(1 - t / d, 0, 1) ** 0.5


prog = [(130.81, 196.0, 261.6), (130.81, 196.0, 261.6), (98.0, 146.83, 196.0), (98.0, 146.83, 196.0), (87.31, 130.81, 174.6), (98.0, 146.83, 196.0), (130.81, 196.0, 261.6), (98.0, 146.83, 196.0)]
mel = [784, 740, 784, 880, 784, 659, 698, 659, 587, 523, 587, 659, 784, 740, 784, 1046, 988, 880, 784, 698, 659, 587, 523, 0]
tt = 0.0; i = 0
while tt < DUR:
    bar = int(i / 3); ch = prog[bar % len(prog)]; b = i % 3; s = int(tt * SR)
    snd = acc(ch[0], beat * 0.9, 0.30) if b == 0 else acc(ch[1], beat * 0.6, 0.14) + acc(ch[2], beat * 0.6, 0.10)
    seg = mus[s:s + len(snd)]; seg += snd[:len(seg)]
    fm = mel[i % len(mel)]
    if fm:
        p = acc(fm, beat * 0.85, 0.13); seg = mus[s:s + len(p)]; seg += p[:len(seg)]
    tt += beat; i += 1


def gain_curve(t):
    g = np.ones_like(t)
    g[(t > 33.6) & (t < 36.6)] = 0.35                           # a testemunha fala: a música abaixa
    g[(t > 36.6) & (t < 38.9)] = 0.0                            # "Pronto": silêncio do take
    k = (t >= 38.9) & (t < 39.4); g[k] = (t[k] - 38.9) / 0.5
    g[t > 58.1] = np.clip((58.8 - t[t > 58.1]) / 0.7, 0, 1)
    return g


tt_ = np.arange(N) / SR
mus *= gain_curve(tt_)
e = np.sqrt(np.convolve(vo ** 2, np.ones(2205) / 2205, 'same'))
duck = 1 - 0.55 * np.clip(e / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(4410) / 4410, 'same')
mus *= duck * 0.40

# ---------------- efeitos ----------------
fx = np.zeros(N)


def put(t, s, v=1.0):
    a = int(t * SR); seg = fx[a:a + len(s)]; seg += v * s[:len(seg)]


def whoosh(d=0.35):
    x = noise(d); x = lp(x, 0.08) * 3
    return x * np.sin(np.pi * T(d) / d) ** 2


def pop(): f = 600 * np.exp(-T(0.08) * 30) + 300; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.08, 0.001, 0.02)


def thud(d=0.35, f0=90):
    f = f0 * np.exp(-T(d) * 6) + 40
    return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(d, 0.002, 0.10) + 0.4 * lp(noise(d), 0.15) * env(d, 0.001, 0.02)


def stamp():
    x = thud(0.30, 120); p = pop(); x[:len(p)] += 0.5 * p; return x


def boing(d=0.45, f0=180, up=True):
    t = T(d); f = f0 * (1 + 0.6 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5)) * (1 + (0.8 * t / d if up else -0.4 * t / d))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.003, 0.18)


def ding(f=1568): return note(f, 1.0, 'glock', 0.8) + note(f * 1.5, 1.0, 'glock', 0.3)


def gunshot():
    x = noise(0.9) * env(0.9, 0.0005, 0.06) * 1.2
    x[:int(SR * 0.4)] += thud(0.4, 70)
    return np.tanh(x * 1.5)


def sad_trombone():
    out = np.zeros(int(SR * 2.0))
    for k, (f, d) in enumerate([(311, 0.32), (294, 0.32), (277, 0.32), (262, 0.9)]):
        t = T(d); vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * t) if k == 3 else 0)
        s = np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f * vib * np.ones_like(t)) / SR)) * env(d, 0.03, 0.4 if k == 3 else 0.2)
        a = int(sum(x[1] for x in [(311, 0.32), (294, 0.32), (277, 0.32)][:k]) * SR); out[a:a + len(s)] += s
    return lp(out, 0.25) * 2.2


def hiss(d): return lp(noise(d), 0.5) * 0.25 * np.sin(np.pi * T(d) / d)


def crunch(): return lp(noise(0.09), 0.6) * env(0.09, 0.001, 0.02)


def click(): return noise(0.03) * env(0.03, 0.0005, 0.004)


def scratch(d): x = noise(d) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * T(d)))); return lp(x, 0.3) * 0.5


def spring(d=0.5):
    t = T(d); f = 300 + 500 * t / d
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.3 * np.sin(2 * np.pi * 30 * t))) / SR) * env(d, 0.002, 0.2)




def splat():
    d = 0.32; x = lp(noise(d), 0.25) * env(d, 0.001, 0.06) * 1.4
    f = 180 * np.exp(-T(d) * 12) + 60; x += 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.002, 0.08)
    return x


def plip(): return splat()[:int(0.15 * SR)] * 0.5


def slosh(d=0.5):
    x = lp(noise(d), 0.05) * 6; return x * np.sin(np.pi * T(d) / d) ** 2


def chirp():
    d = 0.12; t = T(d); f = 3200 + 1800 * np.sin(np.pi * t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.005, 0.05)


def tick(): return note(3000, 0.03, 'glock', 1.0)


def flap(): x = lp(noise(0.16), 0.12) * 4; return x * np.sin(np.pi * T(0.16) / 0.16) ** 2


def squawk():
    d = 0.45; t = T(d); f = 600 + 400 * np.sin(2 * np.pi * 11 * t)
    return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * lp(noise(d), 0.3)) * env(d, 0.01, 0.2)


def vomit(d=0.8):
    t = T(d); x = lp(noise(d), 0.18) * 2 + 0.6 * np.sin(2 * np.pi * np.cumsum(90 + 40 * np.sin(2 * np.pi * 7 * t)) / SR)
    return np.tanh(2 * x) * env(d, 0.02, 0.35)


def retch():
    out = np.zeros(int(SR * 0.7))
    for a in (0.0, 0.28):
        s_ = vomit(0.22) * 0.7; out[int(a * SR):int(a * SR) + len(s_)] += s_
    return out


def thunder():
    d = 2.2; x = lp(noise(d), 0.04) * 8 * env(d, 0.005, 0.8); x[:int(0.25 * SR)] += noise(0.25) * env(0.25, 0.001, 0.05)
    return np.tanh(x)


def organ():
    d = 1.6; t = T(d); s_ = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) for f in (146.83, 174.61, 220.0, 293.66))
    return s_ * np.minimum(1, t / 0.05) * np.exp(-t * 0.9)


def shaker(d=0.6):
    x = noise(d) - lp(noise(d), 0.5); return x * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 8 * T(d)))) * np.sin(np.pi * T(d) / d)


def whisper(d=1.0): return (noise(d) - lp(noise(d), 0.3)) * 0.3 * np.sin(np.pi * T(d) / d)


def bleep(d=0.9): t = T(d); return np.sin(2 * np.pi * 1000 * t) * np.minimum(1, t / 0.005) * np.clip((d - t) / 0.005, 0, 1)


def scratchk(d=0.5): return lp(noise(d), 0.4) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * T(d)))) * env(d, 0.002, 0.2)


def gavel():
    x = thud(0.25, 220); p = pop(); x[:len(p)] += 0.5 * p; return x


def coin():
    x = note(2600, 0.25, 'glock', 0.8); y = note(3900, 0.2, 'glock', 0.3); x[:len(y)] += y; return x


def grow(d=1.9):
    t = T(d); f = 120 + 500 * (t / d) ** 2
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.15 * np.sin(2 * np.pi * 9 * t))) / SR) * np.sin(np.pi * t / d) ** 0.5


EV = [(0.05, stamp(), 0.8), (1.90, whoosh(0.25), 0.4), (2.38, gavel(), 0.9), (3.14, scratch(0.3), 0.3), (3.95, whoosh(0.3), 0.6), (4.22, thud(0.4, 90), 1.0), (4.22, pop(), 0.6),
      (4.48, spring(0.5), 0.6), (5.84, pop(), 0.5), (7.54, stamp(), 0.8), (10.0, boing(0.3, 200), 0.3), (11.40, scratch(0.5), 0.6), (11.54, boing(0.5, 240), 0.6),
      (12.76, scratchk(0.4), 0.5), (13.40, scratchk(0.4), 0.5), (13.98, stamp(), 0.8), (15.24, bleep(1.0), 0.6), (17.26, scratchk(0.5), 0.6),
      (19.82, grow(1.9), 0.6), (21.74, stamp(), 0.8), (21.74, boing(0.4, 300), 0.4), (23.94, stamp(), 0.7), (25.28, stamp(), 0.7), (26.06, whoosh(0.6), 0.5),
      (27.58, stamp(), 0.8), (27.70, hiss(0.9), 0.8), (28.36, gavel(), 0.9), (28.36, pop(), 0.4), (29.72, stamp(), 0.8), (31.86, ding(2093), 0.5),
      (33.74, boing(0.3, 220, False), 0.3), (34.68, stamp(), 0.8), (35.62, whoosh(0.8), 0.4), (36.90, spring(0.5), 0.6), (36.90, boing(0.45, 250), 0.5),
      (37.76, thud(0.4, 80), 0.9), (38.04, stamp(), 0.9), (39.74, whoosh(0.2), 0.4), (40.46, stamp(), 0.8), (41.98, gavel(), 0.9), (42.94, pop(), 0.5),
      (43.70, stamp(), 0.8), (45.30, stamp(), 0.8), (48.60, pop(), 0.6), (50.80, stamp(), 0.9), (51.62, stamp(), 0.8),
      (51.50, coin(), 0.5), (51.62, coin(), 0.5), (51.74, coin(), 0.5), (51.86, coin(), 0.5), (52.56, pop(), 0.5), (54.32, stamp(), 0.8), (54.32, ding(2637), 0.4),
      (54.94, stamp(), 0.8), (55.10, whoosh(0.4), 0.5), (55.40, whoosh(0.3), 0.4), (56.66, stamp(), 0.8), (56.66, ding(1568), 0.4)]
for t, s_, v in EV:
    put(t, s_ / (np.abs(s_).max() + 1e-6), v * 0.30)
for t in np.arange(44.32, 47.3, 1.0):                         # folhas do calendário
    put(t, scratch(0.12), 0.20)
for t in np.arange(26.40, 28.3, 0.16):                        # a horta xingando (resmungos)
    put(t, boing(0.12, 300 + 200 * ((t * 7) % 1), False), 0.06)
for t in np.arange(5.9, 9.1, 0.45):                           # regador
    put(t, hiss(0.3), 0.15)
# ---- sons dos memes (sintetizados aqui; grilo do Mixkit, licença livre) ----
def vine_boom():
    d = 0.9; f = 70 * np.exp(-T(d) * 3) + 38
    return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(d, 0.003, 0.35)
def rec_scratch():
    d = 0.45; t = T(d); f = 900 * np.abs(np.sin(2 * np.pi * 3 * t)) + 200
    return lp(noise(d), 0.35) * 0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.002, 0.2)
def roar():
    d = 0.75; t = T(d); x = np.sin(2 * np.pi * np.cumsum(110 + 30 * np.sin(2 * np.pi * 9 * t)) / SR) + 0.6 * lp(noise(d), 0.2)
    return np.tanh(4 * x) * env(d, 0.02, 0.3)
def dun3():
    out = np.zeros(int(SR * 0.9))
    for k, (f, a, d) in enumerate([(147, 0.0, 0.18), (147, 0.2, 0.18), (139, 0.4, 0.5)]):
        s_ = np.tanh(2 * (np.sin(2 * np.pi * f * T(d)) + 0.5 * np.sin(4 * np.pi * f * T(d)))) * env(d, 0.01, 0.3)
        out[int(a * SR):int(a * SR) + len(s_)] += s_
    return out
def rimshot():
    out = np.zeros(int(SR * 0.9))
    for a in (0.0, 0.16):
        s_ = snare(0.14); out[int(a * SR):int(a * SR) + len(s_)] += s_
    cy = noise(0.5) * env(0.5, 0.001, 0.18); cy = cy - lp(cy, 0.5); out[int(0.34 * SR):int(0.34 * SR) + len(cy)] += 1.4 * cy
    return out
def hmm():
    d = 0.6; t = T(d); f = 220 + 140 * (t / d) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.02, 0.3) * (1 + 0.3 * np.sin(2 * np.pi * 7 * t))
def mp3(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
gr = mp3('../sfx/m1780.mp3')[:int(SR * 0.8)] if os.path.exists('../sfx/m1780.mp3') else rec_scratch()
gr = gr * np.minimum(1, (len(gr) - np.arange(len(gr))) / (0.15 * SR))

gr = mp3('../sfx/m1780.mp3')[:int(SR * 1.3)] if os.path.exists('../sfx/m1780.mp3') else rec_scratch()
gr = gr * np.minimum(1, (len(gr) - np.arange(len(gr))) / (0.15 * SR))
import json as _j
MEMES = _j.load(open('memes_abobora.json'))
SOM = dict(hmm=hmm(), boom=vine_boom(), scratch=rec_scratch(), dun=dun3(), objecao=np.concatenate([stamp(), np.zeros(1000)]), triste=sad_trombone()[:int(0.9 * SR)])
for m in MEMES:
    s_ = SOM[m['som']]; put(m['t0'] + 0.04, s_ / (np.abs(s_).max() + 1e-6), 0.32 * m.get('v', 0.8))

mix = vo * 1.0 + mus + fx
st = np.stack([mix, mix], 1)
st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('audio/mix_abobora_raw.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
import json as _js
_m = subprocess.run(['ffmpeg', '-i', 'audio/mix_abobora_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
_m = _js.loads(_m[_m.rindex('{'):_m.rindex('}') + 1])
_af = ('loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,'
       'alimiter=limit=0.83:attack=1:release=40:level=false' % (_m['input_i'], _m['input_tp'], _m['input_lra'], _m['input_thresh'], _m['target_offset']))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'audio/mix_abobora_raw.wav', '-af', _af, '-ar', '48000', 'audio/mix_abobora.wav'], check=True)   # 2 passadas + limitador: pico real abaixo de -1 dBTP
print('ok')
