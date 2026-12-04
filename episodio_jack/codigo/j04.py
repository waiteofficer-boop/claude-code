"""J4 (9,30-13,05): "Um carteiro, o seu Haddock, parou... e fez um curativo no bicho."
PRINCÍPIOS: ANTECIPAÇÃO (ele para no meio do passo e olha para baixo antes de se abaixar); ARCO (os braços descem girando no ombro até o
cachorro, cotovelos para fora); AÇÃO SECUNDÁRIA (tira o rolo de atadura da bolsa; o Jack lambe a mão dele no fim);
TIMING (a faixa aparece no "curativo"); ATUAÇÃO (ele fala com o bicho: cabeça inclina, sobrancelha sobe)."""
import jk_base as B
import plano_gen as PGN
import atua as AT
import correio as C

T0, T1 = 9.30, 13.05
KH = AT.filled([
    (0.00, B.base(70.0, look=(0.5, 0.0), arm_fk={'R': (-12.0, 18.0), 'L': (10.0, -16.0)}, hip=B.HIP0)),
    (0.90, dict(look=(0.6, 0.8), htilt=8.0, brow_up=0.3, expr='sad')),                                        # "Haddock": vê o cachorro
    (1.58, dict(squash=0.96, head_dy=8.0)),                                                                    # "parou": para (antecipação)
    (1.90, dict(lean=6.0, head_dy=6.0, squash=0.97, hip=B.HIP0 * 0.84, arm_fk={'R': (40.0, 60.0), 'L': (10.0, -16.0)}, hand_shape={'R': 'fist', 'L': 'relax'})),   # começa a agachar, pega o rolo
    (2.18, dict(arm_fk={'R': (38.0, 12.0), 'L': (30.0, 18.0)}, hand_shape={'R': 'fist', 'L': 'open'}, lean=12.0, head_dy=8.0, hip=B.HIP0 * 0.70, expr='neutral', brow_up=0.1)),  # agachado: "fez um curativo"
    (2.50, dict(arm_fk={'R': (42.0, 8.0), 'L': (32.0, 14.0)})),
    (2.80, dict(arm_fk={'R': (35.0, 16.0), 'L': (28.0, 22.0)})),                                              # enrolando (vai e volta)
    (3.10, dict(arm_fk={'R': (40.0, 10.0), 'L': (31.0, 16.0)}, expr='happy', eye_arc='up')),
    (3.75, dict()),
])


def st(tl):
    t = tl + T0
    cur = t >= 12.30
    lick = t >= 12.55
    return dict(X=C.CAO['X'], Z=C.CAO['Z'], th=-80.0, pose='deitado', curativo=cur, triste=0.7 if not cur else 0.2, orelha=-0.3 if not cur else 0.3,
                olhar=(-0.6, 0.6), lingua=lick, boca=0.5 if lick else 0.0, rabo=tl * 1.5 if cur else 0.0)


def cam(tl):
    return C.cam_padrao(tl, 3.7)


LX, LY = 540, 120


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 10.20: PGN.label(im, 'SEU HADDOCK, CARTEIRO', LX, LY, 50, int((t - 10.20) / 0.04))
    if t >= 11.80: PGN.stamp_text(im, 'CURATIVO', 540, 1770, 100, t - 11.80, rot=-4, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j04', 0, T0, T1, B.fix(cam, 40, -0.2), main='haddock', pigs=[B.jack('jack', st)],
                actors=[C.had(KH, post=lambda lim, P, tl: B.bolsa(lim, P, tl) + (B.rolo(lim, P, tl, 'R') if tl + T0 >= 11.1 else []))], overlay=over)
if __name__ == '__main__':
    SHOT.run()
