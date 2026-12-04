"""Trilha + efeitos do CACHORRO JACK (sintetizados em numpy) + narração -> audio/mix_jack.wav (-14 LUFS, pico < -1 dBTP)."""
import numpy as np, wave, math, subprocess, os
SR = 44100; DUR = 55.9; N = int(SR * DUR)
rng = np.random.default_rng(7)


def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a


vo = rd('vo_jack/narracao.wav')[:N]; vo = np.pad(vo, (0, N - len(vo)))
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



# ---------------- música: caixinha de música + piano em valsa (3/4), 96 bpm, Fá maior: ternura com um pouco de graça ----------------
mus = np.zeros(N)
bpm = 96; beat = 60 / bpm


def pno(f, d, v):
    t = T(d); s_ = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 2.6)
    return v * s_ * np.minimum(1, t / 0.004)


def caixa(f, d, v):
    t = T(d); return v * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3.01 * t)) * np.exp(-t * 4.0) * np.minimum(1, t / 0.002)


prog = [(87.31, 174.61, 220.0), (87.31, 174.61, 220.0), (116.54, 174.61, 233.08), (130.81, 196.0, 261.63), (87.31, 174.61, 220.0), (110.0, 164.81, 220.0), (116.54, 174.61, 233.08), (130.81, 196.0, 261.63)]
mel = [698, 0, 880, 784, 0, 698, 659, 0, 587, 523, 0, 0, 698, 0, 880, 1047, 0, 932, 880, 0, 784, 698, 0, 0]
tt = 0.0; i = 0
while tt < DUR:
    bar = int(i / 3); ch = prog[bar % len(prog)]; b = i % 3; s = int(tt * SR)
    snd = pno(ch[0], beat * 1.5, 0.28) if b == 0 else pno(ch[1], beat * 0.9, 0.10) + pno(ch[2], beat * 0.9, 0.08)
    seg = mus[s:s + len(snd)]; seg += snd[:len(seg)]
    fm = mel[i % len(mel)]
    if fm:
        p = caixa(fm * 2, beat * 1.2, 0.10); seg = mus[s:s + len(p)]; seg += p[:len(seg)]
    tt += beat; i += 1


def gain_curve(t):
    g = np.ones_like(t)
    g[(t > 6.0) & (t < 9.3)] = 0.45                             # o cachorrinho machucado: a música baixa
    m = (t > 45.2) & (t < 49.3)                                  # clímax (velhinho / cantinho vazio): música bem mais suave, com rampa
    g[m] = 0.28 + 0.72 * np.clip(np.minimum((45.6 - t[m]) / 0.4, (t[m] - 48.9) / 0.4), 0, 1)
    g[t > 55.2] = np.clip((55.9 - t[t > 55.2]) / 0.7, 0, 1)
    return g


tt_ = np.arange(N) / SR
mus *= gain_curve(tt_)
_a, _b = int(45.2 * SR), int(49.3 * SR)                         # clímax: timbre mais macio (tira o brilho da caixinha de música)
_x = mus[_a:_b].copy()
for _ in range(3): _x = lp(_x, 0.08)
_w = np.clip(np.minimum((np.arange(_b - _a) / SR) / 0.4, ((_b - _a) / SR - np.arange(_b - _a) / SR) / 0.4), 0, 1)
mus[_a:_b] = _w * _x * 1.6 + (1 - _w) * mus[_a:_b]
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


def bark(f0=520, d=0.16):
    t = T(d); f = f0 * (1 + 0.6 * np.exp(-t * 30)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * lp(noise(d), 0.3)
    return np.tanh(2.5 * x) * env(d, 0.003, 0.05)


def whimper(d=0.7):
    t = T(d); f = 900 + 300 * np.sin(np.pi * t / d) - 250 * t / d
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.04 * np.sin(2 * np.pi * 6 * t))) / SR) * np.sin(np.pi * t / d) ** 2 * 0.7


def whistle(d=0.5, up=True):
    t = T(d); f = 1400 + (900 if up else -500) * (t / d) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 0.6


def step_(): return lp(noise(0.06), 0.25) * env(0.06, 0.001, 0.015)


def patter(): return lp(noise(0.03), 0.4) * env(0.03, 0.001, 0.008) * 0.6


def tick(): return note(3000, 0.03, 'glock', 1.0)


def flapw(): x = lp(noise(0.12), 0.15) * 4; return x * np.sin(np.pi * T(0.12) / 0.12) ** 2


def rip(d=0.35): return (noise(d) - lp(noise(d), 0.5)) * env(d, 0.002, 0.15) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 40 * T(d))))


def lick(): t = T(0.12); return lp(noise(0.12), 0.35) * np.sin(np.pi * t / 0.12) * 0.8


EV = [(0.05, pop(), 0.4), (2.12, stamp(), 0.8), (2.20, bark(560), 0.6), (2.95, ding(2093), 0.3), (3.48, pop(), 0.4), (6.40, whimper(0.8), 0.6), (7.80, whimper(0.6), 0.45),
      (8.56, stamp(), 0.7), (10.20, pop(), 0.4), (10.88, thud(0.15, 120), 0.3), (11.60, rip(0.4), 0.5), (12.10, rip(0.3), 0.4), (12.55, lick(), 0.5), (11.80, stamp(), 0.7),
      (14.12, stamp(), 0.7), (15.22, stamp(), 0.7), (16.40, bark(600), 0.7), (16.60, bark(620), 0.6), (19.54, stamp(), 0.8), (19.60, ding(2637), 0.35),
      (20.82, whoosh(0.3), 0.5), (21.0, bark(580), 0.6), (21.50, thud(0.2, 160), 0.5), (21.70, stamp(), 0.7), (26.36, stamp(), 0.8), (28.3, whoosh(0.5), 0.3),
      (30.32, stamp(), 0.8), (30.40, bark(600), 0.6), (30.55, bark(640), 0.6), (33.42, stamp(), 0.7), (33.42, ding(1760), 0.3), (34.6, pop(), 0.4),
      (36.10, whoosh(0.2), 0.3), (36.90, whistle(0.45), 0.6), (37.30, whistle(0.45, False), 0.5), (38.80, whoosh(0.15), 0.3), (39.10, whoosh(0.15), 0.3),
      (39.42, stamp(), 0.8), (40.20, whimper(0.5), 0.35), (41.28, stamp(), 0.7), (44.82, stamp(), 0.7), (44.82, ding(1397), 0.35), (46.2, whimper(0.4), 0.0),
      (48.10, bark(480, 0.2), 0.5), (48.18, stamp(), 0.7), (49.22, stamp(), 0.7), (51.46, stamp(), 0.8), (52.28, stamp(), 0.8), (52.92, stamp(), 0.7), (52.92, ding(1568), 0.3)]
for t, s_, v in EV:
    put(t, s_ / (np.abs(s_).max() + 1e-6), v * 0.30)
for t in list(np.arange(22.9, 27.6, 0.5)) + list(np.arange(41.0, 45.4, 0.5)):        # passos do carteiro
    put(t, step_(), 0.18)
for t in list(np.arange(22.9, 27.6, 0.19)) + list(np.arange(41.0, 45.4, 0.19)) + list(np.arange(27.7, 30.1, 0.12)):   # patinhas
    put(t, patter(), 0.10)
for t in np.arange(13.1, 15.0, 0.5):                                                  # relógio
    put(t, tick(), 0.10)
for t in np.arange(3.6, 5.6, 0.11):                                                   # pombos
    put(t, flapw(), 0.06)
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
MEMES = _j.load(open('memes_jack.json'))
def aww():
    d = 0.6; t = T(d); f = 520 - 160 * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 0.7 * (1 + 0.2 * np.sin(2 * np.pi * 7 * t))
SOM = dict(hmm=hmm(), boom=vine_boom(), scratch=rec_scratch(), aww=aww())
for m in MEMES:
    s_ = SOM[m['som']]; put(m['t0'] + 0.04, s_ / (np.abs(s_).max() + 1e-6), 0.32 * m.get('v', 0.8))

mix = vo * 1.0 + mus + fx
st = np.stack([mix, mix], 1)
st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('audio/mix_jack_raw.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
import json as _js
_m = subprocess.run(['ffmpeg', '-i', 'audio/mix_jack_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
_m = _js.loads(_m[_m.rindex('{'):_m.rindex('}') + 1])
_af = ('loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,'
       'alimiter=limit=0.83:attack=1:release=40:level=false' % (_m['input_i'], _m['input_tp'], _m['input_lra'], _m['input_thresh'], _m['target_offset']))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'audio/mix_jack_raw.wav', '-af', _af, '-ar', '48000', 'audio/mix_jack.wav'], check=True)   # 2 passadas + limitador: pico real abaixo de -1 dBTP
print('ok')
