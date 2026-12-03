"""Pose em pé da folha v3: perna quase reta (joelho só solto), pélvis em cima dos pés, braço um pouco à frente da coxa."""
import math
import personagem as PG, animacao as A

S = A.S if hasattr(A, 'S') else 1000.0
_HIP = {}


def _knee_off(st, th, hip):
    h, f = A.idle_targets(th, 0.0)
    _, L = PG.draw(dict(th=th, hth=th, G=A.G, hip=hip, hands=h, feet=f, x=0.0, style=st, expr='neutral', boil=1.5), 11)
    j = L['R']
    leg = math.dist(j['hp'], j['kn']) + math.dist(j['kn'], j['ankle'])
    mx = (j['hp'][0] + j['ankle'][0]) / 2
    return abs(j['kn'][0] - mx) / leg


def stand_hip(st, alvo=0.045):
    """Sobe o quadril até o joelho ficar só levemente solto (desvio ~4.5% da perna, de perfil)."""
    if st in _HIP:
        return _HIP[st]
    lo, hi = A.HIP0, A.HIP0 + 0.08
    for _ in range(14):
        m = (lo + hi) / 2
        if _knee_off(st, 90, m) > alvo:
            lo = m
        else:
            hi = m
    _HIP[st] = (lo + hi) / 2
    return _HIP[st]


def stand(st, th, **kw):
    h, f = A.idle_targets(th, 0.0)
    prof = math.sin(math.radians(th))
    hip = A.HIP0 + (stand_hip(st) - A.HIP0) * min(1.0, abs(prof) / 0.8)
    fs = 1 if prof >= 0 else -1
    if abs(prof) > 0.3:          # braço um pouco à frente da coxa (não esconde a bunda)
        h = {k: (x + fs * 0.055 * S * abs(prof), y) for k, (x, y) in h.items()}
    P = dict(th=th, hth=th, G=A.G, hip=hip, hands=h, feet=f, x=0.0, style=st, expr='neutral', boil=1.5)
    P.update(kw)
    return P
