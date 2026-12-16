import json, subprocess, numpy as np, sys
d = json.load(open('saida_andar_v4/medidas_todos.json'))
out = {}
for st in ['griffin', 'cutlar', 'elad', 'pickett', 'hornby', 'kaiser']:
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'saida_andar_v4/andar_%s_lado.mp4' % st, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    V = np.frombuffer(raw, np.uint8).reshape(-1, 1080, 1920)
    fr = [l[0] for l in d['%s_lado' % st]['linhas']]
    runs, cur = [], []
    for f in fr:
        if cur and f - cur[-1] == 1: cur.append(f)
        else:
            if len(cur) > 1: runs.append(cur)
            cur = [f]
    if len(cur) > 1: runs.append(cur)
    pior = 0
    for run in runs:
        # pé de apoio = o sapato escuro que mais encosta no chão no 1º quadro; janela: 50 px acima do chão
        res = []
        for f in run:
            m = V[f, 940:1000] < 70
            res.append(m)
        # pixels escuros na faixa da sola (5 linhas mais baixas) que ficam em TODOS os quadros = pé de apoio
        bots = [np.where(m.any(1))[0].max() for m in res]
        b = min(bots)
        sole = [m[b - 4:b + 1].any(0) for m in res]
        common = np.logical_and.reduce(sole)
        xs = np.where(common)[0]
        if not len(xs): continue
        # componente contínua da sola comum
        seg = np.split(xs, np.where(np.diff(xs) > 2)[0] + 1); seg = max(seg, key=len)
        l0, r0 = seg[0], seg[-1]
        for s_, bb in zip(sole, bots):
            xx = np.where(s_)[0]; xx = xx[(xx >= l0 - 20) & (xx <= r0 + 20)]
            sg = np.split(xx, np.where(np.diff(xx) > 2)[0] + 1); sg = [g for g in sg if g[0] <= r0 and g[-1] >= l0][0]
            pior = max(pior, abs(sg[0] - l0), abs(sg[-1] - r0), abs(bb - bots[0]))
    out[st] = int(pior)
    print(st, 'video_px', pior)
json.dump(out, open('saida_andar_v4/medidas_no_video.json', 'w'))
