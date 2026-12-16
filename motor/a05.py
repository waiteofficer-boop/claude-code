"""A5 (17,14-22,56): "E riscaram quando a abóbora era pequenininha. Ela cresceu... e o xingamento cresceu JUNTO!"
PRINCÍPIOS: SQUASH & STRETCH (as letras esticam como borracha enquanto a abóbora incha); TIMING (time-lapse: dia e noite piscando, o crescimento acelera);
EASE IN/OUT (cresce devagar, acelera, e assenta com um pulinho); EXAGERO (no "JUNTO!" o risco já ocupa a abóbora inteira)."""
import math
from PIL import Image
import ab_base as B
import plano_gen as PGN

T0, T1 = 17.14, 22.56


def st(tl):
    t = tl + T0
    if t < 17.82:
        c, e = 0.0, 0.0
    else:
        k = PGN.ease((t - 19.82) / 1.9); c = 0.05 + 0.95 * k; e = 0.95 * k
    sq = 0.0
    if 21.74 <= t < 21.9: sq = -0.25
    elif 21.9 <= t < 22.05: sq = 0.2
    return dict(X=0.0, Z=0.0, Y=0.0, cresce=c, txt=min(1.0, max(0.0, (t - 17.26) / 0.5)), estica=e, sq=sq)


def cam(tl):
    return dict(pos=[0.12, 0.60, 1.55], look=[0.05, 0.30, 0.0])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if 17.26 <= t < 17.8:                                      # a mão riscando (uma ponta de faca de desenho)
        PGN.comic(im, 'RISC RISC', 540, 330, 70, t - 17.26)
    if 19.82 <= t < 21.7:                                      # time-lapse: dia/noite
        n = int((t - 19.82) * 8)
        if n % 2:
            im = Image.blend(im, Image.new('RGB', im.size, (20, 30, 70)), 0.45)
        PGN.label(im, 'DIAS DEPOIS...', 540, 250, 56)
    if t >= 21.74: PGN.stamp_text(im, 'CRESCEU JUNTO!', 540, 330, 100, t - 21.74, rot=-4, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('a05', 0, T0, T1, cam, pigs=[B.abo('abobora', st)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
