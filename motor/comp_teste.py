"""Pose composta (do dicionário de atuação para o P do kit) e papel por cima."""
import numpy as np
import personagem as PG
import animacao as A
G = A.G
HREST = A.HIP0
SH = 0.80


def take_pose(k, e):
    th = e.get('th', 20.0)
    h, f = A.idle_targets(th, 0.0)
    P = dict(th=th, hth=e.get('hth', th), G=G, hip=A.HIP0, x=540.0, style='elad', expr='neutral', boil=1.5, look=(0.0, 0.0),
             hands={kk: (540.0 + v[0], v[1]) for kk, v in h.items()}, feet={kk: (540.0 + v[0], v[1]) for kk, v in f.items()})
    P.update(e)
    return P


_PAP = None


def paper():
    """multiplicador de papel (1920x1080x3): grão fino e leve vinheta quente"""
    global _PAP
    if _PAP is None:
        rng = np.random.default_rng(99)
        n = rng.normal(0, 1, (1920, 1080)).astype(np.float32)
        from scipy import ndimage
        g = ndimage.gaussian_filter(n, 1.2) * 0.018 + ndimage.gaussian_filter(n, 12) * 0.05
        yy, xx = np.mgrid[0:1920, 0:1080]
        r = np.sqrt(((xx - 540) / 540) ** 2 + ((yy - 864) / 960) ** 2)
        vig = 1.0 - 0.16 * np.clip(r - 0.55, 0, 1) ** 1.5
        m = (0.985 + g) * vig
        _PAP = np.stack([m * 1.0, m * 0.985, m * 0.95], -1).astype(np.float32)
    return _PAP


def place(lay, al, z):
    import sif
    return sif.canvas([sif.group(lay, scale=z, dx_px=al[0] - 540.0, dy_px=al[1] - 960.0 - z * (G - 960.0))])
