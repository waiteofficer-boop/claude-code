"""Trilha + efeitos do STATION JIM (Slough, 1894-1896), sintetizados em numpy, + narração -> audio/mix_jim.wav (-14 LUFS, pico < -1 dBTP).
Trilha: piano de saloon vitoriano (ragtime, Sol maior) nas cenas 3-14; para SECO na 15 (só vapor e relógio); volta como caixinha de música nas 16-17.
O PLIM da moeda é o mesmo nas cenas 1, 7 e 16 (assinatura do episódio)."""
import numpy as np, wave, math, subprocess, os
SR = 44100; DUR = 67.90; N = int(SR * DUR)
rng = np.random.default_rng(7)


def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a


vo = rd('vo_jim/narracao.wav')[:N]; vo = np.pad(vo, (0, N - len(vo)))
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




import json as _jw
_W = _jw.load(open('vo_jim/palavras.json'))
def Wt(word, n=0):
    k = 0
    for w_ in _W:
        if ''.join(c for c in w_['w'].lower() if c.isalpha()) == word:
            if k == n: return w_['s']
            k += 1
T_SALOON0, T_SALOON1 = 6.39, 56.10              # cenas 3-14
T_CAIXA0 = 61.0                                  # cenas 16-17
mus = np.zeros(N)


def pno(f, d, v):
    t = T(d); s_ = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t) + 0.1 * np.sin(8 * np.pi * f * t)) * np.exp(-t * 3.2)
    det = np.sin(2 * np.pi * f * 1.004 * t) * np.exp(-t * 3.2) * 0.35                 # piano de bar levemente desafinado
    return v * (s_ + det) * np.minimum(1, t / 0.003)


def caixa(f, d, v):
    t = T(d); return v * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3.01 * t)) * np.exp(-t * 4.0) * np.minimum(1, t / 0.002)


# ragtime: baixo-acorde (oom-pah) + melodia sincopada, 112 bpm
bpm = 112; beat = 60 / bpm
prog = [(98.0, (196.0, 246.94, 293.66)), (98.0, (196.0, 246.94, 293.66)), (130.81, (261.63, 329.63, 392.0)), (98.0, (196.0, 246.94, 293.66)),
        (146.83, (293.66, 369.99, 440.0)), (146.83, (293.66, 369.99, 440.0)), (98.0, (196.0, 246.94, 293.66)), (146.83, (293.66, 369.99, 440.0))]
mel = [784, 0, 659, 784, 880, 0, 784, 659, 587, 0, 494, 587, 659, 587, 523, 0, 784, 0, 988, 880, 784, 659, 587, 0, 587, 659, 740, 880, 784, 0, 0, 0]
tt = T_SALOON0; i = 0
while tt < T_SALOON1:
    bar = i // 4; b = i % 4; bas, ch = prog[bar % len(prog)]; s = int(tt * SR)
    snd = pno(bas if b % 2 == 0 else bas * 1.5, beat * 0.9, 0.30) if b % 2 == 0 else sum(pno(f, beat * 0.6, 0.10) for f in ch)
    seg = mus[s:s + len(snd)]; seg += snd[:len(seg)]
    for half in (0, 1):
        fm = mel[(i * 2 + half) % len(mel)]
        if fm:
            p = pno(fm, beat * 0.5, 0.12); s2 = int((tt + half * beat / 2 + (0.03 if half else 0)) * SR); seg2 = mus[s2:s2 + len(p)]; seg2 += p[:len(seg2)]
    tt += beat; i += 1
# hook e apresentação (0-6,39): só um sininho de caixinha de música, bem baixo
for k, f in enumerate((1568, 1319, 1175, 1319)):
    p = caixa(f, 0.8, 0.05); s = int((0.3 + k * 1.1) * SR); seg = mus[s:s + len(p)]; seg += p[:len(seg)]
# caixinha de música (16-17): a mesma melodia, lenta e delicada
mel2 = [784, 659, 587, 659, 784, 880, 784, 0, 659, 587, 494, 587, 659, 0, 0, 0]
tt = T_CAIXA0 + 0.2; i = 0
while tt < DUR - 0.4:
    fm = mel2[i % len(mel2)]
    if fm:
        p = caixa(fm * 2, 0.9, 0.12); s = int(tt * SR); seg = mus[s:s + len(p)]; seg += p[:len(seg)]
    tt += 0.36; i += 1
tt_ = np.arange(N) / SR
g = np.ones(N)
g[(tt_ > T_SALOON1 - 0.25) & (tt_ < T_SALOON1)] = np.clip((T_SALOON1 - tt_[(tt_ > T_SALOON1 - 0.25) & (tt_ < T_SALOON1)]) / 0.25, 0, 1)
g[tt_ >= T_SALOON1] = 1.0
g[tt_ > DUR - 0.5] = np.clip((DUR - tt_[tt_ > DUR - 0.5]) / 0.5, 0, 1)
mus *= g
e = np.sqrt(np.convolve(vo ** 2, np.ones(2205) / 2205, 'same'))
duck = 1 - 0.55 * np.clip(e / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(4410) / 4410, 'same')
mus *= duck * 0.38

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


def baa():
    d = 0.7; t = T(d); f = 330 * (1 + 0.06 * np.sin(2 * np.pi * 22 * t)) * (1 - 0.15 * t / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR) + 0.3 * lp(noise(d), 0.3)
    return np.tanh(1.5 * x) * np.sin(np.pi * t / d) ** 0.8
def wind(d):
    x = lp(noise(d), 0.02) * 6; return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * T(d)))
def shepherd_whistle():
    out = np.zeros(int(SR * 0.9))
    a_ = whistle(0.35, True); out[:len(a_)] += a_
    b_ = whistle(0.35, False); out[int(0.42 * SR):int(0.42 * SR) + len(b_)] += b_
    return out
def thump(): return lp(noise(0.12), 0.08) * env(0.12, 0.002, 0.04) * 5

def plim_moeda():                                 # ASSINATURA: moeda caindo na caixa (o mesmo som nas cenas 1, 7 e 16)
    out = np.zeros(int(SR * 0.9))
    for k, (a, f) in enumerate(((0.0, 2637), (0.06, 3136), (0.16, 2637))):
        s_ = note(f, 0.7, 'glock', 1.0 - 0.3 * k); out[int(a * SR):int(a * SR) + len(s_)] += s_
    out[:int(0.03 * SR)] += noise(0.03) * env(0.03, 0.0005, 0.004) * 0.6
    return out
def steam(d=1.2): x = noise(d) - lp(noise(d), 0.6); return x * env(d, 0.05, d * 0.6) * 0.8
def train_whistle(d=1.1):
    t = T(d); return sum(np.sin(2 * np.pi * f * t) for f in (440, 554, 659)) * np.minimum(1, t / 0.08) * np.clip((d - t) / 0.2, 0, 1) * 0.5
def chuff():
    out = np.zeros(int(SR * 2.2))
    for k in range(8):
        s_ = (noise(0.18) - lp(noise(0.18), 0.5)) * env(0.18, 0.005, 0.06); out[int(k * 0.26 * SR):int(k * 0.26 * SR) + len(s_)] += s_ * (1 - k / 10)
    return out
def rain(d): x = noise(d) - lp(noise(d), 0.7); return x * 0.35
def match_strike():
    x = (noise(0.25) - lp(noise(0.25), 0.4)) * env(0.25, 0.002, 0.08); y = 0.5 * lp(noise(0.4), 0.2) * env(0.4, 0.05, 0.25); y[:len(x)] += x; return y
def fsss(d=0.6): x = noise(d) - lp(noise(d), 0.5); return x * np.exp(-T(d) * 4) * 0.8
def growl(d=0.6):
    t = T(d); x = np.sin(2 * np.pi * np.cumsum(95 + 25 * np.sin(2 * np.pi * 23 * t)) / SR) + 0.7 * lp(noise(d), 0.2)
    return np.tanh(3 * x) * env(d, 0.03, 0.3)
def coins(d=2.0):
    out = np.zeros(int(SR * d)); r = np.random.default_rng(3)
    for k in range(70):
        a = r.uniform(0, d - 0.3); f = r.uniform(2200, 4200)
        s_ = note(f, 0.25, 'glock', r.uniform(0.2, 0.6)); out[int(a * SR):int(a * SR) + len(s_)] += s_
    return out
def register():
    out = np.zeros(int(SR * 1.0)); s_ = ding(2093); out[:len(s_)] += s_
    k_ = noise(0.08) * env(0.08, 0.001, 0.02); out[int(0.12 * SR):int(0.12 * SR) + len(k_)] += k_ * 0.8
    return out
def clock_tick(d):
    out = np.zeros(int(SR * d))
    for k in range(int(d)):
        s_ = note(2400, 0.05, 'glock', 0.5); out[int(k * SR):int(k * SR) + len(s_)] += s_
    return out
def crowd(d):
    x = lp(noise(d), 0.03) * 4; return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * T(d)))
def fanfarra():
    out = np.zeros(int(SR * 0.9))
    for k, (a, f) in enumerate(((0.0, 392), (0.12, 523), (0.24, 659), (0.36, 784))):
        d_ = 0.45 if k == 3 else 0.14; t = T(d_); s_ = np.tanh(2 * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t))) * env(d_, 0.01, 0.2)
        out[int(a * SR):int(a * SR) + len(s_)] += s_
    return out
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
def aww():
    d = 0.6; t = T(d); f = 520 - 160 * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 0.7 * (1 + 0.2 * np.sin(2 * np.pi * 7 * t))

TC1 = Wt('trabalhando') + 0.45
TC7 = Wt('moeda') + 0.55
TC16 = 61.0 + 1.3 + 0.85
STAMPS = [Wt('trabalhando'), Wt('jim'), Wt('latia'), Wt('sentar'), Wt('pedir', 1), Wt('morto'), Wt('andando'), Wt('prata'), Wt('hoje', 1)]
POPS = [0.25, Wt('mil', 1), Wt('uniforme'), Wt('viúvas'), Wt('paddington'), Wt('windsor'), Wt('novembro')]
import jm_planos as _C
CUTS = [_C.SH[k].t0 for k in _C.ORDEM[1:]] + [_C.SH[k].t0 + c / 24.0 for k in _C.ORDEM for c in _C.SH[k].cuts]
EV = [(t, stamp(), 0.8) for t in STAMPS] + [(t, pop(), 0.45) for t in POPS] + [(t, whoosh(0.25), 0.35) for t in CUTS]
EV += [(TC1, plim_moeda(), 0.9), (TC7, plim_moeda(), 0.9), (TC16, plim_moeda(), 0.9),

       (5.14 + 0.42 + 0.29, click(), 0.6), (5.14 + 0.42 + 0.53, click(), 0.6),                    # toc toc no vidro
       (Wt('trem') - 0.2, train_whistle(), 0.6), (Wt('trem'), chuff(), 0.5), (Wt('trem') + 0.5, steam(1.5), 0.35),
       (Wt('fósforo') - 0.1, match_strike(), 0.7), (Wt('rosnando') + 0.35, fsss(), 0.7),
       (Wt('caixinha', 1) - 0.1, coins(2.2), 0.5), (Wt('duzentas') + 1.2, register(), 0.6),
       (Wt('recusou') + 0.05, hmm(), 0.4), (Wt('jim', 1) + 0.6, bark(400, 0.12), 0.25)]
for t, s_, v in EV:
    if t is None: continue
    put(t, s_ / (np.abs(s_).max() + 1e-6), v * 0.30)
put(6.39, rain(6.65), 0.06)                                                             # chuva fina no flashback
put(0.0, crowd(6.4), 0.05); put(20.69, crowd(3.5), 0.06); put(61.0, crowd(3.1), 0.05)  # murmúrio da estação
put(56.10, steam(4.9), 0.10); put(56.10, clock_tick(4.9), 0.18)                       # cena 15: só vapor e relógio
for t in list(np.arange(5.14, 5.56, 0.2)) + list(np.arange(61.0, 62.3, 0.45)):          # passos
    put(t, step_(), 0.16)
for t in list(np.arange(20.69, 23.9, 0.16)) + list(np.arange(43.83, 45.3, 0.2)) + list(np.arange(36.97, 38.8, 0.15)):   # patinhas do Jim
    put(t, patter(), 0.10)
MEMES = _jw.load(open('memes_jim.json'))
SJ = '../sons_jim/'
SOM = dict(aww=aww())
for m_ in MEMES:                                                  # som do meme (licença livre: Mixkit) + scratch 0,05 s antes
    if m_['som'] == 'aww':
        s_ = SOM['aww']
    else:
        s_ = mp3(SJ + m_['som'] + '.mp3')[:int(SR * (m_['t1'] - m_['t0']))]
        s_ = s_ * np.minimum(1, (len(s_) - np.arange(len(s_))) / (0.15 * SR))
    put(m_['t0'] - 0.05, rec_scratch() / (np.abs(rec_scratch()).max() + 1e-6), 0.20)
    put(m_['t0'] + 0.02, s_ / (np.abs(s_).max() + 1e-6), 0.55)
# latido de verdade (Mixkit "Dog barking twice", só o 1º latido) no AU! e no cartão final; rosnado de verdade no fósforo; choro do filhote
_lat = mp3(SJ + 'mk_1.mp3')[:int(0.6 * SR)]; _lat = _lat / (np.abs(_lat).max() + 1e-6)
put(Wt('latia') - 0.07, _lat, 0.75); put(67.0 - 0.03, _lat, 0.75)
_gr = mp3(SJ + 'mk_56.mp3')[int(0.28 * SR):int(1.25 * SR)]; _gr = _gr / (np.abs(_gr).max() + 1e-6) * np.minimum(1, (len(_gr) - np.arange(len(_gr))) / (0.15 * SR))
put(Wt('rosnando') - 0.12, _gr, 0.55)
_wh = mp3(SJ + 'mk_467.mp3')[:int(1.6 * SR)]; _wh = _wh / (np.abs(_wh).max() + 1e-6) * np.minimum(1, (len(_wh) - np.arange(len(_wh))) / (0.2 * SR))
put(Wt('filhotinho') + 0.3, _wh, 0.30)
_cn = mp3(SJ + 'mk_1993.mp3'); _cn = _cn / (np.abs(_cn).max() + 1e-6)
for k_ in range(3): put(Wt('caixinha', 1) + 0.2 + 0.45 * k_, _cn, 0.35)

mix = vo * 1.0 + mus + fx
st = np.stack([mix, mix], 1)
st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('audio/mix_jim_raw.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
import json as _js
_m = subprocess.run(['ffmpeg', '-i', 'audio/mix_jim_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
_m = _js.loads(_m[_m.rindex('{'):_m.rindex('}') + 1])
_af = ('loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,'
       'alimiter=limit=0.83:attack=1:release=40:level=false' % (_m['input_i'], _m['input_tp'], _m['input_lra'], _m['input_thresh'], _m['target_offset']))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'audio/mix_jim_raw.wav', '-af', _af, '-ar', '48000', 'audio/mix_jim.wav'], check=True)   # 2 passadas + limitador: pico real abaixo de -1 dBTP
print('ok')
