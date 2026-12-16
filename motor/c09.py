"""PLANO C9 (33,50-36,70 s): "E a explicação mais aceita até hoje... é nojenta."
PRINCÍPIOS:
- ANTECIPAÇÃO: ele se aproxima da câmera e cochicha (mão na boca) antes da revelação.
- TIMING: segura o suspense nas reticências (4 desenhos parado, só o olho mexe).
- EXAGERO: no "nojenta" a cara fica verde, a língua sai, os olhos apertam.
- SQUASH & STRETCH: o corpo encolhe de nojo (achata) e as mãos fazem "pare".
- APELO: pose legível em silhueta: braços abertos para a frente, cotovelos para fora."""
import carne_base as CB
import plano_gen as PGN
import atua as AT
import c01

T0, T1 = 33.50, 36.70
KEYS = AT.filled([
    (0.00, dict(c01.B, th=20.0, hth=14.0)),
    (0.30, dict(lean=12.0, head_dy=12.0, htilt=-6.0, arm_fk={'R': (40.0, 132.0), 'L': (4.0, 14.0)}, hand_shape={'R': 'open', 'L': 'lado'},
                lid=(0.38, 0.4, 0.2), look=(0.4, 0.0))),                                       # cochicha
    (1.20, dict(lean=13.0, head_dy=13.0)),
    (1.40, dict(look=(-0.4, 0.0))),                                                            # olha para os lados (segredo)
    (1.62, dict(look=(0.4, 0.0))),
    (1.75, dict(squash=0.96, head_dy=16.0, lean=10.0)),                                        # antecipação
    (1.92, dict(squash=0.88, head_dy=24.0, lean=-6.0, arm_fk={'R': (-60.0, -70.0), 'L': (60.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'},
                faceTint='#c9e6a0', expr='sad', teeth='grit', grit_curve=0.08, lid=(0.25, -0.6, 0.0), brow_up=-0.2, look=(0.0, 0.0), htilt=8.0)),  # "nojenta"
    (2.10, dict(squash=0.92, head_dy=18.0)),
    (3.20, dict(squash=0.91)),
])


def cam(tl):
    k = PGN.ease(tl / 1.6)
    return dict(pos=[0.05, 1.36, c01.ZE + 2.3 - 0.35 * k], look=[0.05, 1.12, c01.ZE])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 35.60:
        PGN.stamp_text(im, 'NOJENTA', 540, 1250, 120, t - 35.60, rot=-5, color=(110, 140, 40), bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('c09', 0, T0, T1, cam, main='elad',
                actors=[dict(name='elad', style='elad', XW=c01.XE, ZW=c01.ZE, fk=KEYS, feet=c01.FEET, seed=9, talk=True)], overlay=over)

if __name__ == '__main__':
    SHOT.run()
