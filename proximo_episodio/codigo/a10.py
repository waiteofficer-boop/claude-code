"""A10 (38,94-41,70): "O advogado ainda tentou: 'Abóbora não é jornal!'"
PRINCÍPIOS: ANTECIPAÇÃO (puxa o braço para trás e enche o peito); ARCO (o braço sobe em arco girando no ombro, cotovelo para fora);
EXAGERO (boca grande, dedo em riste no "JORNAL"); FOLLOW-THROUGH (a manga da beca passa do ponto e volta); ENCENAÇÃO (juiz desconfiado ao fundo)."""
import ab_base as B
import plano_gen as PGN
import atua as AT
import tribunal as TR

T0, T1 = 38.94, 41.70
KA = AT.filled([
    (0.00, B.base(-25.0, expr='smug', teeth='smirk', look=(-0.3, -0.3))),
    (0.80, dict(squash=0.94, head_dy=10.0, lean=4.0, arm_fk={'R': (-50.0, 40.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),     # antecipa
    (1.50, dict(squash=1.06, head_dy=-8.0, lean=-4.0, arm_fk={'R': (-165.0, 20.0), 'L': (6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'},
                expr='angry', teeth='shout', mouth='BIG', brow_k=1.6, brow_ang=1.2, htilt=-10.0)),                                                    # "ABÓBORA NÃO É JORNAL!"
    (1.62, dict(arm_fk={'R': (-172.0, 26.0), 'L': (6.0, -14.0)})),                                                                                   # passa do ponto
    (1.74, dict(arm_fk={'R': (-163.0, 18.0), 'L': (6.0, -14.0)}, squash=1.03)),
    (2.76, dict()),
])
KJ = AT.filled([(0.0, B.base(0.0, expr='suspicious', lid=(0.45, 0.6, 0.25), look=(0.6, 0.2))), (2.76, dict())])


def extra(tl, e):
    return dict(smear_k=True) if int(round(tl * 12)) == 17 else {}


def cam(tl):
    k = PGN.ease(tl / 2.7)
    return dict(pos=[TR.ADV['XW'] - 0.45, 1.60, TR.ADV['ZW'] + 4.0 - 0.3 * k], look=[TR.ADV['XW'] - 0.45, 0.92, TR.ADV['ZW'] - 1.0])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 40.46: PGN.stamp_text(im, 'NÃO É JORNAL!', 540, 1250, 100, t - 40.46, rot=-4, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('a10', 1, T0, T1, cam, main='advogado',
                actors=[TR.ator('juiz', 'juiz', TR.JUIZ, KJ, 7), TR.ator('advogado', 'advogado', TR.ADV, KA, 9, extra=extra)], overlay=over, zfx=TR.moveis)
if __name__ == '__main__':
    SHOT.run()
