"""EDITOR DE CORTE DO MEME (dono, 16/12: 'a corte pra colocar o meme no momento certo').
O alinhamento do TTS erra o fim da palavra em até ~0,15 s. Aqui o corte é decidido pelo ÁUDIO:
- o TTS emenda a próxima palavra quase sem pausa: cortar 'um pouco depois' comia o começo dela antes do meme;
- então o corte vai no VALE de energia entre a palavra-gatilho e a próxima, e o meme entra no quadro seguinte;
- a pausa do meme também tem duração inteira em quadros: tudo depois continua alinhado aos quadros."""
import math
import numpy as np


def fim_real(vo, sr, s, e, folga=0.30, db=-32.0):
    i0, i1 = int(max(0, s) * sr), int(min(len(vo) / sr, e + folga) * sr)
    seg = vo[i0:i1]
    if len(seg) < 10: return e
    h = int(0.010 * sr)
    env = np.sqrt(np.convolve(seg ** 2, np.ones(h) / h, mode='same'))
    ref = np.max(np.abs(vo[max(0, i0 - sr):i1])) + 1e-9
    lim = ref * 10 ** (db / 20)
    voz = np.where(env > lim)[0]
    if len(voz) == 0: return e
    return (i0 + voz[-1]) / sr


def vale(vo, sr, palavra, proxima=None):
    """o ponto de menor energia entre o fim da palavra-gatilho e o começo da próxima (o narrador do TTS emenda as palavras)"""
    a = palavra['e'] - 0.10
    b = (proxima['s'] + 0.08) if proxima else palavra['e'] + 0.30
    b = max(b, palavra['e'] + 0.03)
    i0, i1 = int(a * sr), int(b * sr)
    seg = vo[i0:i1]
    h = int(0.015 * sr)
    env = np.sqrt(np.convolve(seg ** 2, np.ones(h) / h, mode='same'))
    j = int(np.argmin(env[h:-h])) + h if len(env) > 2 * h else len(env) // 2
    return (i0 + j) / sr


def corte(vo, sr, palavra, proxima=None, fps=24):
    """corte no vale entre as palavras; o meme entra no quadro seguinte ao corte"""
    t = vale(vo, sr, palavra, proxima)
    return t, math.ceil(t * fps) / fps


def pausa(dur_reacao, fps=24, minimo=1.35, sobra=0.35):
    return math.ceil(max(minimo, dur_reacao + sobra) * fps) / fps
