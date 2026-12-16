"""Trilha + efeitos da CHUVA DE CARNE (sintetizados em numpy; grilo do Mixkit) + narração -> audio/mix_carne.wav (-14 LUFS)."""
import numpy as np, wave, math, subprocess, os
SR = 44100; DUR = 59.3; N = int(SR * DUR)
rng = np.random.default_rng(7)


def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a


vo = rd('vo_carne/narracao.wav')[:N]; vo = np.pad(vo, (0, N - len(vo)))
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



# ---------------- música: country bobo de Kentucky (baixo + banjo em pizzicato), 120 bpm, Sol maior ----------------
mus = np.zeros(N)
bpm = 120; beat = 60 / bpm
Gc, Cc, Dc, Em = (98.0, 146.83), (130.81, 196.0), (73.42, 110.0), (82.41, 123.47)
prog = [Gc, Gc, Cc, Gc, Dc, Dc, Gc, Gc]
mel = [784, 659, 587, 659, 784, 988, 784, 0, 659, 587, 523, 587, 659, 784, 587, 0, 784, 880, 988, 880, 784, 659, 587, 0]
tt = 0.0; i = 0
while tt < DUR:
    bar = int(tt / (4 * beat)); ch = prog[bar % len(prog)]
    s = int(tt * SR); b = i % 4
    snd = note(ch[0] if b % 2 == 0 else ch[1], beat * 0.8, 'pluck', 0.42 if b % 2 == 0 else 0.26)
    seg = mus[s:s + len(snd)]; seg += snd[:len(seg)]
    if b in (1, 3):
        sn = snare(0.10) * 0.22; seg = mus[s:s + len(sn)]; seg += sn[:len(seg)]
    for k in range(2):                                           # banjo: colcheias (rolo)
        fm = mel[(i * 2 + k) % len(mel)]
        if fm:
            p = note(fm, beat * 0.4, 'pluck', 0.14); p[:int(SR * beat * 0.25)] += note(fm * 2, beat * 0.25, 'pluck', 0.04)[:len(p)]
            s2 = int((tt + k * beat / 2) * SR); seg = mus[s2:s2 + len(p)]; seg += p[:len(seg)]
    tt += beat; i += 1


def gain_curve(t):
    g = np.ones_like(t)
    g[(t > 35.1) & (t < 36.7)] = 0.15                           # "é nojenta": a música quase some
    g[(t > 51.6) & (t < 53.5)] = 0.0                            # suspense antes do TRANSILVÂNIA
    k = (t >= 53.5) & (t < 54.0); g[k] = (t[k] - 53.5) / 0.5
    g[t > 58.6] = np.clip((59.3 - t[t > 58.6]) / 0.7, 0, 1)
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


EV = [(0.05, stamp(), 0.8), (1.58, whoosh(0.3), 0.4), (2.17, whoosh(0.25), 0.7), (2.26, pop(), 0.5), (2.95, whoosh(0.2), 0.4),
      (3.14, splat(), 1.0), (3.92, boing(0.25, 200, False), 0.3), (4.08, spring(0.5), 0.6), (4.08, boing(0.5, 240), 0.5),
      (4.92, pop(), 0.5), (6.66, stamp(), 0.8), (7.70, stamp(), 0.6), (8.74, ding(2093), 0.6), (9.55, pop(), 0.4),
      (11.95, splat(), 0.9), (11.95, slosh(0.6), 0.6), (12.05, pop(), 0.3), (14.10, stamp(), 0.8), (14.58, plip(), 0.8), (15.72, splat(), 1.0), (15.72, stamp(), 0.7),
      (18.52, whoosh(0.6), 0.4), (20.04, stamp(), 0.8), (21.05, pop(), 0.5), (21.30, pop(), 0.3), (22.46, whoosh(0.2), 0.3), (23.60, whoosh(0.2), 0.3),
      (24.66, boing(0.35, 260), 0.5), (25.54, stamp(), 0.8), (25.58, crunch(), 0.6), (26.18, pop(), 0.4), (26.90, stamp(), 0.7), (27.72, stamp(), 0.7),
      (28.40, shaker(0.9), 0.5), (29.30, pop(), 0.4), (31.26, stamp(), 0.8), (31.96, stamp(), 0.8), (32.86, stamp(), 0.8),
      (33.80, whisper(1.2), 0.5), (35.42, boing(0.3, 160, False), 0.3), (35.60, stamp(), 0.8), (35.60, retch(), 0.4),
      (36.74, stamp(), 0.8), (38.36, squawk(), 0.8), (38.45, pop(), 0.4), (38.96, vomit(0.7), 0.8), (39.62, whoosh(0.5), 0.8),
      (41.14, vomit(0.8), 0.7), (42.66, retch(), 0.5), (42.92, stamp(), 0.8), (43.72, vomit(0.9), 1.0), (43.75, vomit(0.8), 0.7),
      (45.26, stamp(), 0.8), (46.58, scratch(0.3), 0.3), (47.36, spring(0.5), 0.6), (47.36, boing(0.45, 250), 0.5), (47.70, pop(), 0.7), (47.72, retch(), 0.6),
      (48.90, pop(), 0.4), (49.82, stamp(), 0.8), (52.40, thunder(), 1.0), (52.40, organ(), 0.6), (52.40, stamp(), 0.7),
      (53.80, stamp(), 0.7), (55.10, stamp(), 0.8), (55.10, ding(2637), 0.4), (55.80, stamp(), 0.8), (55.80, retch(), 0.3), (56.30, whoosh(0.3), 0.5)]
for t, s_, v in EV:
    put(t, s_ / (np.abs(s_).max() + 1e-6), v * 0.30)
rr_ = np.random.default_rng(5)
for t in np.sort(rr_.uniform(12.3, 21.0, 46)):                  # pedaços caindo (plafs espalhados)
    put(t, splat(), 0.05 + 0.05 * rr_.random())
for t in np.arange(4.9, 9.3, 0.9):                              # passarinhos no céu limpo
    put(t, chirp(), 0.10); put(t + 0.15, chirp(), 0.08)
for t in np.arange(9.6, 11.9, 0.5):                             # mexendo o sabão
    put(t, slosh(0.45), 0.10)
for t in np.arange(17.34, 18.5, 0.083):                         # relógio
    put(t, tick(), 0.10)
for t in list(np.arange(25.9, 28.3, 0.33)) + list(np.arange(44.6, 46.5, 0.33)):   # mastigando
    put(t, crunch(), 0.22)
for t in np.arange(36.7, 44.6, 0.27):                           # asas
    put(t, flap(), 0.10)
for t in np.arange(52.42, 53.2, 0.09):                          # morcego
    put(t, flap(), 0.06)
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
MEMES = _j.load(open('memes_carne.json'))
SOM = dict(hmm=hmm(), boom=vine_boom(), shaker=shaker(0.8), retch=retch(), scratch=rec_scratch(), dun=dun3())
for m in MEMES:
    s_ = SOM[m['som']]; put(m['t0'] + 0.04, s_ / (np.abs(s_).max() + 1e-6), 0.32 * m.get('v', 0.8))
put(53.80, gr / (np.abs(gr).max() + 1e-6), 0.26)                 # grilos: os urubus culpados (silêncio constrangido)

mix = vo * 1.0 + mus + fx
st = np.stack([mix, mix], 1)
st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('audio/mix_carne_raw.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'audio/mix_carne_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '44100', 'audio/mix_carne.wav'], check=True)
print('ok')
