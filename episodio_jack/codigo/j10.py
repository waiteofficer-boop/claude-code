"""J10 (34,50-40,96): "Nas férias do seu Haddock, outros carteiros tentaram levar o Jack na ronda. Ele recusou todos. Era só com ele."
PRINCÍPIOS: ATUAÇÃO (cada colega tem a sua tentativa: o gordo oferece uma linguiça, o magro assobia e chama com a mão);
TIMING (o Jack vira a cara para cada um, no ritmo: piada de recusa); EXAGERO (nariz empinado e olho fechado: "não"); ENCENAÇÃO (o calendário
das férias no alto); EMOÇÃO (no "era só com ele" ele deita olhando para a porta, esperando)."""
from PIL import ImageDraw
from math import sin as math_sin
import jk_base as B
import plano_gen as PGN
import atua as AT
import correio as C

T0, T1 = 34.50, 40.96
FEET = {'R': (500.0, PGN.G), 'L': (585.0, PGN.G)}
K2 = AT.filled([(0.0, B.base(55.0, look=(0.6, 0.7))),
                (1.70, dict(lean=6.0, head_dy=8.0, arm_fk={'R': (55.0, 40.0), 'L': (10.0, -16.0)}, hand_shape={'R': 'fist', 'L': 'relax'}, expr='happy', teeth='grin')),   # oferece a linguiça
                (2.20, dict(arm_fk={'R': (60.0, 35.0), 'L': (10.0, -16.0)})), (2.70, dict(arm_fk={'R': (55.0, 40.0), 'L': (10.0, -16.0)})),
                (4.30, dict(expr='sad', teeth=None, lean=0.0, head_dy=0.0, arm_fk={'R': (-12.0, 18.0), 'L': (10.0, -16.0)}, shrug=20.0)),   # desiste
                (6.46, dict())])
K3 = AT.filled([(0.0, B.base(-40.0, look=(-0.6, 0.6))),
                (2.40, dict(mouth='U', arm_fk={'R': (-40.0, -40.0), 'L': (60.0, 90.0)}, hand_shape={'R': 'relax', 'L': 'open'}, htilt=-8.0)),   # assobia e chama
                (2.80, dict(arm_fk={'R': (-40.0, -40.0), 'L': (60.0, 120.0)})), (3.20, dict(arm_fk={'R': (-40.0, -40.0), 'L': (60.0, 90.0)})),
                (3.60, dict(arm_fk={'R': (-40.0, -40.0), 'L': (60.0, 120.0)})),
                (4.40, dict(mouth='M', expr='sad', arm_fk={'R': (-12.0, 18.0), 'L': (10.0, -16.0)}, shrug=20.0, htilt=6.0)), (6.46, dict())])


def linguica(lim, P, tl):
    if not (1.7 <= tl < 4.3): return []
    h = lim['R']['hand']; m = PGN.PPM
    pts = [(h[0] + 0.02 * m, h[1] - 0.01 * m), (h[0] + 0.16 * m, h[1] - 0.03 * m)]
    return [PGN.PG.outline(pts, '#1c1514', 0.030 * PGN.PG.S), PGN.PG.outline(pts, '#b8583a', 0.022 * PGN.PG.S)]


def st(tl):
    t = tl + T0
    th, pose, olhar, tr, ore = -80.0, 'sentado', (0.0, 0.0), 0.0, 0.5
    if 36.2 <= t < 37.4: th, olhar = 80.0, (0.0, -0.3)               # vira a cara para a linguiça
    if 37.4 <= t < 38.8: th, olhar = -80.0, (0.6, -0.4)              # vira a cara para o assobio
    bl = None
    if 38.80 <= t < 40.10:                                            # CLOSE da recusa: vira a cara de um lado pro outro, focinho empinado,
        lado = int((t - 38.8) / 0.32) % 2                              # olho fechado ("não!"), e fica SENTADO: não sai do lugar
        th, olhar, bl, ore = (80.0 if lado else -80.0), (0.0, 0.9), 1.0, 0.2
    if t >= 40.10: pose, tr, ore, th = 'deitado', 0.5, -0.2, 80.0          # "era só com ele": deita olhando para a porta
    d = dict(X=C.CAO['X'] - 0.30, Z=C.CAO['Z'] + 0.35, th=th, pose=pose, olhar=olhar, triste=tr, orelha=ore, rabo=0.0 if t > 38.8 else tl,
             sq=0.04 if 38.8 <= t < 40.1 else 0.0)
    if bl is not None: d['blink'] = bl
    return d


RC = 38.75                                                             # corte para o close da recusa
CC = (0.05, 1.2, -0.15)
CAL = (40, 130)                                                       # calendário "14 DIAS" (canto de cima-esquerdo da placa)


def _close(tl):
    x, z = C.CAO['X'] - 0.30, C.CAO['Z'] + 0.35
    return dict(pos=[x - 0.05, 0.45, z + 1.25], look=[x, 0.33, z])


def _dois(tl):
    c = C.cam_padrao(tl, 6.4, x=1.08, z0=5.0, dz=1.4)
    dx = 0.10 + 0.12 * math_sin(tl * 0.9); c['pos'][0] += dx; c['look'][0] += dx
    return c


def cam(tl):
    t = tl + T0
    if t >= RC:
        c = B.fix_close(_close, *CC)(tl); c['pos'][2] -= 0.10 * (t - RC) / (T1 - RC); return c
    return B.fix(_dois, 46, -0.3)(tl)


def over(im, tq, tf, shot, qd):
    t = tq + T0
    d = ImageDraw.Draw(im)
    if t < 36.3:
        x0, y0 = CAL; cx = x0 + 240
        d.rounded_rectangle((x0, y0, x0 + 480, y0 + 220), 20, fill=(250, 244, 226), outline=(40, 30, 25), width=8); d.rectangle((x0, y0, x0 + 480, y0 + 70), fill=(196, 40, 40))
        d.text((cx, y0 + 36), 'FÉRIAS DO SEU HADDOCK', font=PGN.font(30), fill=(255, 255, 255), anchor='mm'); d.text((cx, y0 + 150), '14 DIAS', font=PGN.font(84), fill=(40, 30, 25), anchor='mm')
    if t >= 39.42: PGN.stamp_text(im, 'RECUSOU TODOS', 540, 1770, 92, t - 39.42, rot=-5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j10', 0, T0, T1, cam, main='c2', cuts=(int(round((RC - T0) * 24)),), pigs=[B.jack('jack', st)],
                actors=[dict(name='c2', style='carteiro2', on=lambda tl: tl + T0 < RC, XW=0.62, ZW=-2.25, fk=K2, feet=FEET, seed=10, post=lambda lim, P, tl: B.bolsa(lim, P, tl) + linguica(lim, P, tl)),
                        dict(name='c3', style='carteiro3', on=lambda tl: tl + T0 < RC, XW=1.50, ZW=-2.75, fk=K3, feet=FEET, seed=11, post=B.bolsa)], overlay=over)
SHOT.main_t1 = RC - T0
if __name__ == '__main__':
    SHOT.run()
