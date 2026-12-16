"""PLANO C13 (48,40-53,50 s): "Ah, e um vidrinho dessa carne existe até hoje, numa universidade chamada... TRANSILVÂNIA."
PRINCÍPIOS:
- ENCENAÇÃO: só o vidrinho na vitrine, com luz de museu: nada compete com ele.
- EASE IN: a câmera chega devagar (suspense) e para no "chamada...".
- TIMING: 4 desenhos de silêncio antes do nome; o raio e o morcego batem juntos no "TRANSILVÂNIA".
- EXAGERO: trovão + morcego passando (piada com o nome da universidade)."""
import math
from PIL import Image, ImageDraw
import carne_base as CB
import plano_gen as PGN

T0, T1 = 48.40, 53.50


def cam(tl):
    k = PGN.ease(tl / 3.4)
    return dict(pos=[0.6, 1.55, 3.6 - 2.3 * k], look=[0.6, 1.62, -1.0])


def bat(d, cx, cy, s, flap):
    w = [(cx, cy), (cx - 40 * s, cy - (30 + 20 * flap) * s), (cx - 70 * s, cy - 10 * s), (cx - 55 * s, cy + 10 * s), (cx - 35 * s, cy + 2 * s), (cx - 20 * s, cy + 18 * s),
         (cx, cy + 6 * s), (cx + 20 * s, cy + 18 * s), (cx + 35 * s, cy + 2 * s), (cx + 55 * s, cy + 10 * s), (cx + 70 * s, cy - 10 * s), (cx + 40 * s, cy - (30 + 20 * flap) * s)]
    d.polygon(w, fill=(28, 22, 30))
    d.ellipse((cx - 12 * s, cy - 14 * s, cx + 12 * s, cy + 12 * s), fill=(28, 22, 30))


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 48.90:
        PGN.label(im, 'AMOSTRA DE 1876', 540, 230, 64, int((t - 48.90) / 0.05), fill=(40, 30, 25))
    if 49.82 <= t < 52.3:
        PGN.stamp_text(im, 'EXISTE ATÉ HOJE', 540, 1250, 84, t - 49.82, rot=-4, bg=(250, 244, 226))
    if t >= 52.40:
        k = t - 52.40
        if k < 0.10:                                                   # raio: clarão
            im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.75)
        elif k < 0.20:
            im = Image.blend(im, Image.new('RGB', im.size, (40, 30, 70)), 0.45)
        d = ImageDraw.Draw(im)
        bat(d, -100 + 1500 * k, 520 - 120 * math.sin(k * 5), 2.2, math.sin(t * 30))
        PGN.stamp_text(im, 'TRANSILVÂNIA', 540, 1250, 110, k, rot=-3, color=(110, 40, 150), bg=(250, 244, 226))
        if k > 0.3:
            PGN.label(im, '(UNIVERSIDADE NO KENTUCKY)', 540, 1400 - 30, 40, int((k - 0.3) / 0.03), fill=(90, 70, 60))
    return im


SHOT = PGN.Shot('c13', 2, T0, T1, cam, overlay=over)

if __name__ == '__main__':
    SHOT.run()
