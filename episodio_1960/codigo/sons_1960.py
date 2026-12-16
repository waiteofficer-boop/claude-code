"""Trilha, efeitos e mixagem do 1960 (tudo sintetizado aqui, sem direitos autorais):
marchinha/samba de rádio (cavaquinho, surdo, pandeiro, metais), chiado de rádio, torcida (ambiente, GOL, 'ohhh' e silêncio),
telefone, lápis na caderneta, tique do relógio, e os efeitos do estilo do canal (boom, whoosh, pop, ding, scratch, riser, boing).
Saída: audio1960/mix_1960.wav (a normalização -14 LUFS é feita na montagem)."""
import os, json, wave, subprocess
import numpy as np
SR = 44100; rng = np.random.default_rng(50)
os.makedirs('audio1960', exist_ok=True)
WORDS = json.load(open('vo_1960/palavras_final.json'))
MT = json.load(open('vo_1960/memes_tempos.json'))
TOTAL = 61.1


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
    """multidão: ruído grave e ondulante + 'vozes' (formantes)"""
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


# ---------------- trilha: bossa nova (1960) ----------------
def trilha(d):
    bpm = 132; b = 60 / bpm; N = int(d * SR) + SR
    m = np.zeros(N)
    def put(x, t, g=1.0):
        i = int(t * SR)
        if i < N: m[i:i + len(x)] += g * x[:N - i]
    def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
    def viol(f, dd=0.5):
        t = T(dd); x = sum(np.sin(2 * np.pi * f * k * t) * (0.6 ** k) for k in range(1, 6)); return x * np.exp(-t * 4.5) * (1 - np.exp(-t * 400))
    def baixo(f):
        t = T(0.6); return np.sin(2 * np.pi * f * t) * np.exp(-t * 3) * (1 - np.exp(-t * 200))
    def chocalho():
        t = T(0.05); return hp(rng.standard_normal(len(t)), 0.5) * np.exp(-t * 80)
    PROG = [(48, [52, 55, 59, 62]), (50, [53, 57, 60, 64]), (43, [53, 57, 59, 64]), (48, [52, 55, 59, 64])]   # Cmaj7 Dm7 G7 Cmaj7(9)
    nb = int(d / b / 4) + 1
    for bar in range(nb):
        t0 = bar * 4 * b; bass, ch = PROG[bar % 4]
        put(baixo(hz(bass - 12)), t0, 0.7); put(baixo(hz(bass - 5)), t0 + 2 * b, 0.6)
        for s_ in (0, 1.5, 3, 4.5, 6):                                # batida da bossa (colcheias sincopadas)
            for n in ch: put(viol(hz(n), 0.45), t0 + s_ * b / 2, 0.08)
        for k in range(8): put(chocalho(), t0 + k * b / 2, 0.10 if k % 2 else 0.16)
    m = lp(m, 0.45)
    return norm(m[:int(d * SR)]) * 0.9


# ---------------- mixagem ----------------
L = int(TOTAL * SR)
mix = np.zeros(L)


def at(x, t, g=1.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    if i < L: mix[i:i + len(x)] += g * x[:L - i]


vo = rd('vo_1960/narracao_final.wav')
vo_f = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0', '-af',
                       'highpass=f=85,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=3.5,highshelf=f=9000:g=2,acompressor=threshold=-18dB:ratio=3.5:attack=5:release=80,alimiter=limit=0.9',
                       '-f', 'f32le', '-'], input=vo.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
vo = np.frombuffer(vo_f, np.float32)
vo = norm(vo, 0.85)
at(vo, 0.0, 1.0)

# reações dos memes + scratch (o narrador já espera na pausa)
for m in MT:
    at(scratch(), m['t0'] - 0.05, 0.45)
    at(norm(rd('vo_1960/reacoes/%s.wav' % m['reacao']), 0.85), m['t0'] + 0.18, 0.95)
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
def vento(d, g=1.0):
    n = rng.standard_normal(int(d * SR)); t = T(d); return norm(lp(n, 0.02) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) + hp(lp(n, 0.2), 0.05) * 0.3) * g
def martelo():
    t = T(0.12); return norm(np.sin(2 * np.pi * 900 * t) * np.exp(-t * 60) + lp(rng.standard_normal(len(t)), 0.4) * np.exp(-t * 80))
at(boom(), 0.0, 0.7)
at(whoosh(), WA('e', 1.0) - 0.15, 0.5); at(boom(), WA('mil') + 0.5, 0.5); at(pop(), WA('mil') + 0.55, 0.4)
at(vento(WA('é', 11.0) - WA('e', 1.0)), WA('e', 1.0), 0.25)
at(pop(), WA('nada'), 0.4); at(whoosh(), WA('poeira') - 0.15, 0.4)
at(riser(1.0), WA('inteira') - 1.0, 0.3); at(boom(), WA('inteira'), 0.4)
at(whoosh(), WA('é', 11.0) - 0.15, 0.5); at(torcida(MT[0]['t0'] - WA('é', 11.0), 0.6), WA('é', 11.0), 0.25); at(ding(), WA('hoje', 12.0), 0.35)
at(whoosh(), WA('essa') - 0.15, 0.4)
for k in range(10): at(martelo(), WA('essa') + 0.3 + k * 0.33, 0.12)
at(ding(), WA('quarenta'), 0.3); at(boom(), WA('quatro'), 0.45)
at(whoosh(), WA('lá') - 0.15, 0.5); at(riser(0.8), WA('avião') - 0.8, 0.3); at(ding(), WA('avião'), 0.35)
at(pop(), WA('lúcio'), 0.3); at(pop(), WA('oscar'), 0.3); at(ding(), WA('torres'), 0.3)
at(whoosh(), WA('mas') - 0.15, 0.4); at(vento(MT[2]['t0'] - WA('prédio')), WA('prédio'), 0.35)
at(boom(), WA('muita', 39.5), 0.4)
for k in range(10): at(martelo(), WA('quem') + 0.2 + k * 0.4, 0.10)
at(pop(), WA('candangos'), 0.4); at(whoosh(), WA('dezenas') - 0.15, 0.4)
at(torcida(MT[3]['t0'] - WA('e', 48.6), 0.8), WA('e', 48.6), 0.28); at(ding(), WA('cinquenta', 49.0), 0.35)
at(whoosh(), MT[3]['t1'] - 0.1, 0.4); at(pop(), WA('comenta'), 0.4); at(boing(), WA('porque') + 0.3, 0.35)

mix = np.clip(mix / (np.max(np.abs(mix)) + 1e-9) * 0.95, -1, 1)
w = wave.open('audio1960/mix_1960.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print('ok', TOTAL)
