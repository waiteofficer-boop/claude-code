"""Trilha e sons do 1926 sintetizados aqui (sem direitos autorais): piano ragtime com 'cara de disco antigo', chiado de rádio AM,
sino do bonde, tosse, chute na bola, grilos (noite de hoje reaproveitada do 2100)."""
import numpy as np, wave
SR = 44100; rng = np.random.default_rng(26)
def wr(f, x):
    x = np.clip(x / (np.max(np.abs(x)) + 1e-9) * 0.9, -1, 1)
    w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
def T(d): return np.arange(int(d * SR)) / SR
def lp(x, a):
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def pno(f, d, v=1.0):
    t = T(d); return v * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 3.2) * (1 - np.exp(-t * 300))
def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
BPM = 112; b = 60 / BPM; N = int(32 * b * SR)
mus = np.zeros(N + SR)
def put(x, t, g=1.0):
    i = int(t * SR); mus[i:i + len(x)] += g * x[:len(mus) - i]
PROG = [(48, [64, 67, 72]), (43, [62, 65, 71]), (48, [64, 67, 72]), (45, [64, 69, 72]), (41, [65, 69, 72]), (43, [62, 67, 71]), (48, [64, 67, 72]), (43, [62, 65, 71])]
MEL = [76, 79, 81, 79, 76, 74, 72, 74, 76, 76, 79, 84, 83, 81, 79, 77]
for bar in range(8):
    bass, ch = PROG[bar]; t0 = bar * 4 * b
    for k in range(4):                                    # stride: baixo nos tempos 1 e 3, acorde nos 2 e 4
        if k % 2 == 0: put(pno(hz(bass - (12 if k == 2 else 0)), b * 0.9, 0.55), t0 + k * b)
        else:
            for n in ch: put(pno(hz(n - 12), b * 0.8, 0.22), t0 + k * b)
    for j in range(2):                                    # melodia sincopada
        n = MEL[(bar * 2 + j) % len(MEL)]
        put(pno(hz(n), b * 0.9, 0.30), t0 + j * 2 * b); put(pno(hz(n + 2), b * 0.45, 0.22), t0 + j * 2 * b + 1.5 * b)
mus = lp(mus, 0.25) - lp(mus, 0.01)                       # banda estreita (disco/rádio antigo)
crack = np.zeros_like(mus); idx = rng.integers(0, len(mus), 900); crack[idx] = rng.uniform(-0.6, 0.6, 900)
mus = mus + lp(crack, 0.5) * 0.4 + rng.standard_normal(len(mus)) * 0.004
wr('audio1926/trilha.wav', mus)
d = 3.0; n = rng.standard_normal(int(d * SR)); wr('audio1926/chiado.wav', (n - lp(n, 0.2)) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * T(d))))
t = T(1.2); s = np.zeros(len(t))
for k, t0 in enumerate((0.0, 0.25)):                      # dlim-dlim do bonde
    i = int(t0 * SR); tt = t[:len(t) - i]; s[i:] += (np.sin(2 * np.pi * 1320 * tt) + 0.6 * np.sin(2 * np.pi * 2640 * tt) + 0.3 * np.sin(2 * np.pi * 3960 * tt)) * np.exp(-tt * 5)
wr('audio1926/sino_bonde.wav', s)
d = 0.35; n = rng.standard_normal(int(d * SR)); wr('audio1926/tosse.wav', lp(n, 0.25) * np.exp(-T(d) * 9) + np.sin(2 * np.pi * 180 * T(d)) * np.exp(-T(d) * 14) * 0.5)
d = 0.2; wr('audio1926/chute.wav', np.sin(2 * np.pi * 90 * T(d) * np.exp(-T(d) * 6)) * np.exp(-T(d) * 18) + lp(rng.standard_normal(int(d * SR)), 0.3) * np.exp(-T(d) * 40))
d = 5.0; n = rng.standard_normal(int(d * SR)); wr('audio1926/rua.wav', lp(n, 0.03) * 0.8 + (n - lp(n, 0.6)) * 0.03)
print('ok', len(mus) / SR)
