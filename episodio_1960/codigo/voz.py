"""Junta gancho+corpo, acelera 8 %, tira as palavras do alinhamento do ElevenLabs e abre a pausa de cada meme
(o narrador espera a reação). Saída: narracao_final.wav, palavras_final.json, memes_tempos.json, reacoes/*.wav"""
import json, subprocess, wave, os, sys
import numpy as np
SR = 44100; AT = 1.08
GAT = json.load(open('gatilhos.json'))          # [{"apos": "DEPOIS.", "n": 1, "reacao": "r1"}, ...]
def dec(f, extra=''):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f] + (['-af', extra] if extra else []) + ['-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.int16).astype(np.float32) / 32768
def palavras(js, off):
    a = json.load(open(js)); out, cur = [], None
    for ch, s, e in zip(a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']):
        if ch.isspace():
            if cur: out.append(cur); cur = None
            continue
        if cur is None: cur = dict(w='', s=s + off, e=e + off)
        cur['w'] += ch; cur['e'] = e + off
    if cur: out.append(cur)
    return out
g = dec('gancho.mp3'); c = dec('corpo.mp3')
W = palavras('gancho.json', 0.0)
fim_g = W[-1]['e'] + 0.08; g = g[:int(fim_g * SR)]
pausa = 0.30
W += palavras('corpo.json', fim_g + pausa)
vo = np.concatenate([g, np.zeros(int(pausa * SR), np.float32), c])
fim = W[-1]['e'] + 0.25; vo = vo[:int(fim * SR)]
# acelera 8 % (atempo mantém o tom)
tmp = 'tmp_vo.raw'; vo.astype(np.float32).tofile(tmp)
vo = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp, '-af', 'atempo=%g' % AT, '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
os.remove(tmp)
for w in W: w['s'] /= AT; w['e'] /= AT
# pausas dos memes
os.makedirs('reacoes', exist_ok=True)
memes, partes, desl, pos = [], [], 0.0, 0
for k, gt in enumerate(GAT):
    hits = [i for i, w in enumerate(W) if w['w'] == gt['apos']]
    i = hits[gt.get('n', 1) - 1]
    import sys as _s; _s.path.insert(0, '..'); import corte_meme as CM
    _orig = dict(W[i]); _orig['s'] -= desl; _orig['e'] -= desl
    _prox = dict(W[i + 1]); _prox['s'] -= desl; _prox['e'] -= desl
    _cut, _q = CM.corte(vo, SR, _orig, _prox)      # editor de corte: vale de silêncio entre a palavra e a próxima
    ci_audio = int(_cut * SR)
    import math as _m
    corte = _m.ceil((_cut + desl) * 24 - 1e-6) / 24   # o meme entra no quadro seguinte, contado na linha do tempo FINAL
    _q = corte - desl
    r = dec(gt['reacao'] + '.mp3', 'silenceremove=stop_periods=-1:stop_duration=0.25:stop_threshold=-38dB')
    rd = len(r) / SR
    gap = CM.pausa(rd)
    ci = ci_audio
    gap += (_q - _cut)                     # completa até o quadro
    partes.append(vo[pos:ci]); partes.append(np.zeros(int(gap * SR), np.float32)); pos = ci
    t0 = corte
    wave_w = wave.open('reacoes/%s.wav' % gt['reacao'], 'wb'); wave_w.setnchannels(1); wave_w.setsampwidth(2); wave_w.setframerate(SR)
    wave_w.writeframes((np.clip(r, -1, 1) * 32767).astype(np.int16).tobytes()); wave_w.close()
    memes.append(dict(t0=round(t0, 3), t1=round(_cut + desl + gap, 3), reacao=gt['reacao'], dur_reacao=round(rd, 3)))
    for w in W[i + 1:]: w['s'] += gap; w['e'] += gap
    desl += gap
partes.append(vo[pos:])
vo = np.concatenate(partes)
w = wave.open('narracao_final.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(vo, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
json.dump([dict(w=x['w'], s=round(x['s'], 3), e=round(x['e'], 3)) for x in W], open('palavras_final.json', 'w'), ensure_ascii=False)
json.dump(memes, open('memes_tempos.json', 'w'), ensure_ascii=False)
print('total %.2f s' % (len(vo) / SR)); print(json.dumps(memes, ensure_ascii=False))
