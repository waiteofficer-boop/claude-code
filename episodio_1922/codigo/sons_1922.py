"""Trilha, efeitos e mixagem do 1922 (sintetizados, sem direitos autorais; ÁUDIO SEM RUÍDO via audio_limpo):
maxixe/choro de banda (tuba, cavaquinho, flauta), multidão tonal, picareta do desmonte, assobio de sintonia do rádio, ópera ao longe.
Saída: audio1922/mix_1922.wav (a normalização -14 LUFS é feita na montagem)."""
import os, json, wave, subprocess
import numpy as np
import audio_limpo as AL   # ÁUDIO SEM RUÍDO (regra geral 17/12)
SR = 44100; rng = np.random.default_rng(50)
os.makedirs('audio1922', exist_ok=True)
WORDS = json.load(open('vo_1922/palavras_final.json'))
MT = json.load(open('vo_1922/memes_tempos.json'))
TOTAL = 54.2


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


# ---------------- trilha: maxixe/choro de banda (1922) ----------------
def trilha(d):
    bpm = 112; b = 60 / bpm; N = int(d * SR) + SR
    m = np.zeros(N)
    def put(x, t, g=1.0):
        i = int(t * SR)
        if i < N: m[i:i + len(x)] += g * x[:N - i]
    def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
    def cav(f, dd=0.25):
        t = T(dd); x = sum(np.sin(2 * np.pi * f * k * t) * (0.55 ** k) for k in range(1, 6)); return x * np.exp(-t * 9) * (1 - np.exp(-t * 500))
    def tuba(f):
        t = T(0.4); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4) * (1 - np.exp(-t * 60))
    def flauta(f, dd):
        t = T(dd); v = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
        return (np.sin(2 * np.pi * np.cumsum(f * v) / SR) + 0.15 * np.sin(4 * np.pi * np.cumsum(f * v) / SR)) * np.minimum(1, t / 0.03) * np.exp(-t * 1.5)
    def madeira():
        t = T(0.05); return np.sin(2 * np.pi * 1450 * t) * np.exp(-t * 90) * 0.6
    PROG = [(43, [55, 59, 62]), (38, [54, 57, 60]), (38, [54, 57, 60]), (43, [55, 59, 62])]   # G  D7  D7  G
    MEL = [79, 78, 76, 74, 76, 78, 79, 81, 78, 76, 74, 72, 74, 76, 78, 74]
    nb = int(d / b / 2) + 1
    for bar in range(nb):
        t0 = bar * 2 * b; bass, ch = PROG[bar % 4]
        put(tuba(hz(bass - 12)), t0, 0.8); put(tuba(hz(bass - 5)), t0 + b, 0.6)
        for s_ in (0.5, 1.25, 1.5):                                 # síncope do maxixe
            for n in ch: put(cav(hz(n + 12)), t0 + s_ * b, 0.07)
        for k in range(4): put(madeira(), t0 + k * b / 2, 0.10 if k % 2 else 0.14)
        for k in range(2):
            put(flauta(hz(MEL[(bar * 2 + k) % 16]), b * 0.95), t0 + k * b, 0.10)
    m = lp(m, 0.45)
    return norm(m[:int(d * SR)]) * 0.9


# ---------------- mixagem ----------------
L = int(TOTAL * SR)
mix = np.zeros(L)


def at(x, t, g=1.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    if i < L: mix[i:i + len(x)] += g * x[:L - i]


vo = rd('vo_1922/narracao_final.wav')
vo = AL.voz_limpa(vo, SR, WORDS)
vo = norm(vo, 0.85)
at(vo, 0.0, 1.0)

# reações dos memes + scratch (o narrador já espera na pausa)
for m in MT:
    at(scratch(), m['t0'] - 0.05, 0.45)
    at(norm(AL._ff(rd('vo_1922/reacoes/%s.wav' % m['reacao']), SR, 'highpass=f=85,afftdn=nr=18:nf=-50:tn=1,agate=threshold=0.02:ratio=9:attack=3:release=120'), 0.85), m['t0'] + 0.18, 0.95)
    at(pop(), m['t0'] + 0.02, 0.35)
    at(whoosh(), m['t1'] - 0.12, 0.35)

# trilha com ducking sob a voz; some nos memes; escurece no Maracanaço
mus = trilha(TOTAL)
envv = np.abs(vo[:L]) if len(vo) >= L else np.pad(np.abs(vo), (0, L - len(vo)))
envv = lp(envv, 0.0008); duck = 1 - 0.55 * np.clip(envv / 0.12, 0, 1)
g = np.full(L, 0.28) * duck
t = np.arange(L) / SR
for m in MT:
    g[(t >= m['t0']) & (t < m['t1'])] *= 0.25
mix[:L] += mus[:L] * g

# ---- efeitos por plano ----
def picareta():
    t = T(0.18); return norm(np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 40) + 0.5 * np.sin(2 * np.pi * 2900 * t) * np.exp(-t * 70))
def desliza():                                                     # terra caindo (grave, tonal)
    t = T(1.2); return norm(np.sin(2 * np.pi * np.cumsum(70 - 30 * t) / SR) * np.exp(-t * 2.5) * (1 - np.exp(-t * 30)))
def sintonia(d=0.9):                                               # assobio de sintonizar o rádio (tom que varre)
    t = T(d); f = 900 + 700 * np.sin(2 * np.pi * 1.3 * t); return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2)
def opera(d=2.6):                                                  # soprano ao longe (tom com vibrato)
    t = T(d); notas = [72, 76, 79, 77]; f = np.zeros(len(t))
    for i, n in enumerate(notas): f[int(i * len(t) / 4):] = 440 * 2 ** ((n - 69) / 12)
    v = f * (1 + 0.012 * np.sin(2 * np.pi * 5.8 * t)); ph = 2 * np.pi * np.cumsum(v) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    return norm(lp(x, 0.3) * np.sin(np.pi * t / d) ** 0.6)
def vento(d, g=1.0):
    return AL.ambiente(d, SR, 'vento', 1) * g
at(boom(), 0.0, 0.7)
at(whoosh(), WA('e', 1.0) - 0.15, 0.5); at(boom(), WA('mil') + 0.5, 0.5); at(pop(), WA('mil') + 0.55, 0.4)
at(vento(WA('pra') - WA('cê')), WA('cê'), 0.06)
at(whoosh(), WA('é', 7.5) - 0.15, 0.4); at(ding(), WA('cem'), 0.35)
at(torcida(MT[0]['t0'] - WA('pra'), 0.6), WA('pra'), 0.07)
at(riser(0.8), WA('gigante') - 0.8, 0.3); at(boom(), WA('gigante'), 0.45)
at(whoosh(), WA('com', 14.0) - 0.15, 0.4); at(pop(), WA('morro'), 0.4)
for k in range(8): at(picareta(), WA('derrubaram') + 0.1 + k * 0.28, 0.14)
at(desliza(), WA('castelo') + 0.1, 0.35)
at(whoosh(), WA('aí') - 0.15, 0.4); at(torcida(WA('dele') - WA('aí'), 0.6), WA('aí'), 0.08)
at(sintonia(0.8), WA('dele') - 0.2, 0.18); at(boom(), WA('nenhum'), 0.4)
at(whoosh(), WA('é', 31.0) - 0.15, 0.4); at(ding(), WA('primeira'), 0.35)
at(ding(), WA('oitenta'), 0.3); at(sintonia(1.2), WA('som') - 0.1, 0.16)
at(whoosh(), WA('à') - 0.15, 0.4); at(opera(2.6), WA('à') + 0.1, 0.10)
at(ding(), WA('seguinte'), 0.3)
at(whoosh(), MT[3]['t1'] - 0.1, 0.4); at(pop(), WA('comenta'), 0.4); at(boing(), WA('porque') + 0.3, 0.35)

mix = np.clip(mix / (np.max(np.abs(mix)) + 1e-9) * 0.95, -1, 1)
w = wave.open('audio1922/mix_1922.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
ok_, rel = AL.checar(vo[:L], mix, SR, WORDS, livres=[(m['t0'] - 0.1, m['t1'] + 0.1) for m in MT])
print('ok', TOTAL, '|', rel)
