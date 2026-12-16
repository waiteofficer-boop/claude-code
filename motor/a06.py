"""A6 (22,56-28,32): "Ele foi na outra abóbora: xingamento. Na outra: xingamento. A horta INTEIRA xingando o seu Bernard!"
PRINCÍPIOS: RITMO/TIMING (cada abóbora virada bate no "xingamento", igual a um refrão); ANTECIPAÇÃO (ele hesita antes de virar a terceira);
EXAGERO (piada visual: a horta inteira "xingando" com boquinhas e balões #@!%); ENCENAÇÃO (a câmera abre e mostra todas de uma vez);
APELO (ele termina no meio, furioso, soltando fumaça, punhos fechados)."""
import ab_base as B
import plano_gen as PGN
import atua as AT
import canteiro as CT_

G = PGN.G
T0, T1 = 22.56, 28.32
XB, ZB = -0.4, -0.2
KEYS = AT.filled([
    (0.00, B.base(-35.0, expr='suspicious', look=(-0.6, 0.6), lean=-8.0, head_dy=10.0)),
    (1.20, dict(lean=-12.0, head_dy=16.0, arm_fk={'R': (40.0, 50.0), 'L': (40.0, 50.0)}, hand_shape={'R': 'open', 'L': 'open'})),
    (1.38, dict(expr='shock', mouth='O', brow_up=0.4)),                                                          # "xingamento" (1)
    (2.10, dict(expr='suspicious', mouth='M', look=(-0.9, 0.3), htilt=-6.0)),
    (2.55, dict(lean=-14.0, head_dy=18.0)),                                                                       # hesita
    (2.72, dict(expr='shock', mouth='O', brow_up=0.5)),                                                          # "xingamento" (2)
    (3.30, dict(lean=-6.0, head_dy=6.0, arm_fk={'R': (10.0, 30.0), 'L': (10.0, 30.0)}, look=(0.0, 0.0), htilt=0.0)),
    (3.50, dict(th=-15.0, hth=-10.0, lean=0.0, head_dy=0.0, arm_fk={'R': (-8.0, 14.0), 'L': (8.0, -14.0)})),
    (3.62, dict(squash=0.92, head_dy=12.0)),
    (5.10, dict(squash=1.04, expr='angry', faceTint='#ff9f8c', lid=(0.50, 1.3, 0.32), brow_k=1.8, brow_ang=1.4, teeth='grit', fx=['smoke', 'vein'],
                arm_fk={'R': (-30.0, 20.0), 'L': (30.0, -20.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),           # "seu Bernard!": FURIOSO
    (5.76, dict(squash=1.0)),
])


def txt(i, tl):
    t = tl + T0
    if i == 0: return 1.0 if t >= 23.94 else 0.0
    if i == 4: return 1.0 if t >= 25.28 else 0.0
    return 1.0 if t >= 26.06 else 0.0


def boca(i, tl):
    t = tl + T0
    return (0.3 + 0.7 * abs(((t * 6 + i * 0.37) % 2) - 1)) if t >= 26.40 else 0.0


def cam(tl):
    t = tl + T0
    if t < 26.06:
        return dict(pos=[XB - 0.7, 1.35, ZB + 3.8], look=[XB - 0.7, 0.70, ZB - 1.0])
    k = PGN.ease((t - 26.06) / 0.9)
    return dict(pos=[0.0, 1.3 + 1.4 * k, ZB + 3.0 + 3.0 * k], look=[0.0, 0.6 - 0.2 * k, -1.6])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    for ts, x, y in ((23.94, 300, 470), (25.28, 220, 360)):
        if ts <= t < ts + 0.7: PGN.comic(im, '#@!%', x, y, 80, t - ts)
    if t >= 26.40:                                             # balões de xingamento saindo das abóboras
        for j, (x, y) in enumerate(((200, 700), (520, 600), (860, 720), (330, 900), (760, 930))):
            if t >= 26.40 + 0.12 * j: PGN.comic(im, '#@!%', x, y, 56, t - 26.40 - 0.12 * j, col=(255, 240, 200))
    if t >= 27.58: PGN.stamp_text(im, 'A HORTA INTEIRA!', 540, 1250, 92, t - 27.58, rot=-4, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('a06', 0, T0, T1, cam, main='bernard', cuts=(84,), pigs=CT_.horta(txt_on=txt, boca=boca),
                actors=[dict(name='bernard', style='bernard', XW=XB, ZW=ZB, fk=KEYS, feet={'R': (490.0, G), 'L': (590.0, G)}, seed=6)], overlay=over)
SHOT.main_t1 = 26.06 - T0
if __name__ == '__main__':
    SHOT.run()
