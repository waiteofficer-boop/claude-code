"""Trilha + efeitos SINTETIZADOS aqui (numpy, sem banco de sons) + narração aprovada -> audio/mix.wav (-14 LUFS no ffmpeg)."""
import numpy as np, wave, math, subprocess, os
SR = 44100; DUR = 61.6; N = int(SR * DUR)
rng = np.random.default_rng(7)


def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a


vo = rd('vo/narracao.wav')[:N]; vo = np.pad(vo, (0, N - len(vo)))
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


# ---------------- música: marchinha boba (oom-pah + pizzicato + caixa), 112 bpm, Dó maior ----------------
mus = np.zeros(N)
bpm = 112; beat = 60 / bpm
C, G, F, Am = (130.81, 196.0), (98.0, 146.83), (87.31, 130.81), (110.0, 164.81)
prog = [C, C, G, G, F, F, G, C]
mel = [523, 659, 784, 659, 587, 494, 587, 0, 523, 659, 784, 1046, 880, 784, 659, 0, 698, 659, 587, 523, 494, 587, 523, 0]
tt = 0.0; i = 0
while tt < DUR:
    bar = int(tt / (4 * beat)); ch = prog[bar % len(prog)]
    s = int(tt * SR)
    b = i % 4
    snd = note(ch[0] if b % 2 == 0 else ch[1], beat * 0.9, 'tuba', 0.35 if b % 2 == 0 else 0.22)
    seg = mus[s:s + len(snd)]; seg += snd[:len(seg)]
    if b in (1, 3):
        sn = snare(0.15) * 0.35; seg = mus[s:s + len(sn)]; seg += sn[:len(seg)]
    m = mel[(i * 2) % len(mel)], mel[(i * 2 + 1) % len(mel)]
    for k, fm in enumerate(m):
        if fm:
            p = note(fm, beat * 0.45, 'pluck', 0.16); s2 = int((tt + k * beat / 2) * SR); seg = mus[s2:s2 + len(p)]; seg += p[:len(seg)]
    tt += beat; i += 1
# silêncio dramático: a música some no "segura" (35,0-35,44) e volta depois do "nenhum"
def gain_curve(t):
    g = np.ones_like(t)
    g[(t > 34.9) & (t < 35.6)] = 0.0
    k = (t >= 35.6) & (t < 36.1); g[k] = (t[k] - 35.6) / 0.5
    g[t > 60.9] = np.clip((61.6 - t[t > 60.9]) / 0.7, 0, 1)
    return g
tt_ = np.arange(N) / SR
mus *= gain_curve(tt_)
# ducking pela voz
e = np.sqrt(np.convolve(vo ** 2, np.ones(2205) / 2205, 'same'))
duck = 1 - 0.55 * np.clip(e / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(4410) / 4410, 'same')
mus *= duck * 0.42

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


EV = [
    (1.86, whoosh(0.3), 0.5), (2.00, pop(), 0.6), (2.96, whoosh(0.25), 0.6), (3.00, spring(0.55), 0.55), (3.05, boing(0.5, 220), 0.4),
    (3.46, boing(0.3, 260, False), 0.35), (4.50, stamp(), 0.8), (6.36, pop(), 0.7), (7.22, pop(), 0.7), (8.14, boing(0.25, 300), 0.35),
    (8.36, boing(0.25, 280), 0.35), (8.92, thud(0.5, 110), 0.9), (8.92, pop(), 0.5),
    (9.50, boing(0.33, 160), 0.45), (9.83, boing(0.33, 170), 0.45), (10.16, boing(0.33, 180), 0.45), (10.50, thud(0.25, 140), 0.5),
    (10.54, pop(), 0.4), (11.24, pop(), 0.4), (12.20, scratch(0.75), 0.6),
    (14.30, click(), 0.6), (14.55, click(), 0.6), (15.55, gunshot(), 0.95), (16.94, pop(), 0.4), (17.96, pop(), 0.4), (19.48, pop(), 0.7),
    (20.40, whoosh(0.25), 0.5), (20.62, thud(0.45, 80), 1.0), (20.70, hiss(0.9), 1.0),
    (21.72, pop(), 0.4), (22.10, whoosh(0.25), 0.6), (23.60, thud(0.3, 100), 0.8), (23.88, stamp(), 0.8), (26.22, stamp(), 0.8),
    (27.15, whoosh(1.4), 0.5), (27.18, pop(), 0.4), (28.70, stamp(), 0.8), (30.08, stamp(), 0.8), (31.20, stamp(), 0.8), (31.42, boing(0.4, 150), 0.4),
    (33.40, whoosh(0.2), 0.5), (33.54, click(), 0.9), (33.58, click(), 0.9), (33.56, pop(), 0.6), (35.40, whoosh(0.2), 0.4), (35.44, sad_trombone(), 0.55),
    (35.44, stamp(), 0.6), (36.15, pop(), 0.3), (37.40, boing(0.25, 200, False), 0.3), (37.56, boing(0.4, 260), 0.55), (37.56, stamp(), 0.6),
    (38.38, scratch(0.6), 0.5), (38.40, pop(), 0.3), (40.38, stamp(), 0.8), (42.02, ding(1568), 0.6), (42.02, thud(0.2, 160), 0.4),
    (43.85, whoosh(1.2), 0.45), (44.50, pop(), 0.35), (46.36, pop(), 0.35), (47.30, whoosh(0.35), 0.4), (48.55, whoosh(0.18), 0.6),
    (48.72, thud(0.6, 70), 1.0), (48.72, pop(), 0.6), (49.26, stamp(), 0.8), (49.26, pop(), 0.5),
    (50.10, whoosh(1.3), 0.4), (50.10, pop(), 0.3), (51.70, whoosh(0.2), 0.4), (53.14, ding(2093), 0.5), (54.18, stamp(), 0.8),
    (55.16, ding(2637), 0.35), (55.88, pop(), 0.7), (56.44, boing(0.3, 330), 0.25),
    (58.75, whoosh(0.18), 0.5), (58.90, pop(), 0.5), (59.20, pop(), 0.7), (59.84, pop(), 0.7),
]
for i, (t, s, v) in enumerate(EV):
    put(t, s / (np.abs(s).max() + 1e-6), v * 0.30)
# pisadas da marcha (21,6-23,6): a cada 4 desenhos
for t in np.arange(21.62, 23.6, 4 / 12):
    put(t, thud(0.15, 160), 0.12)
for t in np.arange(12.66, 13.8, 0.33):        # porco mastigando
    put(t, crunch(), 0.25)
yrs = [40.40 + (42.02 - 40.40) * u for u in np.linspace(0, 1, 13)][1:-1]
for t in yrs: put(t, scratch(0.08), 0.15)     # folhas do calendário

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
MS = [(3.67, vine_boom(), 0.9), (15.70, rec_scratch(), 0.7), (20.95, roar(), 0.6), (32.22, dun3(), 0.7), (35.75, gr, 0.8),
      (56.30, rimshot(), 0.8), (60.15, hmm(), 0.6)]
for t, s_, v in MS:
    put(t, s_ / (np.abs(s_).max() + 1e-6), v * 0.32)

mix = vo * 1.0 + mus + fx
st = np.stack([mix, mix], 1)
st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('audio/mix_raw.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'audio/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '44100', 'audio/mix.wav'], check=True)
print('ok')
