"""Motor de atuação POSE A POSE (12 desenhos/s).
keys = [(t, {param: valor})]: valores numéricos, tuplas e dicts {'R':(..),'L':(..)} interpolam com ease in/out;
o resto (hand_shape, expr, ...) troca no key. Parâmetro que falta num key continua o do key anterior (segura).
Cabeça chega DEPOIS do corpo (overlap): HEAD_KEYS são amostrados LAG segundos atrás."""
import math
HEAD_KEYS = ('hth', 'htilt', 'head_dy', 'head_dx', 'brow_up', 'xf', 'curl_lag')
LAG = 1 / 12.0


def ease(k):
    k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)


def _mix(a, b, k):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return a + (b - a) * k
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        return tuple(_mix(x, y, k) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return {kk: _mix(a.get(kk, b.get(kk)), b.get(kk, a.get(kk)), k) for kk in set(a) | set(b)}
    return a if k < 1 else b


def filled(keys):
    out, cur = [], {}
    for t, d in keys:
        cur = dict(cur); cur.update(d); out.append((t, cur))
    return out


def sample(fk, t, names=None):
    if t <= fk[0][0]: d = fk[0][1]; return {k: v for k, v in d.items() if names is None or k in names}
    for (t0, a), (t1, b) in zip(fk, fk[1:]):
        if t < t1:
            k = ease((t - t0) / (t1 - t0))
            return {n: (_mix(a[n], b[n], k) if n in b else a[n]) if n in a else b[n]
                    for n in set(a) | set(b) if names is None or n in names}
    d = fk[-1][1]; return {k: v for k, v in d.items() if names is None or k in names}


def pose(fk, t):
    """Pose no tempo t (já quantizado em 12/s): corpo no t, cabeça LAG atrás."""
    p = sample(fk, t)
    p.update(sample(fk, max(0.0, t - LAG), HEAD_KEYS))
    for n in ('hand_shape', 'expr'):              # troca de forma no key mais próximo que já passou (+ meio desenho)
        last = [d for tt, d in fk if tt <= t + 1 / 24.0]
        if last and n in last[-1]: p[n] = last[-1][n]
    return p


def arm_points(sh, fk, face_sx, L1, L2):
    a1 = math.radians(fk[0]); a2 = math.radians(fk[0] + fk[1])
    el = (sh[0] + face_sx * L1 * math.sin(a1), sh[1] + L1 * math.cos(a1))
    return el, (el[0] + face_sx * L2 * math.sin(a2), el[1] + L2 * math.cos(a2))
