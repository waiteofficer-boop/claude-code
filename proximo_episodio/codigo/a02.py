"""A2 (5,80-9,20): "Clamart, pertinho de Paris. O seu Bernard plantava abóbora."
PRINCÍPIOS: ENCENAÇÃO (plano aberto: a horta, a casinha e Paris ao longe; NENHUMA cerca, que vai importar no fim);
AÇÃO SECUNDÁRIA (ele rega cantarolando, o regador balança); ARCOS (o braço do regador sobe e desce em arco); EASE IN/OUT (a câmera desce e assenta)."""
import ab_base as B
import plano_gen as PGN
import atua as AT
import canteiro as CT_

G = PGN.G
T0, T1 = 5.80, 9.20
XB, ZB = -0.3, 0.2
FEET = {'R': (540.0 - 50.0, G), 'L': (540.0 + 50.0, G)}
K = [(0.0, B.base(-40.0, arm_fk={'R': (40.0, 30.0), 'L': (10.0, -20.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, expr='happy', eye_arc='up', teeth='grin'))]
for i in range(1, 8):
    K.append((i * 0.45, dict(arm_fk={'R': (40.0 + 14.0 * (i % 2), 30.0 + 10.0 * (i % 2)), 'L': (10.0, -20.0)}, htilt=5.0 * (1 if i % 2 else -1), head_dy=3.0 * (i % 2))))
KEYS = AT.filled(K)


def regador(lim, P, tl):
    h = lim['R']['hand']; m = PGN.PPM; S_ = PGN.PG.S
    body = [(h[0] - 0.12 * m, h[1] + 0.02 * m), (h[0] + 0.06 * m, h[1] + 0.02 * m), (h[0] + 0.07 * m, h[1] + 0.20 * m), (h[0] - 0.13 * m, h[1] + 0.20 * m)]
    spout = [(h[0] - 0.12 * m, h[1] + 0.10 * m), (h[0] - 0.36 * m, h[1] + 0.02 * m)]
    L = [PGN.PG.region(body, '#8fa0aa'), PGN.PG.outline(body, '#1c1514', 0.004 * S_, loop=True), PGN.PG.outline(spout, '#1c1514', 0.012 * S_), PGN.PG.outline(spout, '#8fa0aa', 0.007 * S_)]
    for j in range(5):                                         # água
        y = h[1] + 0.02 * m + ((tl * 6 + j * 0.2) % 1.0) * 0.35 * m
        L.append(PGN.PG.region(PGN.PG.ellipse(h[0] - 0.37 * m - j * 4, y, 4, 7, 8), '#7ec8f0'))
    return L


def cam(tl):
    k = PGN.ease(tl / 2.0)
    return dict(pos=[0.0, 2.6 - 0.9 * k, 7.5 - 1.5 * k], look=[0.0, 0.9, -1.6])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 5.84: PGN.label(im, 'CLAMART, PERTO DE PARIS', 540, 250, 58, int((t - 5.84) / 0.04))
    if t >= 7.54: PGN.stamp_text(im, 'SEU BERNARD', 540, 1250, 90, t - 7.54, rot=-4, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('a02', 0, T0, T1, cam, pigs=CT_.horta(),
                actors=[dict(name='bernard', style='bernard', XW=XB, ZW=ZB, fk=KEYS, feet=FEET, seed=2, post=regador)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
