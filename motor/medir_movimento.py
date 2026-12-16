"""Movimento quadro a quadro (pedido do diretor, item A6): 12 fps, cinza, 90x160; diferença média absoluta entre quadros seguidos;
média por janela de 2 s (passo 1 s). Meta: >= 2,0 em toda janela, fora as pausas de piada (memes não contam: são clipes).
uso: python3 medir_movimento.py video.mp4 [memes.json] [saida.json]"""
import sys, json, subprocess
import numpy as np
v = sys.argv[1]
memes = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] != '-' else []
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'fps=12,scale=90:160,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(np.float32)
d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))            # d[i]: entre o quadro i e i+1 (t = (i+1)/12)
t = (np.arange(len(d)) + 1) / 12.0
inmeme = lambda x: any(m['t0'] - 0.1 <= x < m['t1'] + 0.1 for m in memes)
rows = []
dur = len(a) / 12.0
for w0 in np.arange(0.0, dur - 1.0, 1.0):
    sel = [i for i in range(len(d)) if w0 <= t[i] < w0 + 2.0 and not inmeme(t[i])]
    if not sel: continue
    rows.append(dict(t0=round(float(w0), 1), t1=round(float(min(dur, w0 + 2.0)), 1), mov=round(float(d[sel].mean()), 2), min=round(float(d[sel].min()), 2)))
bad = [r for r in rows if r['mov'] < 2.0]
print('janelas', len(rows), '| abaixo de 2,0:', len(bad))
for r in rows:
    print('%5.1f-%5.1f  %5.2f %s' % (r['t0'], r['t1'], r['mov'], '  <-- BAIXO' if r['mov'] < 2.0 else ''))
if len(sys.argv) > 3: json.dump(rows, open(sys.argv[3], 'w'))
