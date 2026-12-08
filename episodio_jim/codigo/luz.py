"""LUZ NOS PERSONAGENS + SOMBRA PROJETADA (padrão do canal desde 08/12).
Os personagens são desenhos compostos por cima do fundo 3D; aqui eles passam a reagir à luz do cenário:
 - lado virado pro sol quente e claro, lado oposto azulado (a cor do céu);
 - luz de recorte (rim) na borda do lado do sol;
 - pé um pouco mais escuro (oclusão do chão);
 - sombra projetada com o FORMATO do desenho, achatada no chão na direção oposta ao sol, borda macia e azulada;
 - mancha de contato escura e justa sob os pés;
 - à noite: luz quente do lampião vindo de um ponto (lado do lampião), o resto frio e escuro.
Cada plano passa L = dict(...) (ver PADRAO, NOITE). L['sol'] = direção DE ONDE a luz vem na tela (x, y), y pra baixo = positivo."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

PADRAO = dict(sol=(-0.85, -0.55), quente=(1.12, 1.03, 0.86), fria=(0.64, 0.71, 0.92), rim=(255, 232, 190), rim_a=0.65,
              sombra=True, somb_a=0.60, somb_cor=(0.50, 0.57, 0.80), somb_flat=0.38, somb_shear=1.2, contato=0.55)
NOITE = dict(PADRAO, quente=(1.10, 0.92, 0.70), fria=(0.42, 0.48, 0.70), rim=(255, 200, 120), rim_a=0.65, somb_a=0.50, somb_cor=(0.40, 0.42, 0.55), somb_flat=0.22, somb_shear=1.4)
HOJE = dict(PADRAO, quente=(1.04, 1.02, 0.98), fria=(0.82, 0.86, 0.96), rim=(255, 248, 235), rim_a=0.35, somb_a=0.32, somb_shear=0.5)
INTERIOR = dict(PADRAO, sol=(0.6, -0.8), quente=(1.06, 1.00, 0.90), fria=(0.70, 0.72, 0.82), somb_a=0.30, somb_shear=0.4)


def aplicar(bg, ch, L, chao=None):
    """bg: fundo RGB (PIL); ch: personagens RGBA (PIL). Devolve (bg com sombras, ch iluminado). chao: linha y abaixo da qual há chão (opcional)"""
    A = np.asarray(ch, np.float32)
    a = A[..., 3] / 255.0
    if a.max() < 0.05:
        return bg, ch
    sx, sy = L['sol']; n = (sx * sx + sy * sy) ** 0.5 or 1.0; sx, sy = sx / n, sy / n
    lab, nl = ndimage.label(ndimage.binary_dilation(a > 0.3, iterations=3))
    B = np.asarray(bg, np.float32)
    rgb = A[..., :3].copy()
    q, f = np.array(L['quente'], np.float32), np.array(L['fria'], np.float32)
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None: continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        h, w = y1 - y0, x1 - x0
        if h < 20 or w < 10: continue
        m = (lab[sl] == i) & (a[sl] > 0.02)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        # 1) luz direcional: -1 (lado da sombra) .. +1 (lado do sol)
        t = -((xs[sl] - cx) * sx / (w / 2) + (ys[sl] - cy) * sy / (h / 2) * 0.6)
        k = np.clip(0.5 + 0.75 * t, 0, 1)[..., None]
        mult = f + (q - f) * k
        ao = np.clip((ys[sl] - (y1 - 0.12 * h)) / (0.12 * h), 0, 1)[..., None] * 0.18      # pé mais escuro
        mult = mult * (1 - ao)
        blk = rgb[sl]
        blk[m] = np.clip(blk[m] * mult[m], 0, 255)
        # 2) rim: borda do lado do sol
        aa = a[sl] > 0.5
        borda = aa & ~ndimage.binary_erosion(aa, iterations=4)
        lado = (t > 0.25) & borda
        rc = np.array(L['rim'], np.float32)
        blk[lado] = blk[lado] * (1 - L['rim_a']) + rc * L['rim_a']
        rgb[sl] = blk
        # 3) sombra projetada no chão com o formato do desenho (só pra figuras em pé no chão)
        if L.get('sombra'):
            yb = y1 - 2
            crop = Image.fromarray(np.uint8(np.clip(a[sl] * m * 255, 0, 255)))
            flat, shear = L['somb_flat'], L['somb_shear'] * (-1 if sx < 0 else 1) * -1
            # destino (u,v) -> origem: y_src = yb - (v - yb)/flat ; x_src = u - shear*(yb - y_src)
            Hs = int(h * flat) + 8; Ws = int(w + abs(shear) * h) + 16
            ox = x0 - (int(abs(shear) * h) + 8 if shear < 0 else 8)
            src = np.zeros((Hs, Ws), np.float32)
            vv, uu = np.mgrid[0:Hs, 0:Ws]
            ysrc = (h - 2) - vv / flat
            xsrc = (uu + ox - x0) - shear * ((h - 2) - ysrc)
            ok = (ysrc >= 0) & (ysrc < h) & (xsrc >= 0) & (xsrc < w)
            cr = np.asarray(crop, np.float32) / 255.0
            src[ok] = cr[ysrc[ok].astype(int), xsrc[ok].astype(int)]
            src = ndimage.gaussian_filter(src, 2.0 + 0.012 * h)
            fade = np.clip(1.15 - 0.8 * vv / max(1, Hs), 0.35, 1)          # mais forte perto do pé
            sa = src * fade * L['somb_a']
            Y0, X0 = yb - 3, ox
            Y1, X1 = min(B.shape[0], Y0 + Hs), min(B.shape[1], X0 + Ws)
            sy0, sx0 = max(0, -Y0), max(0, -X0)
            Y0c, X0c = max(0, Y0), max(0, X0)
            if Y1 > Y0c and X1 > X0c:
                sub = sa[sy0:sy0 + (Y1 - Y0c), sx0:sx0 + (X1 - X0c)][..., None]
                cor = np.array(L['somb_cor'], np.float32)
                B[Y0c:Y1, X0c:X1] = B[Y0c:Y1, X0c:X1] * (1 - sub + sub * cor)
            # 4) mancha de contato justa sob os pés
            pe = m[-max(3, int(0.05 * h)):, :].any(0)
            if pe.any():
                px = np.where(pe)[0]; pxa, pxb = x0 + px.min(), x0 + px.max()
                ccx, rw, rh = (pxa + pxb) / 2, (pxb - pxa) / 2 + 6, max(5, 0.025 * h)
                yy, xx = np.mgrid[max(0, int(yb - rh * 2)):min(B.shape[0], int(yb + rh * 2)), max(0, int(ccx - rw * 1.4)):min(B.shape[1], int(ccx + rw * 1.4))]
                d = ((xx - ccx) / rw) ** 2 + ((yy - yb) / rh) ** 2
                c = np.clip(1 - d, 0, 1)[..., None] * L['contato']
                B[yy.min():yy.max() + 1, xx.min():xx.max() + 1] *= (1 - c)
    A2 = A.copy(); A2[..., :3] = rgb
    return Image.fromarray(np.uint8(np.clip(B, 0, 255))), Image.fromarray(np.uint8(np.clip(A2, 0, 255)), 'RGBA')
