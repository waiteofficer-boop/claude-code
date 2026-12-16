"""Trilha e ambientes do 2100 sintetizados aqui (sem direitos autorais): trilha leve 'futuro' (piano elétrico + arpejo + batida macia),
vento (rua vazia), ondas (praia), grilos (noite), splash (água no pé)."""
import numpy as np, wave
SR = 44100; rng = np.random.default_rng(21)
def wr(f, x):
    x = np.clip(x / (np.max(np.abs(x)) + 1e-9) * 0.9, -1, 1)
    w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
def T(d): return np.arange(int(d * SR)) / SR
def lp(x, a):
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def ep(f, d, v=1.0):                                     # piano elétrico (FM leve)
    t = T(d); m = np.sin(2 * np.pi * f * 1.0 * t) * 1.2 * np.exp(-t * 3)
    return v * np.sin(2 * np.pi * f * t + m) * np.exp(-t * 1.6) * (1 - np.exp(-t * 200))
BPM = 92; b = 60 / BPM; N = int(48 * b * SR)            # 12 compassos de 4 tempos
mus = np.zeros(N + SR)
def put(x, t, g=1.0):
    i = int(t * SR); mus[i:i + len(x)] += g * x[:len(mus) - i]
A4 = 440.0
def hz(n): return A4 * 2 ** ((n - 69) / 12)
PROG = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]   # Cmaj7 Am7 Fmaj7 G7
for bar in range(12):
    ch = PROG[bar % 4]; t0 = bar * 4 * b
    for n in ch: put(ep(hz(n), 4 * b, 0.22), t0)
    put(ep(hz(ch[0] - 24), 4 * b, 0.35), t0)
    for k in range(8):                                   # arpejo "futuro" (colcheias)
        n = ch[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12
        put(np.sin(2 * np.pi * hz(n) * T(b / 2)) * np.exp(-T(b / 2) * 9) * 0.10, t0 + k * b / 2)
    for k in range(4):                                   # batida macia
        kick = np.sin(2 * np.pi * 60 * T(0.25) * np.exp(-T(0.25) * 8)) * np.exp(-T(0.25) * 12)
        if k in (0, 2): put(kick, t0 + k * b, 0.55)
        hat = (rng.standard_normal(int(0.04 * SR)) - lp(rng.standard_normal(int(0.04 * SR)), 0.4)) * np.exp(-T(0.04) * 90)
        put(hat, t0 + k * b + b / 2, 0.12)
wr('audio2100/trilha.wav', mus)
# vento (rua vazia)
d = 6.0; n = rng.standard_normal(int(d * SR)); wr('audio2100/vento.wav', lp(n, 0.02) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * T(d))) * np.sin(np.pi * T(d) / d))
# ondas
d = 9.0; n = rng.standard_normal(int(d * SR)); env = 0.35 + 0.65 * np.sin(np.pi * ((T(d) * 0.28) % 1)) ** 2
wr('audio2100/ondas.wav', (lp(n, 0.08) * 0.7 + (n - lp(n, 0.5)) * 0.15) * env)
# grilos (noite)
d = 2.0; t = T(d); g = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0.3) * (((t * 1.6) % 1) < 0.35)
wr('audio2100/grilos.wav', g * 0.5)
# splash
d = 0.7; n = rng.standard_normal(int(d * SR)); wr('audio2100/splash.wav', (n - lp(n, 0.3)) * np.exp(-T(d) * 6) + lp(n, 0.1) * np.exp(-T(d) * 4))
print('ok', len(mus) / SR)
