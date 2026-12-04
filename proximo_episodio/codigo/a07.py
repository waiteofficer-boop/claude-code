"""A7 (28,32-30,62): "Foi parar no tribunal. Mas faltou prova."
PRINCÍPIOS: ENCENAÇÃO (juiz no alto, no centro; seu Bernard e o advogado embaixo, um de cada lado); TIMING (no "faltou prova" os três cruzam os braços JUNTOS);
OVERLAP (a cabeça de cada um balança 1 desenho depois dos braços); APELO (silhuetas bem diferentes: redondo, comprido e o juiz atrás da mesa)."""
import ab_base as B
import plano_gen as PGN
import atua as AT
import tribunal as TR

T0, T1 = 28.32, 30.62


def keys(th, **k):
    b = B.base(th, **k)
    return AT.filled([(0.0, b), (1.30, dict()), (1.38, dict(arm_fk={'R': (8.0, 50.0), 'L': (8.0, 50.0)})), (1.46, dict(arm_fk=dict(TR.CROSS), hand_shape={'R': 'fist', 'L': 'fist'}, squash=0.97, expr='suspicious', lid=(0.42, 0.5, 0.25))),
                      (1.60, dict(squash=1.0, htilt=6.0 * (1 if th > 0 else -1))), (2.30, dict())])


def cam(tl):
    k = PGN.ease(tl / 2.3)
    return dict(pos=[0.0, 1.90, 7.2 - 0.5 * k], look=[0.0, 0.50, -1.0])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 28.36: PGN.label(im, 'TRIBUNAL DE PARIS', 540, 230, 60, int((t - 28.36) / 0.04))
    if t >= 29.72: PGN.stamp_text(im, 'SEM PROVA', 540, 1250, 110, t - 29.72, rot=-5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('a07', 1, T0, T1, cam, main='juiz',
                actors=[TR.ator('juiz', 'juiz', TR.JUIZ, keys(0.0, expr='suspicious', lid=(0.45, 0.6, 0.25)), 7),
                        TR.ator('bernard', 'bernard', TR.BERN, keys(25.0, expr='angry', look=(0.2, -0.3)), 8),
                        TR.ator('advogado', 'advogado', TR.ADV, keys(-25.0, expr='smug', teeth='smirk'), 9)], overlay=over, zfx=TR.moveis)
if __name__ == '__main__':
    SHOT.run()
