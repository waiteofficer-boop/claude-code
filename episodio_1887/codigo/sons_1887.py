"""Trilha, efeitos e mixagem do 1887 (sertão, meteorito do Bendegó) (sintetizados, sem direitos autorais; ÁUDIO SEM RUÍDO via audio_limpo):
baião de sertão (zabumba, triângulo, sanfona, pífano), mugido, madeira quebrando, pedra rolando, apito do trem, baque da pedra.
Saída: audio1887/mix_1922.wav (a normalização -14 LUFS é feita na montagem)."""
import os, json, wave, subprocess
import numpy as np
import audio_limpo as AL   # ÁUDIO SEM RUÍDO (regra geral 17/12)
SR = 44100; rng = np.random.default_rng(50)
os.makedirs('audio1887', exist_ok=True)
WORDS = json.load(open('vo_1887/palavras_final.json'))
MT = json.load(open('vo_1887/memes_tempos.json'))
TOTAL = 62.2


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


# ---------------- trilha: baião de sertão (zabumba, triângulo, sanfona, pífano) ----------------
def trilha(d):
    bpm = 104; b = 60 / bpm; N = int(d * SR) + SR
    m = np.zeros(N)
    def put(x, t, g=1.0):
        i = int(t * SR)
        if i < N: m[i:i + len(x)] += g * x[:N - i]
    def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
    def zabumba(grave=True):
        t = T(0.35); f = (62 if grave else 110) * (1 + 0.6 * np.exp(-t * 30))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (9 if grave else 18))
    def triangulo(aberto=True):
        t = T(0.5 if aberto else 0.08); return (np.sin(2 * np.pi * 5200 * t) + 0.5 * np.sin(2 * np.pi * 7400 * t)) * np.exp(-t * (7 if aberto else 60)) * 0.25
    def sanfona(notas, dd):
        t = T(dd); x = np.zeros(len(t))
        for n in notas:
            f = hz(n); x += sum(np.sin(2 * np.pi * f * k * t * (1 + 0.002 * k)) / k ** 1.3 for k in range(1, 7))
        a = np.minimum(1, t / 0.04) * np.minimum(1, (dd - t) / 0.05 + 0.001)
        return lp(x * (1 + 0.08 * np.sin(2 * np.pi * 5 * t)) * np.clip(a, 0, 1), 0.35)
    def pifano(f, dd):
        t = T(dd); v = 1 + 0.006 * np.sin(2 * np.pi * 6 * t)
        ph = 2 * np.pi * np.cumsum(f * v) / SR
        return (np.sin(ph) + 0.2 * np.sin(2 * ph)) * np.minimum(1, t / 0.02) * np.exp(-t * 2.0)
    PROG = [[57, 61, 64], [57, 61, 64], [55, 59, 62, 64], [57, 61, 64]]      # A  A  G(mixolídio)  A
    MEL = [76, 79, 76, 74, 72, 74, 76, 76, 79, 81, 79, 76, 74, 72, 69, 69]
    nb = int(d / b / 2) + 1
    for bar in range(nb):
        t0 = bar * 2 * b
        put(zabumba(), t0, 0.9); put(zabumba(), t0 + 0.75 * b, 0.6); put(zabumba(False), t0 + 1.5 * b, 0.35); put(zabumba(), t0 + b, 0.5)
        for k in range(8): put(triangulo(k % 2 == 1), t0 + k * b / 4, 1.0)
        put(sanfona(PROG[bar % 4], 2 * b * 0.97), t0, 0.06)
        for k in range(4):
            put(pifano(hz(MEL[(bar * 4 + k) % 16]), b * 0.48), t0 + k * b / 2, 0.08)
    m = lp(m, 0.5)
    return norm(m[:int(d * SR)]) * 0.9


# ---------------- mixagem ----------------
L = int(TOTAL * SR)
mix = np.zeros(L)


def at(x, t, g=1.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    if i < L: mix[i:i + len(x)] += g * x[:L - i]


vo = rd('vo_1887/narracao_final.wav')
vo = AL.voz_limpa(vo, SR, WORDS)
vo = norm(vo, 0.85)
at(vo, 0.0, 1.0)

# reações dos memes + scratch (o narrador já espera na pausa)
for m in MT:
    at(scratch(), m['t0'] - 0.05, 0.45)
    at(norm(AL._ff(rd('vo_1887/reacoes/%s.wav' % m['reacao']), SR, 'highpass=f=85,afftdn=nr=18:nf=-50:tn=1,agate=threshold=0.02:ratio=9:attack=3:release=120'), 0.85), m['t0'] + 0.18, 0.95)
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

# ---- efeitos por plano ----
def mugido(d=1.4):                                                 # boi mugindo (tom grave que sobe e desce, com formante)
    t = T(d); f = 115 + 35 * np.sin(np.pi * t / d) ** 2; ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)
    return norm(lp(x, 0.25) * np.sin(np.pi * t / d) ** 0.7)
def quebra():                                                      # madeira estalando (estalo tonal + baque)
    t = T(0.5); return norm(np.sin(2 * np.pi * 820 * t) * np.exp(-t * 60) + 0.8 * np.sin(2 * np.pi * np.cumsum(90 - 40 * t) / SR) * np.exp(-t * 7))
def baque(f0=55):                                                  # pedra de ferro batendo no chão
    t = T(0.8); return norm(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * np.exp(-t * 25))) / SR) * np.exp(-t * 5) + 0.3 * np.sin(2 * np.pi * 380 * t) * np.exp(-t * 30))
def rolar(d=2.2):                                                  # rolando morro abaixo: baques que aceleram
    x = np.zeros(int(d * SR)); tt = 0.0; k = 0
    while tt < d - 0.3:
        y = baque(48 + 10 * (k % 3)) * (0.5 + 0.5 * tt / d); i = int(tt * SR); x[i:i + len(y)] += y[:len(x) - i]; tt += max(0.12, 0.42 - k * 0.04); k += 1
    return norm(x)
def apito(d=1.3):                                                  # apito do trem a vapor (acorde com glissando)
    t = T(d); fs = [523, 659, 784]; x = sum(np.sin(2 * np.pi * np.cumsum(f * (0.96 + 0.04 * np.minimum(1, t / 0.15))) / SR) for f in fs)
    return norm(lp(x, 0.35) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.25 + 0.001).clip(0, 1))
def fogo(d=1.0):                                                   # bola de fogo descendo (varredura grave)
    t = T(d); f = 400 * np.exp(-t * 2.2) + 60; return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.2))
def vento(d, g=1.0):
    return AL.ambiente(d, SR, 'vento', 3) * g
at(boom(), 0.0, 0.7)
at(whoosh(), WA('e', 1.0) - 0.15, 0.5); at(boom(), WA('mil') + 0.5, 0.5); at(pop(), WA('mil') + 0.55, 0.4)
at(vento(MT[0]['t0'] - WA('cê')), WA('cê'), 0.07)
at(whoosh(), WA('na', 8.0) - 0.15, 0.4); at(ding(), WA('dois'), 0.3)
at(fogo(1.0), WA('ela') - 0.1, 0.35); at(riser(0.8), WA('céu') - 0.8, 0.25); at(boom(), WA('céu'), 0.5)
at(whoosh(), MT[0]['t1'] - 0.1, 0.4); at(mugido(1.4), MT[0]['t1'] + 0.6, 0.20); at(ding(), WA('mil', 15.0), 0.3)
at(whoosh(), WA('no', 17.8) - 0.15, 0.4); at(mugido(1.2), WA('boi'), 0.18)
at(quebra(), WA('quebrou'), 0.5); at(rolar(2.4), WA('quebrou') + 0.35, 0.45); at(baque(42), WA('riacho') + 0.3, 0.55)
at(whoosh(), WA('ficou') - 0.15, 0.35)
for k in range(10): at(tick(), WA('ficou') + 0.1 + k * 0.17, 0.25)
at(ding(), WA('cem'), 0.35)
at(whoosh(), MT[1]['t1'] - 0.1, 0.4); at(ding(), WA('dom'), 0.3)
at(whoosh(), WA('só', 31.0) - 0.15, 0.4); at(boom(), WA('cinco'), 0.5)
at(whoosh(), WA('então') - 0.15, 0.4)
for k in range(6): at(baque(70), WA('trilho') + 0.2 + k * 0.55, 0.12)
at(mugido(1.3), WA('bois'), 0.2)
at(whoosh(), WA('são', 37.5) - 0.15, 0.4); at(ding(), WA('treze'), 0.35); at(apito(1.3), WA('trem') - 0.1, 0.25); at(boom(), WA('dias'), 0.45)
at(whoosh(), MT[2]['t1'] - 0.1, 0.4); at(vento(WA('e', 45.0) - MT[2]['t1']), MT[2]['t1'], 0.06)
at(quebra(), WA('caiu', 46.0) + 0.1, 0.35); at(baque(38), WA('caiu', 46.0) + 0.5, 0.6)
at(whoosh(), MT[3]['t1'] - 0.1, 0.4); at(ding(), WA('museu'), 0.3)
at(whoosh(), WA('e', 52.7) - 0.15, 0.35); at(riser(0.9), WA('sobreviveu') - 0.6, 0.25); at(boom(), WA('sobreviveu') + 0.6, 0.4)
at(whoosh(), WA('cê', 55.4) - 0.15, 0.4); at(pop(), WA('comenta'), 0.4); at(boing(), WA('porque') + 0.3, 0.35)
at(vento(TOTAL - WA('porque')), WA('porque'), 0.08)

mix = np.clip(mix / (np.max(np.abs(mix)) + 1e-9) * 0.95, -1, 1)
w = wave.open('audio1887/mix_1887.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
ok_, rel = AL.checar(vo[:L], mix, SR, WORDS, livres=[(m['t0'] - 0.1, m['t1'] + 0.1) for m in MT])
print('ok', TOTAL, '|', rel)
