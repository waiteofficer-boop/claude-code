"""J12 (45,46-49,15): "Já velhinho, de vez em quando ele faltava um dia. Só de vez em quando."  — CLÍMAX (rev. 3, pedido do diretor)
Três momentos, com a música bem mais suave (mix_jack.py):
 A (45,46-46,85) "Já velhinho, de vez em quando": CLOSE do Jack velhinho, focinho e sobrancelha grisalhos, andando DEVAGAR e mancando
   (a pata de trás falha: o corpo afunda de um lado a cada passo). Inteiro no quadro, acima da legenda; a câmera acompanha de lado.
 B (46,85-47,95) "ele faltava um dia.": o seu Haddock, grisalho, sozinho na porta, olha o cantinho VAZIO; suspira e encolhe.
 C (47,95-49,15) "Só de vez em quando.": NO OUTRO DIA o Jack chega atrasado, devagar, e senta no lugar de sempre; o carteiro abre um sorriso
   e se abaixa para o carinho.
PRINCÍPIOS: EMOÇÃO + TIMING (o close lento segura o olhar; o vazio dura 1,1 s); ANTECIPAÇÃO (o suspiro antes do sorriso); APELO (o velhinho
de olho cansado e rabo abanando devagar); ATUAÇÃO (o carteiro passa de triste a feliz); ARCO (o braço desce girando no ombro até a cabeça);
AÇÃO SECUNDÁRIA (o mancar; a respiração lenta do cachorro)."""
import math
import jk_base as B
import plano_gen as PGN
import atua as AT
import correio as C

T0, T1 = 45.46, 49.15
TA, TB = 46.85, 47.95                                              # cortes A|B e B|C
GRIS = lambda tl: dict(hair='#a8a8ae', hair_dk='#7a7a80', hair_lt='#cacace', stache='#b0b0b6')
KH = AT.filled([
    (0.00, B.base(60.0, look=(0.6, 0.5), arm_fk={'R': (-12.0, 18.0), 'L': (10.0, -16.0)}, expr='neutral', lean=2.0, hip=B.HIP0)),
    (TA - T0, dict(look=(0.7, 0.6), expr='neutral')),
    (TA - T0 + 0.45, dict(expr='sad', brow_up=0.3, lid=(0.30, -0.4, 0.0), squash=0.97, head_dy=8.0, shrug=-6.0, look=(0.8, 0.7))),   # o cantinho vazio: suspira
    (TB - T0 - 0.05, dict(squash=0.98, head_dy=6.0)),
    (TB - T0, dict(expr='sad', squash=0.98, look=(0.8, 0.5))),                                             # outro dia: ainda esperando
    (48.45 - T0, dict(expr='happy', eye_arc='up', teeth='grin', lid=None, brow_up=0.4, squash=1.02, head_dy=0.0, shrug=0.0, look=(0.6, 0.6))),   # ele chegou!
    (48.75 - T0, dict(lean=10.0, head_dy=6.0, hip=B.HIP0 * 0.72, arm_fk={'R': (42.0, 10.0), 'L': (10.0, -16.0)}, hand_shape={'R': 'open', 'L': 'relax'})),
    (49.00 - T0, dict(arm_fk={'R': (46.0, 6.0), 'L': (10.0, -16.0)})), (T1 - T0, dict()),
])
XA0, XA1 = C.CAO['X'] + 0.55, C.CAO['X'] + 0.05                   # A: anda devagar até o cantinho (meio metro em 1,4 s)


def st(tl):
    t = tl + T0
    if t < TA:                                                      # A: close, velhinho mancando
        k = (t - T0) / (TA - T0)
        x = XA0 + (XA1 - XA0) * k
        ph = tl * 1.5                                               # passo lento
        manca = max(0.0, math.sin(2 * math.pi * ph)) ** 2           # afunda num lado só (a pata de trás falha)
        return dict(X=x, Z=C.CAO['Z'] + 0.05, th=-80.0, pose='trote', fase=ph, velho=1.0, orelha=0.1, olhar=(-0.4, 0.1),
                    hy=-0.018 * manca, sq=0.05 * manca, rabo=tl * 0.5, resp=tl / 2.2, triste=0.15)
    if t < TB:                                                      # B: ele falta (fora de quadro)
        return dict(X=6.0, Z=C.CAO['Z'], th=-80.0)
    k = min(1.0, (t - TB) / 0.55)                                   # C: chega atrasado, devagar, e senta
    x = C.CAO['X'] + 0.55 * (1 - PGN.ease(k)) + 0.02
    ph = tl * 1.5; manca = max(0.0, math.sin(2 * math.pi * ph)) ** 2 if k < 1 else 0.0
    return dict(X=x, Z=C.CAO['Z'] + 0.05, th=-80.0, pose='trote' if k < 1 else 'sentado', fase=ph, velho=1.0, feliz=0.6 if k >= 1 else 0.0,
                orelha=0.2, olhar=(-0.4, 0.8), rabo=tl * 1.0, hy=-0.015 * manca, resp=tl / 2.0)


CA = (-0.15, 0.7, -0.15)                                                # ajuste do close A (_fit)
PB = (52, -0.15)                                                      # (fov, pedestal) dos planos B e C


def _closeA(tl):
    x = st(tl)['X'] + 0.15
    return dict(pos=[x - 0.10, 0.42, C.CAO['Z'] + 1.25], look=[x - 0.05, 0.30, C.CAO['Z']])


def _BC(tl):
    t = tl + T0
    if t < TB:                                                      # B: o carteiro e o cantinho vazio, empurra devagar
        return C.cam_padrao(t - TA, TB - TA, x=1.12, z0=4.6, dz=0.25)
    return C.cam_padrao(t - TB, T1 - TB, x=1.08, z0=4.6, dz=0.35)


def cam(tl):
    if tl + T0 < TA:
        return B.fix_close(_closeA, *CA)(tl)
    return B.fix(_BC, *PB)(tl)


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t < TA and t >= 45.5: PGN.label(im, 'ANOS DEPOIS...', 540, 220, 50, int((t - 45.5) / 0.04))
    if TB <= t < TB + 1.0: PGN.label(im, 'NO OUTRO DIA...', 540, 220, 50, int((t - TB) / 0.04))
    if t >= 48.18: PGN.stamp_text(im, 'SÓ DE VEZ EM QUANDO', 540, 1770, 74, t - 48.18, rot=-4, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j12', 0, T0, T1, cam, main='haddock', main_t0=TA - T0, cuts=(int(round((TA - T0) * 24)), int(round((TB - T0) * 24))),
                pigs=[B.jack('jack', st, on=lambda tl: not (TA <= tl + T0 < TB))],
                actors=[C.had(KH, seed=13, cast=GRIS, on=lambda tl: tl + T0 >= TA)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
