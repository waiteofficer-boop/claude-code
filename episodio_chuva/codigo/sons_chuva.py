"""Trilha, efeitos e mixagem do "Cidade da Chuva" (estilo Roblox Reels) (sintetizados, sem direitos autorais; ÁUDIO SEM RUÍDO via audio_limpo):
marimba saltitante com baixo e palmas, chuva tonal sobre quem reclama, trovão, raio, guarda-chuva abrindo, pops dos adesivos, whoosh nos cortes.
Saída: audio_chuva/mix_1922.wav (a normalização -14 LUFS é feita na montagem)."""
import os, json, wave, subprocess
import numpy as np
import audio_limpo as AL   # ÁUDIO SEM RUÍDO (regra geral 17/12)
SR = 44100; rng = np.random.default_rng(50)
os.makedirs('audio_chuva', exist_ok=True)
WORDS = json.load(open('vo_chuva/palavras_final.json'))
MT = json.load(open('vo_chuva/memes_tempos.json'))
TOTAL = 1215 / 30


def T(d): return np.arange(int(d * SR)) / SR


def lp(x, a):
    from scipy.signal import lfilter
    return lfilter([a], [1, a - 1], x)


def hp(x, a): return x - lp(x, a)


def env(d, at=0.005, dc=8.0):
    t = T(d); return (1 - np.exp(-t / at)) * np.exp(-t * dc)


def norm(x, g=1.0): return g * x / (np.max(np.abs(x)) + 1e-9)


def WA(word, depois=0.0):
    for w in WORDS:
        if ''.join(c for c in w['w'].lower() if c.isalpha()) == word and w['s'] >= depois - 1e-6:
            return w['s']
    raise KeyError(word)


def rd(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


# ---------------- efeitos do canal ----------------
def boom():
    t = T(1.2); return norm(np.sin(2 * np.pi * 55 * t * np.exp(-t * 1.5)) * np.exp(-t * 3.5) + lp(rng.standard_normal(len(t)), 0.05) * np.exp(-t * 6) * 0.8)
def whoosh():
    t = T(0.55); n = rng.standard_normal(len(t)); e = np.sin(np.pi * t / 0.55) ** 2
    return norm((lp(n, 0.08) * (1 - t / 0.55) + hp(lp(n, 0.4), 0.1) * (t / 0.55)) * e)
def pop():
    t = T(0.12); return norm(np.sin(2 * np.pi * (900 - 3000 * t) * t) * np.exp(-t * 40))
def ding():
    t = T(1.0); return norm((np.sin(2 * np.pi * 1760 * t) + 0.4 * np.sin(2 * np.pi * 3520 * t) + 0.2 * np.sin(2 * np.pi * 5280 * t)) * np.exp(-t * 4))
def scratch():
    t = T(0.28); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.6 * t)); ph = 2 * np.cumsum(np.pi * f / SR)
    return norm((np.sign(np.sin(ph)) * 0.4 + hp(rng.standard_normal(len(t)), 0.3) * 0.6) * np.exp(-t * 4))
def riser(d=1.0):
    t = T(d); ph = 2 * np.pi * np.cumsum(200 + 1200 * (t / d) ** 2) / SR
    return norm((np.sin(ph) * 0.4 + hp(rng.standard_normal(len(t)), 0.2) * 0.6) * (t / d) ** 2)
def boing():
    t = T(0.6); return norm(np.sin(2 * np.pi * (180 + 90 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)) * t) * np.exp(-t * 5))
def tick():
    t = T(0.05); return norm(hp(rng.standard_normal(len(t)), 0.5) * np.exp(-t * 200) + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 120))


# ---------------- sons da história ----------------
def chiado(d):
    n = rng.standard_normal(int(d * SR)); return norm(hp(n, 0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * T(d))))
def telefone():
    t = T(2.2); on = ((t % 1.1) < 0.4).astype(float)
    return norm((np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * on * (1 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t))))
def lapis(d=1.2):
    n = rng.standard_normal(int(d * SR)); t = T(d); return norm(hp(lp(n, 0.5), 0.15) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 4.5 * t))))
def torcida(d, forte=1.0):
    """multidão SEM ruído branco (audio_limpo.ambiente)"""
    return AL.ambiente(d, SR, 'multidao', 2) * forte
    n = rng.standard_normal(int(d * SR)); t = T(d)
    base = lp(n, 0.03) * 3 + lp(hp(n, 0.04), 0.15)
    ond = 0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * t) + 0.1 * np.sin(2 * np.pi * 1.3 * t)
    return norm(base * ond) * forte
def gol(d=3.0):
    t = T(d); n = rng.standard_normal(len(t))
    sw = np.minimum(1, t / 0.25) * np.exp(-np.maximum(0, t - 1.4) * 1.2)
    voz = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(4, 7) * t)) for f in rng.uniform(380, 900, 40)) / 40
    return norm((lp(n, 0.06) * 2 + hp(lp(n, 0.3), 0.05) + voz * 6) * sw)
def ohhh(d=2.2):
    t = T(d); f = 260 - 70 * t / d
    voz = sum(np.sin(2 * np.pi * np.cumsum(f * rng.uniform(0.85, 1.25)) / SR) for _ in range(30)) / 30
    return norm((lp(voz, 0.1) * 3 + lp(rng.standard_normal(len(t)), 0.05)) * np.sin(np.pi * np.minimum(1, t / d)) ** 0.7)


# ---------------- trilha: marimba saltitante (tom de "cidade de brinquedo") ----------------
def trilha(d):
    bpm = 118; b = 60 / bpm; N = int(d * SR) + SR
    m = np.zeros(N)
    def put(x, t, g=1.0):
        i = int(t * SR)
        if i < N: m[i:i + len(x)] += g * x[:N - i]
    def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
    def marimba(f, dd=0.35):
        t = T(dd); return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 40)) * np.exp(-t * 9)
    def baixo(f):
        t = T(0.3); return np.sin(2 * np.pi * f * t) * np.exp(-t * 7) * (1 - np.exp(-t * 80))
    def palma():
        t = T(0.08); return (np.sin(2 * np.pi * 1900 * t) + np.sin(2 * np.pi * 2700 * t)) * np.exp(-t * 60) * 0.3
    PROG = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [59, 62, 67])]     # C  Am  F  G
    MEL = [72, 76, 79, 76, 77, 74, 72, 74, 76, 72, 69, 72, 74, 71, 67, 71]
    nb = int(d / b / 2) + 1
    for bar in range(nb):
        t0 = bar * 2 * b; bs, ch = PROG[bar % 4]
        put(baixo(hz(bs)), t0, 0.9); put(baixo(hz(bs + 7)), t0 + b, 0.7)
        put(palma(), t0 + b * 0.5, 1); put(palma(), t0 + b * 1.5, 1)
        for kk in range(4): put(marimba(hz(MEL[(bar * 4 + kk) % 16])), t0 + kk * b / 2, 0.22)
        for n in ch: put(marimba(hz(n), 0.25), t0 + b * 0.75, 0.06)
    m = lp(m, 0.55)
    return norm(m[:int(d * SR)]) * 0.9


# ---------------- mixagem ----------------
L = int(TOTAL * SR)
mix = np.zeros(L)


def at(x, t, g=1.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    if i < L: mix[i:i + len(x)] += g * x[:L - i]


vo = rd('vo_chuva/narracao_final.wav')
vo = AL.voz_limpa(vo, SR, WORDS)
vo = norm(vo, 0.85)
at(vo, 0.0, 1.0)

# reações dos memes + scratch (o narrador já espera na pausa)
for m in MT:
    at(scratch(), m['t0'] - 0.05, 0.45)
    at(norm(AL._ff(rd('vo_chuva/reacoes/%s.wav' % m['reacao']), SR, 'highpass=f=85,afftdn=nr=18:nf=-50:tn=1,agate=threshold=0.02:ratio=9:attack=3:release=120'), 0.85), m['t0'] + 0.18, 0.95)
    at(pop(), m['t0'] + 0.02, 0.35)
    at(whoosh(), m['t1'] - 0.12, 0.35)

# trilha com ducking sob a voz; some nos memes; 
mus = trilha(TOTAL)
envv = np.abs(vo[:L]) if len(vo) >= L else np.pad(np.abs(vo), (0, L - len(vo)))
envv = lp(envv, 0.0008); duck = 1 - 0.55 * np.clip(envv / 0.12, 0, 1)
g = np.full(L, 0.28) * duck
t = np.arange(L) / SR
for m in MT:
    g[(t >= m['t0']) & (t < m['t1'])] *= 0.25
mix[:L] += mus[:L] * g

# ---- efeitos ----
WL = json.load(open('vo_chuva/words_linhas.json'))
BY = {}
for w in WL: BY.setdefault(w['line'], []).append(w)
WT = lambda l, i: BY[l][i]['s']
def pingo(p=1800):                                             # gota: pingo tonal curto (sem ruído)
    t = T(0.08); return np.sin(2 * np.pi * np.cumsum(p * (1 + 0.6 * np.exp(-t * 60))) / SR) * np.exp(-t * 45)
def chuva(d, dens):                                            # chuva = muitos pingos tonais espalhados (nada de ruído branco)
    x = np.zeros(int(d * SR)); rg = np.random.default_rng(7)
    for _ in range(int(d * dens)):
        y = pingo(rg.uniform(1300, 2600)) * rg.uniform(0.3, 1.0); i = int(rg.uniform(0, d - 0.1) * SR); x[i:i + len(y)] += y
    return norm(lp(x, 0.6)) * min(1.0, dens / 40)
def trovao(d=1.6):                                             # trovão grave e tonal
    t = T(d); f = 48 + 20 * np.sin(2 * np.pi * 3 * t) * np.exp(-t * 2)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.8) * (1 - np.exp(-t * 20)))
def zap():                                                     # raio: estalo tonal descendo
    t = T(0.35); return norm(np.sin(2 * np.pi * np.cumsum(3000 * np.exp(-t * 14) + 200) / SR) * np.exp(-t * 8))
def abre():                                                    # guarda-chuva abrindo: "fump" + plim
    t = T(0.4); return norm(np.sin(2 * np.pi * np.cumsum(140 + 300 * t) / SR) * np.exp(-t * 9)) + 0.4 * np.sin(2 * np.pi * 1568 * t) * np.exp(-t * 10)
WL = json.load(open('vo_chuva/words_linhas.json'))
BY = {}
for w in WL: BY.setdefault(w['line'], []).append(w)
WT = lambda l, i: BY[l][i]['s']
CHUVAS = [(WT(0, 9), WT(1, 0), 25), (WT(3, 5), WT(4, 0), 12), (WT(4, 7), WT(5, 0), 60), (WT(5, 5), MT[0]['t0'], 45),
          (WT(6, 2), WT(7, 0), 25), (WT(8, 4), WT(11, 0), 25), (WT(11, 5), MT[1]['t0'], 45), (WT(14, 5), MT[2]['t0'], 50),
          (MT[2]['t1'], WT(16, 0), 40), (WT(16, 11), TOTAL, 25)]
for a, b, dens in CHUVAS: at(chuva(b - a, dens), a, 0.22)
at(boom(), 0.0, 0.5)
at(pop(), WT(1, 0), 0.3)
for l, i, g in [(3, 0, 0.35), (4, 0, 0.35), (5, 0, 0.35), (8, 0, 0.3), (8, 4, 0.3), (10, 0, 0.3), (12, 0, 0.35), (13, 0, 0.35), (14, 0, 0.3), (16, 0, 0.4)]:
    at(whoosh(), WT(l, i) - 0.12, g)
for l in (2, 7):                                               # refrão "que calor": um pop por batida
    for i in (0, 2, 4): at(pop(), WT(l, i), 0.35)
at(ding(), WT(3, 5), 0.3); at(trovao(1.2), WT(4, 7), 0.5); at(pop(), WT(6, 7), 0.35)
at(trovao(1.8), WT(5, 5), 0.45); at(boom(), WT(5, 8), 0.5)
at(ding(), WT(9, 0), 0.35); at(ding(), WT(10, 3), 0.35); at(pop(), WT(8, 8), 0.3); at(pop(), WT(10, 1), 0.3)
at(riser(0.8), WT(11, 8) - 0.8, 0.3); at(zap(), WT(11, 8), 0.55); at(trovao(1.4), WT(11, 8) + 0.05, 0.6)
at(riser(1.0), WT(14, 5) - 1.0, 0.3); at(abre(), WT(14, 5), 0.6); at(boom(), WT(14, 5), 0.35)
at(pop(), WT(15, 1), 0.4); at(boing(), TOTAL - 0.6, 0.3)

mix = np.clip(mix / (np.max(np.abs(mix)) + 1e-9) * 0.95, -1, 1)
w = wave.open('audio_chuva/mix_chuva.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
ok_, rel = AL.checar(vo[:L], mix, SR, WORDS, livres=[(m['t0'] - 0.1, m['t1'] + 0.1) for m in MT])
print('ok', TOTAL, '|', rel)
