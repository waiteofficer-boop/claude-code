"""Avaliação a seco do enquadramento (sem render): projeção igual à do three.js (fov 40, 1080x1920), rostos, Jack e textos."""
import sys, os, math, importlib; sys.path[:0] = ['.', 'kit']
import numpy as np
from PIL import Image
import plano_gen as PGN


def pv(c):
    pos, look = np.array(c['pos'], float), np.array(c['look'], float)
    fov = c.get('fov', 40); asp = 1080 / 1920; n, f = 0.05, 400.0
    z = pos - look; z /= np.linalg.norm(z); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    Vw = np.eye(4); Vw[:3, 0], Vw[:3, 1], Vw[:3, 2], Vw[:3, 3] = x, y, z, pos
    V = np.linalg.inv(Vw)
    t = math.tan(math.radians(fov) / 2)
    P = np.zeros((4, 4)); P[0, 0] = 1 / (t * asp); P[1, 1] = 1 / t; P[2, 2] = -(f + n) / (f - n); P[2, 3] = -2 * f * n / (f - n); P[3, 2] = -1
    return list((P @ V).T.ravel())


def avalia(S, passo=2, so=None):
    S.CAM = [dict(pv=pv(S.cams[f] if isinstance(S.cams, list) else S.cams(f / PGN.FPS))) for f in range(S.N)] if not isinstance(S.cams, list) else [dict(pv=pv(c)) for c in S.cams]
    S.t0 = S.t0
    r = dict(texto_rosto=0, jack_baixo=0, jack_fora=0, rosto_margem=0, quadros=[])
    blank = Image.new('RGB', (1080, 1920), (128, 128, 128)); a0 = np.asarray(blank, np.int16)
    for f in range(0, S.N, passo):
        if so and not (so[0] <= f / PGN.FPS + S.t0 < so[1]): continue
        lay, qd = S.layers_at(f)
        ov = PGN.caixas_texto(a0, np.asarray(S.overlay(blank.copy(), qd['q'] / PGN.FPS, f / PGN.FPS, S, qd) or blank, np.int16)) if S.overlay else []
        if 'ov_txt' in qd: ov = qd['ov_txt']
        t = round(f / PGN.FPS + S.t0, 2)
        for nm, b in S.rostos(qd).items():
            m = max(54 - b[0], b[2] - 1026, 96 - b[1], 0.0)
            if m > 0 and b[2] > 0 and b[0] < 1080: r['rosto_margem'] = max(r['rosto_margem'], round(m)); r['quadros'].append((t, nm, 'margem', round(m)))
            for tb in ov:
                o = max(0, min(b[2], tb[2]) - max(b[0], tb[0])) * max(0, min(b[3], tb[3]) - max(b[1], tb[1]))
                if o > 0: r['texto_rosto'] = max(r['texto_rosto'], int(o)); r['quadros'].append((t, nm, 'texto', int(o)))
        for nm, pi in qd['pigs'].items():
            b = pi.get('box')
            if not b: continue
            lo = b[3] - 1498; fo = max(-b[0], b[2] - 1080, -b[1], 0.0)
            if lo > 0: r['jack_baixo'] = max(r['jack_baixo'], round(lo)); r['quadros'].append((t, nm, 'baixo', round(lo)))
            if fo > 0: r['jack_fora'] = max(r['jack_fora'], round(fo)); r['quadros'].append((t, nm, 'fora', round(fo)))
    r['ruins'] = len(set(q[0] for q in r['quadros'])); q = r.pop('quadros')
    r['ex'] = q[:3] + q[-2:]
    return r


if __name__ == '__main__':
    for nome in sys.argv[1:]:
        S = importlib.import_module(nome).SHOT
        print(nome, avalia(S))
