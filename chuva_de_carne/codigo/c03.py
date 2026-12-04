"""PLANO C3 (9,50-17,30 s): "A dona Crouch tava no quintal fazendo sabão... quando começou a cair carne crua! Pedaço do tamanho de uma moeda...
pedaço do tamanho da mão!"
PRINCÍPIOS (cada um com motivo):
- AÇÃO SECUNDÁRIA: ela mexe o sabão cantarolando (cabeça balança no ritmo) -> mostra que era um dia comum antes do absurdo.
- ARCOS: a pá do sabão gira em arco dentro do caldeirão -> movimento natural do braço girando no ombro.
- ANTECIPAÇÃO: o primeiro pedaço cai no caldeirão (PLOFT) e ela trava e encolhe 1 desenho antes de olhar para cima.
- TIMING: ela SEGURA olhando para cima 4 desenhos enquanto a carne começa a cair -> dá tempo de o público entender.
- ENCENAÇÃO: a mão aberta sobe para frente da câmera, o pedaço "moeda" cai nela, legível em silhueta.
- SQUASH & STRETCH: o pedaço "do tamanho da mão" bate na cabeça: o corpo achata (0,88) e volta.
- EXAGERO + APELO: termina parada, cara de nada, com o bife na cabeça, olhando para a câmera (piada visual 1)."""
import math
import carne_base as CB
import plano_gen as PGN
import atua as AT

G = PGN.G
T0, T1 = 9.50, 17.30
XS, ZS = 0.95, -0.40            # ela, à esquerda do caldeirão (1,7; -0,6)
FEET = {'R': (540.0 - 40.0, G), 'L': (540.0 + 44.0, G)}
STIR_A = {'R': (42.0, 40.0), 'L': (8.0, 14.0)}
STIR_B = {'R': (58.0, 22.0), 'L': (8.0, 14.0)}
PALM = {'R': (30.0, 30.0), 'L': (38.0, 62.0)}       # mão esquerda aberta, palma para cima, na frente do corpo


def keys():
    B = dict(th=55.0, hth=50.0, lean=6.0, squash=1.0, head_dy=0.0, htilt=0.0, hip_tilt=0.0, sh_tilt=0.0, brow_up=0.0, expr='neutral', mouth='M',
             look=(0.4, 0.3), arm_fk=dict(STIR_A), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, shrug=0.0)
    K = [(0.0, dict(B))]
    for i in range(1, 5):                                   # mexe: 0,5 s por volta, cabeça cantarolando
        K.append((i * 0.5, dict(arm_fk=dict(STIR_B if i % 2 else STIR_A), htilt=4.0 * (1 if i % 2 else -1), head_dy=3.0 * (i % 2))))
    K += [
        (2.50, dict(arm_fk=dict(STIR_A), squash=0.95, head_dy=8.0, expr='shock', brow_up=0.2, look=(0.5, 0.5))),   # PLOFT: trava (antecipação)
        (2.75, dict(th=35.0, hth=20.0, squash=1.03, head_dy=-6.0, htilt=-8.0, look=(0.0, -1.0), brow_up=0.45, mouth='O', lean=-4.0)),  # olha para cima
        (3.10, dict(squash=1.01, head_dy=-4.0)),                                                    # SEGURA
        (3.75, dict(squash=1.0)),
        (4.20, dict(arm_fk=dict(PALM), hand_shape={'R': 'fist', 'L': 'open'}, th=28.0, hth=24.0, look=(0.2, 0.6), htilt=6.0, mouth='M', brow_up=0.1)),
        (4.60, dict(arm_fk={'R': (30.0, 30.0), 'L': (34.0, 66.0)}, squash=0.98)),                 # o pedaço "moeda" cai na palma
        (5.10, dict(look=(0.3, 0.8), htilt=10.0, expr='suspicious', lid=(0.35, 0.2, 0.1))),        # olha a moedinha de carne
        (6.00, dict(look=(0.0, -0.9), htilt=-4.0, brow_up=0.3, expr='neutral', mouth='O')),         # olha para cima de novo...
        (6.22, dict(squash=0.88, head_dy=18.0, lean=2.0, mouth='M', blink=1.0, expr='neutral')),     # PLOFT na cabeça: SQUASH
        (6.38, dict(squash=1.04, head_dy=-4.0, blink=0.0)),
        (6.46, dict(squash=1.02, arm_fk={'R': (18.0, 20.0), 'L': (24.0, 44.0)}, th=20.0, hth=14.0)),   # breakdown: braços descem em arco
        (6.55, dict(squash=1.0, head_dy=0.0, th=10.0, hth=5.0, look=(0.0, 0.0), htilt=0.0, arm_fk={'R': (6.0, 10.0), 'L': (-6.0, -10.0)},
                    hand_shape={'R': 'relax', 'L': 'relax'}, lid=(0.42, 0.0, 0.2), expr='neutral', brow_up=-0.1)),   # cara de nada para a câmera
        (7.80, dict()),
    ]
    return AT.filled(K)


def extra(tl, e):
    i = int(round(tl * 12))
    if i in (82, 86):                                        # pisca duas vezes (irregular) olhando a câmera
        return dict(blink=1.0)
    return {}


def paddle(lim, P, tl):
    """pá de madeira na mão direita, mergulhada no caldeirão"""
    if tl >= 4.2:
        return []
    h = lim['R']['hand']; el = lim['R']['el']
    m = PGN.PPM
    dx, dy = 0.30, 0.95; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    a = (h[0] - dx * 0.10 * m, h[1] - dy * 0.10 * m); b = (h[0] + dx * 0.55 * m, h[1] + dy * 0.55 * m)
    blade = [(b[0] - 0.04 * m, b[1] - 0.06 * m), (b[0] + 0.04 * m, b[1] - 0.06 * m), (b[0] + 0.045 * m, b[1] + 0.06 * m), (b[0] - 0.045 * m, b[1] + 0.06 * m)]
    return [PGN.PG.outline([a, b], '#1c1514', 0.016 * PGN.PG.S), PGN.PG.outline([a, b], '#b88a5a', 0.010 * PGN.PG.S),
            PGN.PG.region(blade, '#b88a5a'), PGN.PG.outline(blade, '#1c1514', 0.004 * PGN.PG.S, loop=True)]


def fx(f, tl, shot, info):
    L = CB.chuva(shot, f, tl, 2.9, n=46, area=(-1.8, 3.6, -3.5, 0.8), seed=31)
    a = info['actors'].get('sra')
    if a:
        S_ = lambda p: shot.to_screen(f, a, p)
        if 2.30 <= tl < 2.55:                                   # o primeiro pedaço cai no caldeirão
            p = shot.proj(f, 1.7, 1.1 + (2.55 - tl) * 18, -0.6); q = shot.proj(f, 1.7, 1.2 + (2.55 - tl) * 18, -0.6)
            L.append(PGN.sif.group(CB.bife(p[0], p[1], abs(q[1] - p[1]) * 0.9, tl * 9, 5)))
        hd = S_(a['lim']['L']['hand'])
        if 4.35 <= tl < 4.60:                                   # "moeda" caindo na palma
            L.append(PGN.sif.group(CB.bife(hd[0], hd[1] - (4.60 - tl) * 2600, 12 * a['z'] * 2.2, tl * 7, 8)))
        elif 4.60 <= tl < 6.55:
            L.append(PGN.sif.group(CB.bife(hd[0] + 4 * a['z'], hd[1] - 22 * a['z'], 12 * a['z'] * 2.2, 0.3, 8, sq=0.2)))
        top = S_((a['head'][0], a['head'][1] - 0.150 * PGN.PG.S))
        if 5.95 <= tl < 6.22:                                   # "do tamanho da mão": vem de cima
            L.append(PGN.sif.group(CB.bife(top[0], top[1] - (6.22 - tl) * 3200, 34 * a['z'] * 2.2, tl * 5, 9)))
        elif tl >= 6.22:
            sq = 0.6 if tl < 6.38 else 0.25
            L.append(PGN.sif.group(CB.bife(top[0], top[1] + 8 * a['z'], 34 * a['z'] * 2.2, 0.15, 9, sq=sq)))
    return L


def cam(tl):
    k = PGN.ease(tl / 7.8)
    if tl < 2.5:
        return dict(pos=[1.25, 1.25, ZS + 4.6 - 0.4 * k], look=[1.25, 0.95, ZS])
    return dict(pos=[1.05, 1.15, ZS + 3.7 - 0.3 * k], look=[1.05, 1.05, ZS])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if 9.55 <= t < 12.0:
        PGN.label(im, 'DONA CROUCH, FAZENDO SABÃO', 540, 170, 54, int((t - 9.55) / 0.04), fill=(40, 30, 25))
    if 11.95 <= t < 12.6:
        PGN.comic(im, 'PLOFT!', 760, 760, 92, t - 11.95)
    if 14.10 <= t < 15.7:
        PGN.stamp_text(im, 'TAMANHO DE UMA MOEDA', 540, 1250, 66, t - 14.10, rot=-4, bg=(250, 244, 226))
    if t >= 15.72:
        PGN.comic(im, 'PLAFT!', 230, 330, 90, t - 15.72) if t < 16.3 else None
        PGN.stamp_text(im, 'TAMANHO DA MÃO', 540, 1250, 76, t - 15.72, rot=3, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('c03', 0, T0, T1, cam, main='sra', cuts=(60,),
                actors=[dict(name='sra', style='sra_crouch', XW=XS, ZW=ZS, fk=keys(), feet=FEET, seed=3, extra=extra, post=paddle)],
                fx=fx, overlay=over)

if __name__ == '__main__':
    SHOT.run()
