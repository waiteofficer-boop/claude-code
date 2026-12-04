"""J2 (3,40-6,05): "Londres, por volta de mil e novecentos." PLANO GERAL curto (1,2 s) e depois aproxima da porta do correio.
PRINCÍPIOS: ENCENAÇÃO (a rua, o correio e a caixa vermelha: onde tudo acontece); EASE IN/OUT (a câmera desce e se aproxima);
TIMING (geral só 1,2 s, regra do diretor); AÇÃO SECUNDÁRIA (fumaça das chaminés, pombos levantando voo)."""
import math
from PIL import ImageDraw
import jk_base as B
import plano_gen as PGN
import correio as C

T0, T1 = 3.40, 6.05


def cam(tl):
    k = 0.12 * min(tl, 0.9) / 0.9 + 0.88 * PGN.ease((tl - 0.8) / 1.7)      # nunca parada: anda devagar no geral e depois aproxima
    return dict(pos=[0.0 + 0.6 * k, 2.2 - 0.9 * k, 7.5 - 4.2 * k], look=[0.0 + 0.8 * k, 1.6 - 1.2 * k, -2.0])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 3.48: PGN.label(im, 'LONDRES, POR VOLTA DE 1900', 540, 400, 56, int((t - 3.48) / 0.04))
    d = ImageDraw.Draw(im)
    for j in range(5):                                   # pombos levantando voo (sobem e batem asa)
        k = t - 3.6 - 0.12 * j
        if 0 < k < 2.0:
            x = 300 + 110 * j + 220 * k; y = 1350 - 520 * k + 30 * math.sin(k * 9 + j)
            a = 18 * math.sin(k * 30 + j)
            d.line((x - 26, y - a, x, y, x + 26, y - a), fill=(70, 70, 80), width=9)
    return im


SHOT = PGN.Shot('j02', 0, T0, T1, cam, overlay=over,
                pigs=[B.jack('jack', lambda tl: dict(X=C.CAO['X'], Z=C.CAO['Z'], th=-80.0, pose='deitado', triste=1.0, orelha=-0.4))])
if __name__ == '__main__':
    SHOT.run()
