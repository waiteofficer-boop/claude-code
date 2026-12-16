"""J11 (40,96-45,46): "Foram treze anos. Mais de dezenove mil quilômetros... de gratidão."
PRINCÍPIOS: TIMING (montagem: as estações passam, uma a cada segundo, sem parar de andar); ANDAR (mesmo ciclo do J7: continuidade);
ENCENAÇÃO (contador de km subindo no alto); EXAGERO (neve, folhas e sol passando); EMOÇÃO (no "gratidão" o Jack olha para o carteiro e ele para ele)."""
import math
from PIL import Image, ImageDraw
import jk_base as B
import plano_gen as PGN
import atua as AT

T0, T1 = 40.96, 45.46
EX, XW = B.andar('haddock', 90.0, -1.6)
ZH = 0.2
KH = AT.filled([(0.0, B.base(90.0, expr='happy', eye_arc='up')), (3.60, dict(look=(0.4, 0.7), expr='happy', eye_arc=None, htilt=8.0)), (4.50, dict())])
KM = (600, 110)
EST = [('PRIMAVERA', (120, 200, 120)), ('VERÃO', (255, 210, 90)), ('OUTONO', (220, 120, 50)), ('INVERNO', (150, 190, 255))]


def st(tl):
    return dict(X=XW(tl) + 0.55, Z=ZH + 0.45, th=80.0, pose='trote', fase=tl * 3.0, feliz=1.0 if tl > 3.6 else 0.5, orelha=0.7,
                olhar=(-0.3, 0.7) if tl > 3.6 else (0.3, 0.0), lingua=True, boca=0.5, rabo=tl * 3.0)


def cam(tl):
    x = XW(tl) + 0.22
    return dict(pos=[x, 1.05, ZH + 3.9], look=[x, 0.85, ZH])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    i = min(3, int((t - 40.96) / 1.0))
    nome, col = EST[i]
    im = Image.blend(im, Image.new('RGB', im.size, col), 0.18)
    d = ImageDraw.Draw(im)
    if i == 3:                                                # neve
        for j in range(40):
            x = (j * 97 + t * 60) % 1080; y = (j * 151 + t * 300) % 1920
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255))
    if i == 2:                                                # folhas
        for j in range(16):
            x = (j * 131 + t * 90) % 1080; y = (j * 211 + t * 220) % 1920
            d.ellipse((x - 12, y - 7, x + 12, y + 7), fill=(200, 100, 30), outline=(90, 40, 10), width=3)
    km = int(19000 * min(1.0, (t - 40.96) / 3.2))
    x0, y0 = KM                                               # rev. 3: contador e estação no espaço vazio, nunca no rosto
    d.rounded_rectangle((x0, y0, x0 + 440, y0 + 110), 20, fill=(250, 244, 226), outline=(40, 30, 25), width=8)
    d.text((x0 + 220, y0 + 55), '%s KM' % format(km, ',').replace(',', '.'), font=PGN.font(70), fill=(40, 30, 25), anchor='mm')
    PGN.label(im, nome, x0 + 220, y0 + 170, 40)
    tb = [(x0 - 12, y0 - 12, x0 + 452, y0 + 225)]
    if t >= 41.28 and (t < 44.6 or t >= 44.82): tb.append((180, 1640, 900, 1900))
    qd['ov_txt'] = tb
    if t >= 41.28: PGN.stamp_text(im, '13 ANOS', 540, 1770, 110, t - 41.28, rot=-5, bg=(250, 244, 226)) if t < 44.6 else None
    if t >= 44.82: PGN.stamp_text(im, 'DE GRATIDÃO', 540, 1770, 96, t - 44.82, rot=4, color=(200, 60, 80), bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j11', 1, T0, T1, B.fix(cam, 43, -0.1), main='haddock', pigs=[B.jack('jack', st)],
                actors=[dict(name='haddock', style='haddock', XW=XW, ZW=ZH, fk=KH, feet={'R': (500.0, PGN.G), 'L': (585.0, PGN.G)}, seed=12, extra=EX, post=B.bolsa)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
