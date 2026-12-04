"""PLANO C8 (29,30-33,50 s): "Os cientistas analisaram e acharam pulmão, cartilagem e músculo."
PRINCÍPIOS:
- ENCENAÇÃO: o Elad de lado na mesa do laboratório de 1876, a lupa entre ele e o prato (o que importa fica no centro).
- EXAGERO (piada): pela lupa o olho dele fica GIGANTE.
- TIMING: cada achado bate como carimbo na sílaba forte (pulMÃO, cartiLAgem, MÚSculo).
- AÇÃO SECUNDÁRIA: a mão de trás coça o queixo enquanto ele examina.
- FOLLOW-THROUGH: a cabeça recua de leve a cada achado e volta."""
import math
import carne_base as CB
import plano_gen as PGN
import atua as AT

G = PGN.G
T0, T1 = 29.30, 33.50
XE, ZE = 1.05, -0.75
FEET = {'R': (540.0 - 60.0, G), 'L': (540.0 + 40.0, G)}
LUPA = {'R': (70.0, 95.0), 'L': (20.0, 130.0)}          # lupa na frente do rosto; a outra mão no queixo


def keys():
    B = dict(th=-55.0, hth=-50.0, lean=10.0, squash=1.0, head_dy=6.0, htilt=4.0, hip_tilt=0.0, sh_tilt=0.0, brow_up=0.1, expr='suspicious',
             lid=(0.40, 0.2, 0.2), look=(-0.6, 0.4), arm_fk=dict(LUPA), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'fist'})
    K = [(0.0, dict(B))]
    for t, w in ((1.96, 'p'), (2.66, 'c'), (3.56, 'm')):          # cada achado: recua (follow-through) e volta
        K += [(t, dict(lean=4.0, head_dy=-4.0, brow_up=0.4, expr='shock', lid=None, mouth='O')),
              (t + 0.25, dict(lean=10.0, head_dy=6.0, brow_up=0.1, expr='suspicious', lid=(0.40, 0.2, 0.2)))]
    K.append((4.2, dict()))
    return AT.filled(K)


def lupa(lim, P, tl):
    h = lim['R']['hand']; m = PGN.PPM; S_ = PGN.PG.S
    fs = -1 if P['th'] < 0 else 1
    c = (h[0] + fs * 0.07 * m, h[1] - 0.10 * m); r = 0.085 * m
    L = [PGN.PG.outline([h, (c[0] - fs * r * 0.7, c[1] + r * 0.7)], '#1c1514', 0.020 * S_), PGN.PG.outline([h, (c[0] - fs * r * 0.7, c[1] + r * 0.7)], '#7a4a2a', 0.013 * S_)]
    L.append(PGN.PG.region(PGN.PG.ellipse(c[0], c[1], r, r, 40), (0.85, 0.95, 1.0, 0.55)))
    er = r * 0.62                                             # o olho GIGANTE dentro da lupa
    L += [PGN.PG.region(PGN.PG.ellipse(c[0], c[1], er, er * 1.05, 32), '#ffffff'), PGN.PG.outline(PGN.PG.ellipse(c[0], c[1], er, er * 1.05, 32), '#1c1514', 0.004 * S_, loop=True),
          PGN.PG.region(PGN.PG.ellipse(c[0] + fs * er * 0.35, c[1] + er * 0.15, er * 0.42, er * 0.46, 24), '#3a2418'),
          PGN.PG.region(PGN.PG.ellipse(c[0] + fs * er * 0.45, c[1] - er * 0.05, er * 0.12, er * 0.12, 12), '#ffffff')]
    L.append(PGN.PG.outline(PGN.PG.ellipse(c[0], c[1], r, r, 40), '#1c1514', 0.010 * S_, loop=True))
    L.append(PGN.PG.outline(PGN.PG.ellipse(c[0], c[1], r * 0.93, r * 0.93, 40), '#c8a040', 0.006 * S_, loop=True))
    return L


def cam(tl):
    k = PGN.ease(tl / 4.2)
    return dict(pos=[0.55, 1.45, 2.9 - 0.4 * k], look=[0.55, 1.15, -1.0])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 29.30:
        PGN.label(im, 'OS CIENTISTAS ANALISARAM', 540, 200, 56, int((t - 29.30) / 0.04), fill=(40, 30, 25))
    for i, (w, ts, col) in enumerate((('PULMÃO', 31.26, (196, 40, 70)), ('CARTILAGEM', 31.96, (90, 90, 160)), ('MÚSCULO', 32.86, (170, 40, 40)))):
        if t >= ts:
            PGN.stamp_text(im, w, 300 + 160 * (i % 2), 980 + 120 * i, 72, t - ts, rot=(-6, 4, -3)[i], color=col, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('c08', 1, T0, T1, cam, main='elad',
                actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=keys(), feet=FEET, seed=8, talk=False, post=lupa)], overlay=over)

if __name__ == '__main__':
    SHOT.run()
