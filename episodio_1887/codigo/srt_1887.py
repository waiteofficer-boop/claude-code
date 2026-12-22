import json
W = json.load(open('vo_1887/palavras_final.json'))
for m in json.load(open('vo_1887/memes_tempos.json')):
    for w in W:
        if m['t0'] - 0.15 <= w['s'] < m['t1']:
            d = w['e'] - w['s']; w['s'] = m['t1'] + 0.02; w['e'] = w['s'] + d
def ts(t):
    ms = int(round(t * 1000)); return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
bl, cur = [], []
for w in W:
    cur.append(w)
    if w['w'][-1] in '.?!:' or len(cur) >= 7:
        bl.append(cur); cur = []
if cur: bl.append(cur)
out = []
for i, b in enumerate(bl):
    e = min(b[-1]['e'] + 0.3, bl[i + 1][0]['s'] - 0.02) if i + 1 < len(bl) else b[-1]['e'] + 0.5
    out.append('%d\n%s --> %s\n%s\n' % (i + 1, ts(b[0]['s']), ts(e), ' '.join(x['w'] for x in b)))
open('entrega_1887/E_SE_1887_legenda_PT-BR.srt', 'w').write('\n'.join(out))
print(len(out))
