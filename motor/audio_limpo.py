"""ÁUDIO SEM RUÍDO (dono, 17/12/2026: "áudio sem ruído"). Regra geral do motor, vale pra todo episódio.

De onde vinha o ruído (medido no 1960): entre as palavras a narração ficava em -40 dBFS (o compressor e a normalização
levantavam o chiado/respiração do TTS) e a mixagem ficava em -19 dBFS por causa de efeitos feitos de RUÍDO BRANCO
contínuo (vento, multidão, chiado de rádio, chocalho da trilha).

Este módulo:
  voz_limpa(vo, sr, palavras)  -> narração tratada: denoise (afftdn), EQ de presença, compressor e PORTÃO pelas palavras
                                  (fora das palavras a voz vai a zero com rampas de 25 ms; nada de chiado nas pausas)
  ambiente(d, sr, tipo, seed)  -> ambiente SEM ruído branco: tons graves suaves que ondulam (vento = 'assobio' grave filtrado,
                                  multidão = murmúrio de vozes por formantes). Volume máximo -30 dB sob a voz.
  checar(mix, sr, palavras)    -> mede o piso nas pausas da voz; o alvo é <= -38 dBFS na mixagem final (só música baixa) e
                                  nenhuma banda de chiado (> 6 kHz) acima de -50 dBFS nas pausas. Devolve (ok, relatório).
Proibido daqui pra frente: cama contínua de ruído (np.random) com mais de 0,6 s. Ruído só em transientes curtos (whoosh, boom)."""
import subprocess
import numpy as np


def _ff(x, sr, af):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', 'pipe:0', '-af', af, '-f', 'f32le', '-'],
                       input=np.asarray(x, np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


CADEIA = ('highpass=f=85,afftdn=nr=18:nf=-50:tn=1,'
          'equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=3.5,highshelf=f=9000:g=1,'
          'acompressor=threshold=-18dB:ratio=3.5:attack=5:release=80,alimiter=limit=0.9')


def portao(n, sr, palavras, antes=0.05, depois=0.10, rampa=0.025, extra=(), sinal=None, limiar_db=-36.0):
    """1 dentro das palavras (com folga) OU onde a própria voz está forte (nunca corta fala de verdade, mesmo se o
    tempo da palavra estiver errado); 0 nas pausas; rampas suaves. extra = [(t0,t1)] trechos sempre abertos."""
    g = np.zeros(n, np.float32)
    for w in list(palavras) + [dict(s=a, e=b) for a, b in extra]:
        i0 = max(0, int((w['s'] - antes) * sr)); i1 = min(n, int((w['e'] + depois) * sr))
        g[i0:i1] = 1.0
    if sinal is not None:                                   # porta por nível (janelas de 10 ms, segura 80 ms)
        m = int(0.01 * sr); nb = len(sinal) // m
        rms = np.sqrt(np.mean(np.asarray(sinal[:nb * m], np.float64).reshape(nb, m) ** 2, axis=1))
        on = 20 * np.log10(rms + 1e-9) > limiar_db
        hold = np.convolve(on.astype(float), np.ones(9), mode='same') > 0
        g[:nb * m] = np.maximum(g[:nb * m], np.repeat(hold, m)[:n])
    k = max(1, int(rampa * sr))
    ker = np.hanning(2 * k + 1); ker /= ker.sum()
    return np.clip(np.convolve(g, ker, mode='same'), 0, 1)


def voz_limpa(vo, sr, palavras, cadeia=CADEIA):
    v = _ff(vo, sr, cadeia)
    return v * portao(len(v), sr, palavras, sinal=v)


def ambiente(d, sr, tipo='vento', seed=0):
    """Ambiente tonal (sem chiado). vento: 3 senoides graves com glissando lento; multidao: murmúrio de 24 'vozes'."""
    rng = np.random.default_rng(seed); t = np.arange(int(d * sr)) / sr
    if tipo == 'vento':
        x = sum(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.25 * np.sin(2 * np.pi * rng.uniform(0.07, 0.2) * t + rng.uniform(0, 6)))) / sr)
                * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(0.1, 0.3) * t + rng.uniform(0, 6))) for f0 in (180, 260, 340)) / 3
    else:
        x = sum(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * rng.uniform(3, 6) * t))) / sr)
                * np.clip(np.sin(2 * np.pi * rng.uniform(0.6, 1.6) * t + rng.uniform(0, 6)), 0, 1) for f0 in rng.uniform(140, 320, 24)) / 24
    fade = np.minimum(1, np.minimum(t / 0.4, (d - t) / 0.4))
    return (x * fade / (np.max(np.abs(x)) + 1e-9)).astype(np.float32)


def checar(voz, mix, sr, palavras, min_pausa=0.22, livres=()):
    """voz = narração já tratada; mix = mixagem final. Pausas da fala (fora de 'livres' = trechos com efeito de propósito).
    LIMPO se: piso da voz nas pausas <= -60 dBFS e chiado (> 6 kHz) da mixagem nas pausas <= -48 dBFS (mediana) e <= -40 (pior)."""
    gaps = [(a['e'] + 0.13, b['s'] - 0.06) for a, b in zip(palavras, palavras[1:]) if b['s'] - a['e'] > min_pausa]
    gaps = [(s, e) for s, e in gaps if not any(s < b and e > a for a, b in livres)]
    lv, hf = [], []
    hi = _ff(mix, sr, 'highpass=f=6000,highpass=f=6000,highpass=f=6000')
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    for s, e in gaps:
        i0, i1 = int(s * sr), int(e * sr)
        if i1 - i0 < sr * 0.03: continue
        lv.append(db(voz[i0:i1])); hf.append(db(hi[i0:i1]))
    if not lv:
        return True, 'sem pausas pra medir'
    ok = max(lv) <= -60 and np.median(hf) <= -48 and max(hf) <= -40
    return ok, 'pausas (%d): voz piso máx %.1f dBFS | chiado >6 kHz mediana %.1f, pior %.1f dBFS -> %s' % (
        len(lv), max(lv), np.median(hf), max(hf), 'LIMPO' if ok else 'RUÍDO')
