"""Ajuste automático de câmera por trecho: guarda as poses uma vez e testa (fov, pedestal) na projeção."""
import sys, math, importlib, pickle, os; sys.path[:0] = ['.', 'kit']
import numpy as np
import plano_gen as PGN, elad_style as ES2, personagem as PG
import _dry


def cache(S, passo=2):
    fn = '_fitcache_%s.pkl' % S.nome
    out = []
    for f in range(0, S.N, passo):
        lay, qd = S.layers_at(f)
        A = {nm: (ai['XW'], ai['ZW'], ai.get('YW', 0.0), ai['head'], ES2.CAST[ai['style']].get('body', {}).get('R', 0.128) * PG.S) for nm, ai in qd['actors'].items()}
        P = {}
        for nm, pi in qd['pigs'].items():
            b, al = pi.get('box'), pi['al']
            if b: P[nm] = (pi['X'], pi['Z'], pi['Y'], b, al)        # caixa na projeção original: re-projeta pelo ponto do chão
        out.append((f, A, P))
    return out


def proj(M, X, Y, Z):
    v = M @ np.array([X, Y, Z, 1.0]); return ((v[0] / v[3] + 1) / 2 * 1080, (1 - v[1] / v[3]) / 2 * 1920)


def mede(S, C, cams, main=None, t_ok=None):
    r = dict(baixo=0, fora=-1e9, margem=0, terco=0.0)
    for f, A, P in C:
        t = f / PGN.FPS + S.t0
        if t_ok and not t_ok(t): continue
        M = np.array(_dry.pv(cams[f])).reshape(4, 4).T
        M0 = np.array(S.CAM0[f]['pv']).reshape(4, 4).T
        for nm, (X, Z, Y, h, R) in A.items():
            al = proj(M, X, Y, Z); up = proj(M, X, Y + 1, Z); z = math.hypot(up[0] - al[0], up[1] - al[1]) / PGN.PPM
            cx, cy = al[0] + z * (h[0] - 540), al[1] + z * (h[1] - PGN.G); r_ = R * z
            m = max(54 - (cx - r_), cx + r_ - 1026, 96 - (cy - 1.05 * r_), 0)
            if cx + r_ > 0 and cx - r_ < 1080: r['margem'] = max(r['margem'], m)
            if nm == main: r['terco'] = max(r['terco'], cy / 1920)
        for nm, (X, Z, Y, b, al0) in P.items():
            a0 = proj(M0, X, Y, Z); u0 = proj(M0, X, Y + 1, Z); s0 = math.hypot(u0[0] - a0[0], u0[1] - a0[1])
            a1 = proj(M, X, Y, Z); u1 = proj(M, X, Y + 1, Z); s1 = math.hypot(u1[0] - a1[0], u1[1] - a1[1])
            k = s1 / s0
            bb = (a1[0] + (b[0] - a0[0]) * k, a1[1] + (b[1] - a0[1]) * k, a1[0] + (b[2] - a0[0]) * k, a1[1] + (b[3] - a0[1]) * k)
            r['baixo'] = max(r['baixo'], bb[3] - 1498); r['fora'] = max(r['fora'], -bb[0], bb[2] - 1080, -bb[1])
    return r


def ajusta(c, fov, ped, tilt=0.0):
    c = dict(pos=list(c['pos']), look=list(c['look']), fov=fov)
    c['pos'][1] += ped; c['look'][1] += ped + tilt
    return c


def procura(nome, main=None, t_ok=None, fovs=(40, 43, 46, 49, 52, 56, 60), peds=(0, -0.05, -0.1, -0.15, -0.2, -0.25, -0.3, -0.4), tilts=(0,)):
    S = importlib.import_module(nome).SHOT; S.bg(); S.CAM0 = S.CAM
    cams0 = S.cams
    C = cache(S)
    best = None
    for fov in fovs:
        for ped in peds:
            for tl in tilts:
                cams = [ajusta(c, fov, ped, tl) for c in cams0]
                r = mede(S, C, cams, main or S.main, t_ok)
                ok = r['baixo'] <= 0 and r['fora'] <= 0 and r['margem'] <= 0 and (r['terco'] <= 0.333)
                sc = (not ok, fov, abs(ped), abs(tl))
                if best is None or sc < best[0]: best = (sc, fov, ped, tl, r)
    return best


if __name__ == '__main__':
    for nm in sys.argv[1:]:
        print(nm, procura(nm), flush=True)


def ajusta2(c, dx, dz, ped, fov=40.0):
    """close: desloca de lado (dx), afasta na direção da câmera (dz), pedestal."""
    p, l = np.array(c['pos'], float), np.array(c['look'], float)
    v = p - l; v[1] = 0; n = np.linalg.norm(v); v = v / n if n > 0 else np.array([0, 0, 1.0])
    p = p + v * dz; p[0] += dx; l[0] += dx; p[1] += ped; l[1] += ped
    return dict(pos=list(p), look=list(l), fov=fov)


def mede_jack(S, C, cams, t_ok=None):
    r = mede(S, C, cams, None, t_ok); h = 1e9
    for f, A, P in C:
        if t_ok and not t_ok(f / PGN.FPS + S.t0): continue
        M = np.array(_dry.pv(cams[f])).reshape(4, 4).T; M0 = np.array(S.CAM0[f]['pv']).reshape(4, 4).T
        for nm, (X, Z, Y, b, al0) in P.items():
            a0 = proj(M0, X, Y, Z); u0 = proj(M0, X, Y + 1, Z); a1 = proj(M, X, Y, Z); u1 = proj(M, X, Y + 1, Z)
            k = math.hypot(u1[0] - a1[0], u1[1] - a1[1]) / math.hypot(u0[0] - a0[0], u0[1] - a0[1])
            h = min(h, (b[2] - b[0]) * k)
    r['jack_w'] = h
    return r


def procura_close(nome, t_ok=None, dxs=np.arange(-0.3, 0.31, 0.05), dzs=np.arange(-0.4, 1.21, 0.1), peds=(0, -0.05, -0.1, -0.15, 0.05, 0.1), main=None, margem_x=40):
    S = importlib.import_module(nome).SHOT; S.bg(); S.CAM0 = S.CAM
    C = cache(S); best = None
    for dx in dxs:
        for dz in dzs:
            for ped in peds:
                cams = [ajusta2(c, dx, dz, ped, c.get('fov', 40)) for c in S.cams]
                r = mede_jack(S, C, cams, t_ok)
                if main: r['terco'] = mede(S, C, cams, main, t_ok)['terco']
                ok = r['baixo'] <= 0 and r['fora'] <= -margem_x and r['margem'] <= 0 and r.get('terco', 0) <= 0.333
                sc = (not ok, -r['jack_w'] if ok else r['baixo'] + r['fora'])
                if best is None or sc < best[0]: best = (sc, round(dx, 2), round(dz, 2), ped, r)
    return best
