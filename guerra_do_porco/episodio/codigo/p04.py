"""PLANO 4 (13,8-15,9 s): o Cutlar pega a espingarda e... PÁ!
Princípios: ANTECIPAÇÃO (ergue a espingarda, fecha um olho, prende o ar: 14,30-15,40 s), TIMING (segura 8 quadros parado antes do tiro),
EXAGERO (coice: o corpo vai para trás e o chapéu pula, 15,52 s; o porco cai tonto fora de quadro)."""
import math
import plano_gen as PGN
import personagem as PG

T0, T1 = 13.8, 15.9


def rifle(lim, P, tl):
    """Espingarda presa nas duas mãos: coronha atrás da mão R (gatilho), cano passa pela mão L."""
    r, l = lim['R']['hand'], lim['L']['hand']
    dx, dy = l[0] - r[0], l[1] - r[1]; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n
    m = PGN.PPM
    p = lambda k: (r[0] + dx * k * m, r[1] + dy * k * m)
    nx, ny = -dy, dx
    st = [p(-0.30), p(0.16)]
    stock = [(st[0][0] + nx * 0.035 * m, st[0][1] + ny * 0.035 * m), (st[1][0] + nx * 0.018 * m, st[1][1] + ny * 0.018 * m),
             (st[1][0] - nx * 0.018 * m, st[1][1] - ny * 0.018 * m), (st[0][0] - nx * 0.045 * m, st[0][1] - ny * 0.045 * m)]
    L = [PG.region(stock, '#7a4a26', desc='coronha'), PG.outline(stock, '#1c1514', 0.0045 * PG.S, loop=True, desc='coronha_c')]
    L += [PG.outline([p(0.10), p(0.82)], '#1c1514', 0.030 * m + 0.008 * PG.S, desc='cano_c'), PG.outline([p(0.10), p(0.82)], '#4a4a50', 0.030 * m, desc='cano')]
    L += [PG.outline([p(0.12), p(0.80)], '#8a8a92', 0.006 * m, desc='brilho')]
    return L

import atua as AT
XC, ZC = 0.30, 2.0
FEET = {'R': (540.0 - 60.0, PGN.G), 'L': (540.0 + 46.0, PGN.G)}
CARRY = {'R': (10.0, 30.0), 'L': (40.0, 60.0)}
AIM = {'R': (15.0, 140.0), 'L': (88.0, 2.0)}
B = dict(th=-35.0, hth=-35.0, x=540.0, lean=0.0, hip_tilt=0.0, sh_tilt=0.0, head_dy=0.0, htilt=0.0, squash=1.0, brow_up=-0.1, cap_dy=0.0,
         look=(-0.4, 0.0), arm_fk=dict(CARRY), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, expr='angry', mouth='M')
KEYS = [
    (0 / 12, dict(B)),
    (4 / 12, dict(lean=2.0, look=(-0.5, 0.05))),
    (6 / 12, dict(arm_fk={'R': (14.0, 20.0), 'L': (36.0, 50.0)}, squash=0.95, head_dy=10.0, lean=-3.0, x=536.0)),      # ANTECIPAÇÃO: abaixa a arma e o corpo
    (9 / 12, dict(arm_fk=dict(AIM), sh_up={'R': (0.0, 10.0), 'L': (2.0, 4.0)}, squash=1.02, head_dy=-2.0, lean=6.0, x=546.0,
                  hip_tilt=4.0, sh_tilt=-6.0, htilt=-4.0)),                                                                  # mira (a arma sobe em arco)
    (10 / 12, dict(arm_fk={'R': (17.0, 142.0), 'L': (92.0, 0.0)}, lean=7.0)),                                               # passa do ponto
    (11 / 12, dict(arm_fk=dict(AIM), lean=6.0, squash=1.0)),                                                                  # assenta
    (12 / 12, dict(expr='wink', brow_up=-0.25, htilt=-7.0, head_dy=4.0)),                                                    # fecha um olho, encosta o rosto
    (20 / 12, dict(squash=0.99)),                                                                                             # SEGURA 8 desenhos parado (timing)
    (21 / 12, dict(arm_fk={'R': (6.0, 150.0), 'L': (104.0, -6.0)}, lean=-14.0, x=528.0, squash=1.06, head_dy=-6.0, cap_dy=-40.0,
                   expr='shock', mouth='O', brow_up=0.4, htilt=4.0)),                                                          # PÁ: o coice joga o corpo para trás (exagero)
    (22 / 12, dict(lean=-16.0, cap_dy=-58.0, squash=1.08)),
    (23 / 12, dict(lean=-8.0, cap_dy=-18.0, squash=0.97, arm_fk={'R': (10.0, 146.0), 'L': (96.0, -2.0)})),
    (24 / 12, dict(lean=-5.0, cap_dy=0.0, squash=1.0)),
    (26 / 12, dict(lean=-4.0)),
]
FK = AT.filled(KEYS)


def cam(tl):
    sh = 0.0
    if tl >= 21 / 12:                                    # tremida do tiro: some em 4 desenhos
        sh = 0.035 * math.exp(-(tl - 21 / 12) * 9) * (1 if int(tl * 24) % 2 else -1)
    return dict(pos=[XC - 0.35 + sh, 1.42, ZC + 3.3], look=[XC - 0.35 + sh, 1.18, ZC])


def muzzle(shot, qd):
    a = qd['actors'].get('cutlar')
    if not a: return None
    r, l = a['lim']['R']['hand'], a['lim']['L']['hand']
    dx, dy = l[0] - r[0], l[1] - r[1]; n = math.hypot(dx, dy) or 1
    tip = (r[0] + dx / n * 0.84 * PGN.PPM, r[1] + dy / n * 0.84 * PGN.PPM)
    return shot.to_screen(qd['f'], dict(XW=a['XW'], ZW=a['ZW']), tip)


def overlay(im, tq, tf, shot, qd):
    t = tq + T0
    k = t - 15.52
    if 0 <= k < 0.36:
        m = muzzle(shot, qd)
        if m:
            from PIL import ImageDraw
            d = ImageDraw.Draw(im)
            if k < 0.12:                                    # clarão da boca do cano
                r = 70
                d.polygon([(m[0] + (r if i % 2 == 0 else r * 0.4) * math.cos(math.pi * i / 6), m[1] + (r if i % 2 == 0 else r * 0.4) * math.sin(math.pi * i / 6)) for i in range(12)],
                          fill=(255, 236, 120), outline=(30, 20, 20))
            PGN.comic(im, 'PÁ!', max(230, m[0] - 40), m[1] - 230, 120, k)
    return im


ACT = dict(name='cutlar', style='cutlar', XW=XC, ZW=ZC, fk=FK, feet=FEET, post=rifle, seed=4)
SHOT = PGN.Shot('plano4', 0, T0, T1, cam, actors=[ACT], overlay=overlay, main='cutlar')
KEYSHEET = [(0, 'segura a espingarda, bravo', 'POSE A POSE'), (6, 'abaixa a arma e o corpo', 'ANTECIPACAO 14,30 s'), (9, 'mira: a arma sobe em arco', 'ARCOS 14,55 s'),
            (12, 'fecha um olho', 'TIMING: segura 8 quadros'), (21, 'PA!: o coice', 'EXAGERO 15,55 s'), (22, 'o chapeu pula', 'FOLLOW-THROUGH 15,63 s')]
ARMSTRIP = (4, 24)
ARMKEY = 'L'

if __name__ == '__main__':
    SHOT.run()
