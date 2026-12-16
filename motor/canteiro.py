"""As abóboras da horta do seu Bernard (posições no mundo) e utilidades comuns aos planos da horta."""
import math
import ab_base as B
POS = [(-1.6, -0.9), (-0.5, -1.1), (0.7, -0.9), (1.8, -1.2), (-2.4, -2.6), (-1.1, -2.7), (0.2, -2.6), (1.5, -2.8), (2.7, -2.5)]


def horta(txt_on=None, boca=None, sem=()):
    """txt_on(i, t) -> 0..1 (risco visível); boca(i, t) -> 0..1"""
    L = []
    for i, (x, z) in enumerate(POS):
        if i in sem: continue
        def st(tl, i=i, x=x, z=z):
            d = dict(X=x, Z=z, Y=0.0, cresce=1.0, txt=txt_on(i, tl) if txt_on else 0.0, estica=0.8)
            if boca: d['boca'] = boca(i, tl)
            return d
        L.append(B.abo('ab%d' % i, st))
    return L
