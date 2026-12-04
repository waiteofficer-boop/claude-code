"""A4 (12,30-17,14): "Alguém tinha riscado na abóbora um XINGAMENTO contra ele. Daqueles que eu não posso repetir aqui."
PRINCÍPIOS: ENCENAÇÃO (close só na abóbora: o xingamento é o assunto); TIMING (as letras aparecem uma a uma no ritmo da fala);
EXAGERO (no "não posso repetir aqui" uma tarja preta CENSURADO bate em cima, com bip); AÇÃO SECUNDÁRIA (o seu Bernard espia furioso, soltando fumaça)."""
import ab_base as B
import plano_gen as PGN
import atua as AT

G = PGN.G
T0, T1 = 12.30, 17.14
XA, ZA = 0.0, 0.0
KEYS = AT.filled([(0.0, B.base(-20.0, expr='angry', faceTint='#ffa08c', lid=(0.48, 1.2, 0.30), brow_k=1.7, brow_ang=1.3, teeth='grit', fx=['smoke'], look=(-0.5, 0.6))),
                  (2.9, dict(look=(0.3, 0.0), lid=(0.40, 0.6, 0.2))), (4.84, dict())])


def st(tl):
    t = tl + T0
    return dict(X=XA, Z=ZA, Y=0.0, cresce=1.0, txt=min(1.0, max(0.0, (t - 12.76) / 1.8)), estica=0.6, look=(0, 0))


def cam(tl):
    k = PGN.ease(tl / 4.8)
    return dict(pos=[0.15, 0.62, 1.55 - 0.25 * k], look=[0.05, 0.30, 0.0])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 13.98: PGN.stamp_text(im, 'XINGAMENTO', 540, 300, 96, t - 13.98, rot=-4, bg=(250, 244, 226)) if t < 15.2 else None
    if t >= 15.24:                                                   # tarja CENSURADO por cima do risco
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        k = min(1.0, (t - 15.24) / 0.08)
        w = int(760 * k)
        d.rectangle((540 - w // 2, 1225, 540 + w // 2, 1385), fill=(20, 18, 20))
        if k >= 1: d.text((540, 1305), 'CENSURADO', font=PGN.font(92), fill=(255, 255, 255), anchor='mm')
    return im


SHOT = PGN.Shot('a04', 0, T0, T1, cam, pigs=[B.abo('abobora', st)],
                actors=[dict(name='bernard', style='bernard', XW=-0.95, ZW=-0.6, fk=KEYS, feet={'R': (490.0, G), 'L': (590.0, G)}, seed=4)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
