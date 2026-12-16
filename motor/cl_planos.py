"""O COLLIE QUE DESOBEDECEU (Tundergarth, Escócia, 1923) — os 15 planos (c01..c15), tempos pela narração (vo_collie/palavras.json).
Cenários: 0 morro e chalé | 1 campo de turfa | 2 morro à noite | 3 manhã: muro de pedra de 1,5 m e o junco.
Regras do diretor: texto nunca no rosto; protagonista (collie) inteiro acima da faixa da legenda; clímax em close; rosto com 5% de margem;
plano geral <= 1,2 s; algo novo a cada 2-4 s; braço não sai do quadro; nada parado > 0,5 s (vida + traço tremendo)."""
import math
import cl_base as B
import plano_gen as PGN
import atua as AT

G = PGN.G
W = B.W
FEET = {'R': (540.0 - 60.0, G), 'L': (540.0 + 50.0, G)}
FEETH = {'R': (500.0, G), 'L': (585.0, G)}
HIP0 = B.HIP0
CR = dict(bg=(250, 244, 226))
ease = PGN.ease
SH = {}


def stamp(im, txt, t, t0, size=110, rot=-5, col=(196, 40, 40), y=1770, t1=None):
    if t >= t0 and (t1 is None or t < t1):
        PGN.stamp_text(im, txt, 540, y, size, t - t0, rot=rot, color=col, bg=(250, 244, 226))


def lab(im, txt, t, t0, x=540, y=170, size=50, t1=None):
    if t >= t0 and (t1 is None or t < t1):
        PGN.label(im, txt, x, y, size, int((t - t0) / 0.04))


def lin(a, b, k):
    return a + (b - a) * max(0.0, min(1.0, k))


# ====================================================================== c01 GANCHO (0,00-6,30)
T0, T1 = 0.0, 6.30
CUT1 = 3.583                                                     # corte para o close do collie (no "e quem achou")
XE, ZE = 0.0, 0.6
XC, ZC = 0.64, 1.00
E_INI = B.elad_base(th=20.0, hth=16.0, arm_fk={'R': (20.0, 40.0), 'L': (35.0, 85.0)}, hand_shape={'R': 'relax', 'L': 'fist'}, expr='happy', htilt=-3.0)
K01 = AT.filled([
    (0.00, dict(E_INI)),
    (0.25, dict(arm_fk={'R': (-60.0, 40.0), 'L': (38.0, 90.0)}, htilt=-6.0, lean=4.0)),
    (0.50, dict(arm_fk={'R': (-150.0, 18.0), 'L': (40.0, 95.0)}, hand_shape={'R': 'point', 'L': 'fist'}, htilt=-9.0, look=(0.4, 0.6))),   # "menino": aponta
    (0.67, dict(arm_fk={'R': (-144.0, 26.0), 'L': (40.0, 95.0)})),                                                               # assenta
    (1.20, dict(arm_fk={'R': (-60.0, 70.0), 'L': (45.0, 100.0)}, hand_shape={'R': 'open', 'L': 'fist'}, htilt=6.0, look=(0.3, 0.2))),   # mostra o gorro
    (1.80, dict(squash=0.94, head_dy=12.0, arm_fk={'R': (-30.0, 80.0), 'L': (40.0, 95.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),   # antecipação
    (1.92, dict(squash=1.0, head_dy=2.0, arm_fk={'R': (-50.0, 10.0), 'L': (40.0, 95.0)})),                                     # breakdown
    (2.00, dict(squash=1.07, head_dy=-8.0, arm_fk={'R': (-55.0, -28.0), 'L': (42.0, 95.0)}, hand_shape={'R': 'open', 'L': 'fist'},
                expr='shock', brow_up=0.6, spike=0.6)),                                                                          # "TRÊS": TAKE
    (2.17, dict(squash=1.09, arm_fk={'R': (-58.0, -32.0), 'L': (42.0, 95.0)}, spike=0.8)),
    (2.40, dict(squash=1.03, arm_fk={'R': (-52.0, -26.0), 'L': (42.0, 95.0)}, spike=0.4)),
    (2.95, dict(squash=1.0, spike=0.0, brow_up=0.2, expr='sad', arm_fk={'R': (40.0, 115.0), 'L': (42.0, 110.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, shrug=12.0, htilt=4.0)),  # "geada": se encolhe de frio
    (3.17, dict(shrug=0.0, htilt=-4.0)), (3.40, dict(shrug=12.0, htilt=4.0)), (3.583, dict(shrug=0.0)),
    (6.30, dict()),
])


def c01_cao(tl):
    t = tl + T0
    vira = t >= W('desobedeceu')                                  # vira a cara: teimoso, focinho pra cima
    d = dict(X=XC, Z=ZC, th=-75.0 if not vira else 78.0, pose='sentado', feliz=0.0 if vira else 0.6, orelha=0.8, olhar=(-0.6, 0.4) if not vira else (0.0, 0.9))
    if vira and t < W('desobedeceu') + 0.6:
        d['blink'] = 1.0
    if W('cachorro') <= t < W('desobedeceu'):                    # "um cachorro": levanta as orelhas e olha pra câmera
        d.update(orelha=1.0, olhar=(-0.2, 0.1), feliz=1.0)
    return d


def c01_cam(tl):
    t = tl + T0
    if t < CUT1:
        k = ease(min(1.0, tl / 1.6))
        return dict(pos=[0.40 + 0.10 * (1 - k), 1.00, ZE + 3.6 + 0.8 * (1 - k)], look=[0.40, 0.82, ZE])
    k = ease((t - CUT1) / (T1 - CUT1))
    return dict(pos=[XC - 0.10, 0.50, ZC + 1.9 - 0.25 * k], look=[XC + 0.05, 0.36, ZC])


def c01_over(im, tq, tf, shot, qd):
    t = tq + T0
    stamp(im, '3 NOITES', t, W('três'), 120, t1=CUT1)
    stamp(im, 'DESOBEDECEU', t, W('desobedeceu'), 96, rot=4)
    return im


_c01f = B.fix(c01_cam, 49, -0.10)
_c01c = B.fix_close(_c01f, -0.05, 0.6, -0.15)            # close do collie: ajuste do _fit
SH['c01'] = PGN.Shot('c01', 0, T0, T1, lambda tl: _c01c(tl) if tl + T0 >= CUT1 else _c01f(tl), main='elad', cuts=(int(round(CUT1 * 24)),),
                     pigs=[B.cao('collie', c01_cao)],
                     actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=K01, feet=FEET, seed=1, talk=True, on=lambda tl: tl + T0 < CUT1,
                                  extra=lambda tl, e: dict(smear_k=True) if int(round(tl * 12)) in (4, 5, 23, 24) else {},
                                  post=lambda lim, P, tl: B.gorro(lim, P, tl, 'L'))], overlay=c01_over)
SH['c01'].main_t1 = CUT1
E_LOOP = dict(E_INI)                                             # pose do 1º quadro (o c15 termina nela)


# ====================================================================== c02 ESCÓCIA, 1923 (6,30-10,70)
T0b, T1b = 6.30, 10.70


def c02_cam(tl):
    k = ease(max(0.0, (tl - 0.9) / 2.6)) * 0.9 + 0.1 * min(1.0, tl / 0.9)        # geral só ~1 s, depois desce e aproxima
    return dict(pos=[lin(0.0, 0.5, k), lin(2.8, 1.25, k), lin(10.0, 4.8, k)], look=[lin(0.0, 0.5, k), lin(1.4, 0.75, k), lin(-4.0, -1.2, k)])


def _ov(x0, z0, dx, ph):
    def st(tl):
        t = tl + T0b
        x = x0 + dx * tl
        come = (int(tl * 1.3 + ph) % 3 == 0)
        return dict(X=x, Z=z0, th=80.0 if dx >= 0 else -80.0, pose='come' if come and abs(dx) < 0.05 else 'trote', fase=tl * 2.2 + ph,
                    blink=1.0 if (tl + ph) % 2.6 < 0.08 else 0.0)
    return st


def c02_over(im, tq, tf, shot, qd):
    t = tq + T0b
    lab(im, 'ESCÓCIA, 1923', t, W('escócia'), x=540, y=170, size=58)
    stamp(im, 'FAZENDA DE OVELHAS', t, W('ovelhas'), 78, rot=-3)
    return im


SH['c02'] = PGN.Shot('c02', 0, T0b, T1b, c02_cam,
                     pigs=[B.ovelha_('ov1', _ov(-0.4, -0.5, 0.10, 0.0)), B.ovelha_('ov2', _ov(1.2, -1.2, 0.0, 0.7)), B.ovelha_('ov3', _ov(0.3, 0.3, 0.16, 1.3)),
                           B.ovelha_('ov4', _ov(1.9, -0.2, -0.08, 2.1))], overlay=c02_over)


# ====================================================================== c03 A MÃE NA TURFA, O MENINO E A IRMÃ (10,70-13,45)
T0c, T1c = 10.70, 13.45
XM, ZM = -0.55, -0.9
XI, ZI = 0.30, -0.45
XB, ZB = 1.00, -0.25


def pa(lim, P, tl):
    """pá de turfa na mão da mãe"""
    h = lim['R']['hand']; m = PGN.PPM
    top = (h[0] - 0.04 * m, h[1] - 0.22 * m); bot = (h[0] + 0.10 * m, h[1] + 0.55 * m)
    blade = [(bot[0] - 0.06 * m, bot[1] - 0.02 * m), (bot[0] + 0.06 * m, bot[1] - 0.02 * m), (bot[0] + 0.05 * m, bot[1] + 0.12 * m), (bot[0] - 0.05 * m, bot[1] + 0.12 * m)]
    return [B.PG.outline([top, bot], '#1c1514', 0.018 * B.PG.S), B.PG.outline([top, bot], '#8a5a32', 0.011 * B.PG.S), B.PG.region(blade, '#7a7a80'),
            B.PG.outline(blade, '#1c1514', 0.005 * B.PG.S, loop=True)]


def _cava(t0, n, per=0.5):
    ks = [(0.0, B.base(55.0, arm_fk={'R': (20.0, 40.0), 'L': (30.0, 50.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, lean=6.0, expr='neutral', look=(0.5, 0.6)))]
    for i in range(n):
        a = i * per
        ks += [(a + 0.17, dict(lean=14.0, head_dy=6.0, arm_fk={'R': (35.0, 20.0), 'L': (45.0, 30.0)}, squash=0.97)),         # finca a pá
               (a + 0.33, dict(lean=4.0, head_dy=-2.0, arm_fk={'R': (5.0, 60.0), 'L': (20.0, 70.0)}, squash=1.02))]          # levanta a turfa
    return ks


K03M = AT.filled(_cava(0.0, 5) + [(2.75, dict())])
K03I = AT.filled([(0.0, B.base(-40.0, expr='happy', eye_arc='up', teeth='grin', arm_fk={'R': (-60.0, -40.0), 'L': (60.0, 40.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                  (0.25, dict(squash=0.92, head_dy=10.0)), (0.42, dict(squash=1.08, head_dy=-12.0, arm_fk={'R': (-120.0, -20.0), 'L': (120.0, 20.0)})),   # pula
                  (0.67, dict(squash=1.0, head_dy=0.0, arm_fk={'R': (-60.0, -40.0), 'L': (60.0, 40.0)})),
                  (1.17, dict(squash=0.92, head_dy=10.0)), (1.33, dict(squash=1.08, head_dy=-12.0, arm_fk={'R': (-120.0, -20.0), 'L': (120.0, 20.0)})),
                  (1.58, dict(squash=1.0, head_dy=0.0, arm_fk={'R': (-60.0, -40.0), 'L': (60.0, 40.0)})), (2.75, dict())])
K03B = AT.filled([(0.0, B.base(-60.0, expr='happy', eye_arc='up', teeth='grin', arm_fk={'R': (40.0, 60.0), 'L': (40.0, 60.0)}, hand_shape={'R': 'open', 'L': 'open'})),
                  (0.17, dict(arm_fk={'R': (60.0, 100.0), 'L': (60.0, 100.0)})), (0.33, dict(arm_fk={'R': (40.0, 60.0), 'L': (40.0, 60.0)})),   # bate palma
                  (0.50, dict(arm_fk={'R': (60.0, 100.0), 'L': (60.0, 100.0)})), (0.67, dict(arm_fk={'R': (40.0, 60.0), 'L': (40.0, 60.0)})),
                  (1.20, dict(htilt=10.0)), (1.60, dict(htilt=-8.0)), (2.0, dict(arm_fk={'R': (60.0, 100.0), 'L': (60.0, 100.0)})),
                  (2.17, dict(arm_fk={'R': (40.0, 60.0), 'L': (40.0, 60.0)})), (2.75, dict())])


def c03_cam(tl):
    k = ease(tl / 2.75)
    return dict(pos=[0.25, 1.05, 3.8 - 0.3 * k], look=[0.25, 0.70, -0.5])


def c03_over(im, tq, tf, shot, qd):
    t = tq + T0c
    lab(im, 'O CAMPO DE TURFA', t, W('turfa'), x=540, y=170, size=50)
    return im


SH['c03'] = PGN.Shot('c03', 1, T0c, T1c, B.fix(c03_cam, 54, -0.10), main='mae',
                     actors=[dict(name='mae', style='mae', XW=XM, ZW=ZM, fk=K03M, feet=FEETH, seed=31, post=pa),
                             dict(name='irma', style='irma', XW=XI, ZW=ZI, fk=K03I, feet=FEETH, seed=32),
                             dict(name='menino', style='menino', XW=XB, ZW=ZB, fk=K03B, feet=FEETH, seed=33)], overlay=c03_over)


# ====================================================================== c04 O PEQUENO CANSOU, DEITOU... E DORMIU (13,45-16,75)
T0d, T1d = 13.45, 16.75
tc, td, tz = W('cansou') - T0d, W('deitou') - T0d, W('dormiu') - T0d
K04 = AT.filled([
    (0.0, B.base(-25.0, expr='happy', arm_fk={'R': (30.0, 50.0), 'L': (30.0, 50.0)}, hand_shape={'R': 'open', 'L': 'open'}, hip=HIP0)),
    (tc - 0.2, dict(expr='neutral', lid=(0.35, 0.0, 0.0))),
    (tc, dict(mouth='O', lid=(0.6, 0.0, 0.0), arm_fk={'R': (-150.0, 30.0), 'L': (150.0, -30.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, squash=1.05)),  # boceja e espreguiça
    (tc + 0.5, dict(mouth=None, lid=(0.55, 0.0, 0.0), arm_fk={'R': (20.0, 40.0), 'L': (20.0, 40.0)}, squash=1.0)),
    (td, dict(hip=HIP0 * 0.94, head_dy=6.0, lean=5.0)),                                                    # "deitou": encolhe de sono
    (td + 0.4, dict(hip=HIP0 * 0.90, head_dy=12.0, lean=8.0, arm_fk={'R': (50.0, 90.0), 'L': (50.0, 90.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
    (tz - 0.2, dict(lid=(0.8, 0.0, 0.0), htilt=10.0)),
    (tz, dict(lid=(1.0, 0.0, 0.0), blink=1.0, htilt=18.0, head_dy=16.0)),                                                       # "dormiu": a cabeça tomba
    (3.30, dict(htilt=20.0)),
])


def c04_cam(tl):
    k = ease(tl / 3.3)
    return dict(pos=[XB - 0.05, 0.62 - 0.06 * k, ZB + 1.9 - 0.30 * k], look=[XB + 0.02, 0.42 - 0.06 * k, ZB])


def c04_over(im, tq, tf, shot, qd):
    t = tq + T0d
    if t >= W('dormiu') + 0.1:
        B.zzz(im, 900, 230, t, 48)
    return im


SH['c04'] = PGN.Shot('c04', 1, T0d, T1d, B.fix(c04_cam, 44, 0.0), main='menino',
                     actors=[dict(name='menino', style='menino', XW=XB, ZW=ZB, fk=K04, feet=FEETH, seed=41)], overlay=c04_over)


# ====================================================================== c05 QUANDO VOLTARAM... SUMIDO (16,75-19,20)
T0e, T1e = 16.75, 19.20
tv, ts = W('voltaram') - T0e, W('sumido') - T0e
K05M = AT.filled([
    (0.0, B.base(60.0, expr='neutral', arm_fk={'R': (10.0, 30.0), 'L': (10.0, 30.0)}, hand_shape={'R': 'relax', 'L': 'relax'})),
    (tv, dict(th=45.0, hth=25.0, look=(0.3, 0.2), arm_fk={'R': (4.0, 10.0), 'L': (4.0, 10.0)})),                # começa a virar (braços colados)
    (tv + 0.33, dict(th=25.0, hth=5.0)), (tv + 0.67, dict(th=3.0, hth=-15.0)),
    (tv + 1.0, dict(th=-20.0, hth=-30.0, look=(0.5, 0.2), expr='happy')),                                   # vira pra chamar o menino
    (ts - 0.25, dict(squash=0.95, head_dy=8.0, expr='neutral', brow_up=0.4)),                               # vê o capim vazio: antecipação
    (ts, dict(squash=1.07, head_dy=-8.0, expr='shock', mouth='O', arm_fk={'R': (-115.0, 135.0), 'L': (115.0, -135.0)}, hand_shape={'R': 'open', 'L': 'open'})),   # mãos no rosto
    (ts + 0.17, dict(squash=1.09)), (ts + 0.40, dict(squash=1.03)), (2.45, dict(squash=1.02)),
])
K05I = AT.filled([
    (0.0, B.base(-40.0, expr='happy', arm_fk={'R': (10.0, 30.0), 'L': (10.0, 30.0)})),
    (ts - 0.1, dict(expr='shock', mouth='O', arm_fk={'R': (-75.0, 0.0), 'L': (10.0, 30.0)}, hand_shape={'R': 'point', 'L': 'relax'}, lean=6.0)),   # aponta o lugar vazio
    (2.45, dict()),
])


def c05_cam(tl):
    k = ease(max(0.0, (tl - tv) / 1.2))
    return dict(pos=[0.0, 1.05, 3.8 - 0.4 * k], look=[0.0, 0.75, -0.6])


def c05_over(im, tq, tf, shot, qd):
    t = tq + T0e
    stamp(im, 'SUMIU', t, W('sumido'), 130, rot=-6)
    return im


SH['c05'] = PGN.Shot('c05', 1, T0e, T1e, B.fix(c05_cam, 46, -0.05), main='mae',
                     actors=[dict(name='mae', style='mae', XW=XM, ZW=ZM, fk=K05M, feet=FEETH, seed=51),
                             dict(name='irma', style='irma', XW=XI, ZW=ZI, fk=K05I, feet=FEETH, seed=52)], overlay=c05_over)


# ====================================================================== c06 VIZINHOS E POLÍCIA PROCURARAM TRÊS DIAS. NADA. (19,20-22,45)
T0f, T1f = 19.20, 22.45
EXP, XWP = B.andar('policial_annan', 90.0, -0.95)
CUT6 = 20.583
tn = W('nada') - T0f
KP = AT.filled([(0.0, B.base(90.0, expr='neutral', look=(0.6, 0.0))), (tn, dict(expr='sad')), (3.25, dict())])
K06M = AT.filled([
    (0.0, B.base(-20.0, expr='sad', brow_up=0.4, arm_fk={'R': (-110.0, 140.0), 'L': (110.0, -140.0)}, hand_shape={'R': 'open', 'L': 'open'}, mouth='O')),   # chama, mãos em concha
    (0.5, dict(lean=-6.0, head_dy=-6.0)), (1.0, dict(lean=4.0, head_dy=4.0, mouth='A')), (1.5, dict(lean=-6.0, head_dy=-6.0, mouth='O')),
    (tn - 0.2, dict(lean=0.0, head_dy=0.0)),
    (tn, dict(arm_fk={'R': (10.0, 30.0), 'L': (10.0, 30.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, shrug=16.0, head_dy=10.0, mouth=None, expr='sad')),   # "Nada.": desaba
    (3.25, dict(shrug=10.0)),
])


TB6 = CUT6 - T0f                                                # B: busca no morro
TC6 = W('nada') - 0.05 - T0f                                    # C: "Nada." a mãe de perto
LENTO6 = dict(adj='busca: passo lento, olhando o chão', step=0.55, T=18, bob=1.2, sway=0.010, tilt=2.0, lift=1.5, arm=12, elbow=0.6, lean=4.0, twist=5)
EXV6, XWV6_ = B.andar('vizinho', -90.0, 4.6, dirx=-1, perfil=LENTO6)
EXQ6, XWQ6_ = B.andar('policial_annan', -90.0, 3.5, dirx=-1)
XWV6 = lambda tl: XWV6_(max(0.0, tl - TB6)); XWQ6 = lambda tl: XWQ6_(max(0.0, tl - TB6))
KV6 = AT.filled([(0.0, B.base(-90.0, expr='sad', look=(-0.4, -0.7), brow_up=0.3)), (0.7, dict(look=(-0.6, 0.2))), (1.4, dict(look=(-0.3, -0.8))), (3.25, dict())])
KQ6 = AT.filled([(0.0, B.base(-90.0, expr='neutral', look=(-0.6, -0.5))), (0.8, dict(look=(-0.2, -0.9))), (3.25, dict())])


def c06_cam(tl):
    t = tl + T0f
    if tl >= TC6:                                               # corte: a mãe de perto ("Nada.")
        k = ease((tl - TC6) / (T1f - T0f - TC6))
        return dict(pos=[0.95, 1.10, -0.3 + 2.4 - 0.2 * k], look=[0.95, 0.95, -0.3])
    if t >= CUT6:                                               # a busca: acompanha os dois andando no morro, olhando o chão
        mx = (XWV6(tl) + XWQ6(tl)) / 2 + 0.1
        return dict(pos=[mx, 1.10, -2.0 + 5.3], look=[mx, 0.82, -2.0])
    x = 0.20 + 0.15 * ease(tl / 1.4)
    return dict(pos=[x, 1.05, 4.0], look=[x, 0.78, -0.6])


def c06_over(im, tq, tf, shot, qd):
    t = tq + T0f
    lab(im, '3 DIAS DE BUSCA', t, W('três', 1), x=540, y=1770, size=52, t1=W('nada'))
    stamp(im, 'NADA', t, W('nada'), 130, rot=5)
    return im


_inB6 = lambda tl: TB6 <= tl < TC6
SH['c06'] = PGN.Shot('c06', 0, T0f, T1f, B.fix(c06_cam, 54, -0.10), main='mae', cuts=(int(round(TB6 * 24)), int(round(TC6 * 24))),
                     actors=[dict(name='policial', style='policial_annan', XW=XWP, ZW=-1.2, fk=KP, feet=FEETH, seed=61, extra=EXP, on=lambda tl: tl + T0f < CUT6,
                                  post=lambda lim, P, tl: B.lanterna(lim, P, tl, 'R', luz=False)),
                             dict(name='mae', style='mae', XW=0.95, ZW=-0.3, fk=K06M, feet=FEETH, seed=62, on=lambda tl: not _inB6(tl)),
                             dict(name='vizinho', style='vizinho', XW=XWV6, ZW=-1.7, fk=KV6, feet=FEETH, seed=63, extra=lambda tl, e: EXV6(max(0.0, tl - TB6), e), on=_inB6,
                                  post=lambda lim, P, tl: B.cajado(lim, P, tl, 'L')),
                             dict(name='policial2', style='policial_annan', XW=XWQ6, ZW=-2.5, fk=KQ6, feet=FEETH, seed=64, extra=lambda tl, e: EXQ6(max(0.0, tl - TB6), e), on=_inB6,
                                  post=lambda lim, P, tl: B.lanterna(lim, P, tl, 'R', luz=False))], overlay=c06_over)
SH['c06'].main_t0 = 0.0


def noite(im, qd, k=(0.62, 0.70, 0.95)):
    """personagens no escuro: só os pixels dos atores ficam azulados e mais escuros (o fundo já é de noite)"""
    import numpy as _np
    from PIL import Image as _I
    a = _np.asarray(_I.open(qd['png']).convert('RGBA'))[..., 3:4].astype(_np.float32) / 255.0
    x = _np.asarray(im, _np.float32)
    x = x * (1 - a) + x * _np.array(k, _np.float32) * a
    return _I.fromarray(_np.uint8(_np.clip(x, 0, 255)))


# ====================================================================== c07 E DE NOITE, O MORRO CONGELAVA (22,45-24,50)
T0g, T1g = 22.45, 24.50


TB7 = W('morro') - 0.05 - T0g
EXV7, XWV7_ = B.andar('robert', 90.0, -1.9, perfil=LENTO6)       # (rosto escondido no escuro: um buscador de boina)
XWV7 = XWV7_
EXQ7, XWQ7_ = B.andar('vizinho', 90.0, -0.7)
K7A = AT.filled([(0.0, B.base(90.0, expr='sad', look=(0.6, -0.4), arm_fk={'R': (-60.0, 60.0), 'L': (20.0, 60.0)})), (2.05, dict())])
XB7, ZB7 = 2.35, -0.85
K7B = AT.filled([
    (0.0, B.base(-40.0, expr='sad', blink=1.0, hip=HIP0 * 0.78, head_dy=16.0, htilt=18.0, lean=8.0, arm_fk={'R': (35.0, 110.0), 'L': (35.0, 110.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),
    (0.17, dict(shrug=10.0)), (0.33, dict(shrug=0.0)), (0.5, dict(shrug=10.0)), (0.67, dict(shrug=0.0, htilt=22.0)), (1.0, dict(shrug=8.0)),
    (2.05, dict(shrug=0.0, htilt=18.0)),
])


def c07_cam(tl):
    if tl < TB7:                                                # a busca de noite: duas lanternas andando perto do muro
        mx = (XWV7(tl) + XWQ7_(tl)) / 2 + 0.2
        return dict(pos=[mx, 1.15, -2.6 + 4.4], look=[mx, 0.85, -2.6])
    k = ease((tl - TB7) / (T1g - T0g - TB7))                    # o menino sozinho no junco, na geada: aproxima devagar
    return dict(pos=[XB7 - 0.05, 0.95, ZB7 + 2.7 - 0.35 * k], look=[XB7, 0.30, ZB7])


def c07_over(im, tq, tf, shot, qd):
    t = tq + T0g
    im = noite(im, qd)
    qd['ov_txt'] = [(150, 1640, 930, 1900)] if t >= W('congelava') else []      # texto de verdade: só o carimbo (a cor de noite não é texto)
    from PIL import ImageDraw
    d = ImageDraw.Draw(im, 'RGBA')
    for j in range(46):                                         # cristais de geada brilhando (cada desenho piscam diferente)
        x = (j * 157) % 1080; y = 380 + (j * 271) % 1100
        on = ((j * 7 + int(tq * 12)) % 5) < 2
        if on:
            r = 6 + (j % 3) * 3
            d.line((x - r, y, x + r, y), fill=(240, 248, 255), width=3); d.line((x, y - r, x, y + r), fill=(240, 248, 255), width=3)
    if 'menino' in qd['actors']:                                # bafo de frio saindo da boca, em ciclos de respiração
        a = qd['actors']['menino']
        hx, hy = shot.to_screen(qd['f'], a, a['head'])
        ph = (tq * 0.9) % 1.0
        if ph < 0.6:
            for i in range(3):
                r = (30 + 60 * ph + 16 * i) * a['z']
                cx = hx - (90 + 160 * ph + 45 * i) * a['z']; cy = hy + (50 - 70 * ph - 14 * i) * a['z']
                al = int(200 * (1 - ph / 0.6) * (1 - 0.22 * i))
                d.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=(235, 242, 250, al))
    stamp(im, 'GEADA', t, W('congelava'), 120, rot=-4, col=(40, 90, 150))
    return im


_inA7 = lambda tl: tl < TB7
SH['c07'] = PGN.Shot('c07', 2, T0g, T1g, B.fix(c07_cam, 50, -0.08), main='menino', main_t0=TB7, cuts=(int(round(TB7 * 24)),),
                     actors=[dict(name='buscador', style='robert', XW=XWV7, ZW=-2.3, fk=K7A, feet=FEETH, seed=71, extra=EXV7, on=_inA7,
                                  post=lambda lim, P, tl: B.lanterna(lim, P, tl, 'R', luz=True)),
                             dict(name='vizinho', style='vizinho', XW=XWQ7_, ZW=-2.8, fk=K7A, feet=FEETH, seed=72, extra=EXQ7, on=_inA7,
                                  post=lambda lim, P, tl: B.lanterna(lim, P, tl, 'R', luz=True)),
                             dict(name='menino', style='menino', XW=XB7, ZW=ZB7, fk=K7B, feet=FEETH, seed=73, on=lambda tl: not _inA7(tl))], overlay=c07_over)


# ====================================================================== c08 NO QUARTO DIA, O SEU ROBERT (24,50-28,80)
T0h, T1h = 24.50, 28.80
EXR, XWR = B.andar('robert', 90.0, -1.0)
KR8 = AT.filled([(0.0, B.base(90.0, expr='neutral', look=(0.6, 0.0))), (W('robert') - T0h, dict(expr='happy')), (4.30, dict())])


def c08_cao(tl):
    return dict(X=XWR(tl) + 0.75, Z=0.15, th=80.0, pose='trote', fase=tl * 2.8, feliz=0.6, orelha=0.8, olhar=(-0.3, 0.5) if tl % 2.0 < 0.8 else (0.3, 0.0))


def c08_cam(tl):
    x = XWR(tl) + 0.40
    return dict(pos=[x, 1.0, 3.7], look=[x, 0.72, -0.4])


def c08_over(im, tq, tf, shot, qd):
    t = tq + T0h
    lab(im, '4º DIA', t, W('quarto'), x=540, y=170, size=56, t1=W('robert') - 0.1)
    lab(im, 'SEU ROBERT, PASTOR', t, W('robert'), x=540, y=170, size=50)
    return im


SH['c08'] = PGN.Shot('c08', 0, T0h, T1h, B.fix(c08_cam, 46, -0.08), main='robert', pigs=[B.cao('collie', c08_cao)],
                     actors=[dict(name='robert', style='robert', XW=XWR, ZW=-0.35, fk=KR8, feet=FEETH, seed=81, extra=EXR,
                                  post=lambda lim, P, tl: B.cajado(lim, P, tl, 'L'))], overlay=c08_over)


# ====================================================================== c09 AS OVELHAS VOLTARAM. O CACHORRO... NÃO. (28,80-31,50)
T0i, T1i = 28.80, 31.50
CUT9 = W('cachorro', 1) - 0.05
XR9 = 0.0
KR9 = AT.filled([(0.0, B.base(60.0, expr='happy', look=(0.6, 0.2), arm_fk={'R': (10.0, 30.0), 'L': (20.0, 60.0)})), (1.0, dict(htilt=6.0)), (2.70, dict())])


def _ov9(x0, z0, ph):
    def st(tl):
        return dict(X=x0 - 0.75 * tl, Z=z0, th=-80.0, pose='trote', fase=tl * 3.0 + ph, blink=0.0)
    return st


def c09_cao(tl):
    t = tl + T0i
    k = int(tl * 12)
    return dict(X=1.6, Z=0.6, th=80.0, pose='em_pe', orelha=0.6 + 0.3 * math.sin(k * 1.3), olhar=(0.8, 0.2), feliz=0.0)    # parado, olhando longe


def c09_cam(tl):
    t = tl + T0i
    if t < CUT9:
        return dict(pos=[0.6, 1.0, 3.8], look=[0.6, 0.70, -0.4])
    k = ease((t - CUT9) / (T1i - CUT9))
    c = dict(pos=[1.6 - 0.10, 0.50, 0.6 + 1.9 - 0.2 * k], look=[1.6 + 0.05, 0.36, 0.6], fov=40.0 / (46 / 40.0) * 49 / 40.0)
    return B.fix_close(lambda _: c, -0.05, 0.6, -0.15)(tl)


def c09_over(im, tq, tf, shot, qd):
    t = tq + T0i
    stamp(im, 'NÃO', t, W('não'), 150, rot=-6)
    return im


SH['c09'] = PGN.Shot('c09', 0, T0i, T1i, B.fix(c09_cam, 46, -0.06), main='robert', cuts=(int(round((CUT9 - T0i) * 24)),),
                     pigs=[B.ovelha_('ov1', _ov9(2.8, -0.2, 0.0), on=lambda tl: tl + T0i < CUT9), B.ovelha_('ov2', _ov9(3.4, 0.25, 0.6), on=lambda tl: tl + T0i < CUT9),
                           B.ovelha_('ov3', _ov9(4.0, -0.5, 1.1), on=lambda tl: tl + T0i < CUT9),
                           B.cao('collie', c09_cao, on=lambda tl: tl + T0i >= CUT9)],
                     actors=[dict(name='robert', style='robert', XW=XR9, ZW=-0.35, fk=KR9, feet=FEETH, seed=91, on=lambda tl: tl + T0i < CUT9,
                                  post=lambda lim, P, tl: B.cajado(lim, P, tl, 'L'))], overlay=c09_over)
SH['c09'].main_t1 = CUT9 - T0i


# ====================================================================== c10 ELE ASSOBIOU... E FOI EMBORA DE NOVO (31,50-35,70)
T0j, T1j = 31.50, 34.70
ta_, tv_, te_, tn_, tp_ = (W('assobiou') - T0j, W('veio') - T0j, W('embora') - T0j, W('novo') - T0j, W('mesmo') - T0j)
KR10 = AT.filled([
    (0.0, B.base(70.0, expr='neutral', look=(0.6, 0.2), arm_fk={'R': (55.0, 110.0), 'L': (20.0, 60.0)}, hand_shape={'R': 'point', 'L': 'fist'})),   # já levando a mão à boca
    (ta_, dict(arm_fk={'R': (75.0, 145.0), 'L': (20.0, 60.0)}, mouth='U', lean=-6.0)),       # dois dedos na boca: assobia (enche o peito)
    (ta_ + 0.35, dict(arm_fk={'R': (60.0, 120.0), 'L': (20.0, 60.0)}, lean=2.0)),
    (ta_ + 0.75, dict(arm_fk={'R': (10.0, 30.0), 'L': (20.0, 60.0)}, hand_shape={'R': 'relax', 'L': 'fist'}, mouth=None)),
    (tv_, dict(expr='happy')),
    (te_ + 0.2, dict(expr='neutral', brow_up=0.5, htilt=8.0)),                                              # "foi embora": estranha
    (tp_, dict(htilt=-6.0, look=(0.8, 0.0))), (4.20, dict()),
])


def c10_cao(tl):
    t = tl + T0j
    if t < W('veio'):
        ouv = t >= W('assobiou') + 0.15                            # ouve o assobio: orelhas em pé, pulinhos no lugar
        return dict(X=2.75, Z=0.4, th=-80.0, pose='em_pe', olhar=(-0.6, 0.2 if ouv else -0.2), orelha=1.0 if ouv else 0.5,
                    hy=0.05 * abs(math.sin((t - W('assobiou')) * 9)) if ouv else 0.0, rabo=tl * (3.0 if ouv else 1.0), sq=0.08 * math.sin(tl * 18) if ouv else 0.0)
    if t < W('veio') + 0.55:                                    # vem correndo
        k = (t - W('veio')) / 0.55
        return dict(X=lin(2.75, 1.45, ease(k)), Z=0.4, th=-80.0, pose='corre', fase=tl * 4.0, sq=-0.25 * abs(math.sin(tl * 12)), feliz=1.0, orelha=0.9, lingua=True)
    if t < W('embora'):
        return dict(X=1.45, Z=0.4, th=-80.0, pose='sentado', feliz=1.0, lingua=True, olhar=(-0.6, 0.5))
    if t < W('embora') + 0.12:                                  # vira (squash na virada)
        return dict(X=1.48, Z=0.4, th=0.0, pose='em_pe', sq=0.30)
    if t < W('mesmo'):                                          # corre embora pro mesmo lado
        k = (t - W('embora') - 0.12) / (W('mesmo') - W('embora') - 0.12)
        return dict(X=lin(1.5, 2.55, ease(k)), Z=0.4, th=80.0, pose='corre', fase=tl * 4.0, sq=-0.2 * abs(math.sin(tl * 12)), orelha=0.9)
    return dict(X=2.55, Z=0.4, th=80.0, pose='em_pe', olhar=(-1.0, 0.3), orelha=1.0)                        # olha pra trás: "vem!"


def c10_cam(tl):
    cx = c10_cao(tl)['X']
    lo, hi = 0.15, cx + 0.75                                   # do Robert até o rabo do collie
    mid = (lo + hi) / 2                                        # aproxima devagar e suave no começo (não pula com o collie)
    d = 6.4 - 0.45 * ease(min(1.0, tl / 1.4)) + 0.45 * ease(max(0.0, min(1.0, (tl - 1.4) / 0.6)))
    return dict(pos=[mid, 1.0, -0.2 + d], look=[mid, 0.62, -0.2])


def c10_over(im, tq, tf, shot, qd):
    t = tq + T0j
    if W('assobiou') <= t < W('assobiou') + 0.9:
        PGN.comic(im, 'FIIIU!', 640, 300, 56, t - W('assobiou'))
    stamp(im, 'DE NOVO', t, W('novo'), 120, rot=5)
    return im


SH['c10'] = PGN.Shot('c10', 0, T0j, T1j, B.fix(c10_cam, 54, -0.17), main='robert', pigs=[B.cao('collie', c10_cao)],
                     actors=[dict(name='robert', style='robert', XW=0.45, ZW=-0.35, fk=KR10, feet=FEETH, seed=101,
                                  extra=lambda tl, e: dict(smear_k=True) if int(round(tl * 12)) in (1, 2, 3, 6, 7, 8) else {},
                                  post=lambda lim, P, tl: B.cajado(lim, P, tl, 'L'))], overlay=c10_over)


# ====================================================================== c11 O PASTOR ENTENDEU. E FOI ATRÁS. (35,70-37,70)
T0k, T1k = 35.70, 36.80
EXR11, XWR11 = B.andar('robert', 90.0, 0.45)
tent = W('entendeu') - T0k
EX11 = EXR11                                                   # anda o plano todo (acena que sim andando): sem troca brusca parado->andando
XW11 = XWR11
KR11 = AT.filled([(0.0, B.base(70.0, expr='neutral', look=(0.6, 0.2), arm_fk={'R': (10.0, 30.0), 'L': (20.0, 60.0)})),
                  (tent, dict(head_dy=10.0, expr='happy')), (tent + 0.17, dict(head_dy=-4.0)), (tent + 0.33, dict(head_dy=8.0)), (tent + 0.5, dict(head_dy=0.0)),   # acena que sim
                  (2.0, dict())])


def c11_cao(tl):
    return dict(X=2.05 + 0.30 * tl, Z=0.4, th=80.0, pose='trote', fase=tl * 2.8, olhar=(-1.0, 0.3), orelha=1.0, feliz=0.6)


def c11_cam(tl):
    lo = XW11(tl) - 0.35; hi = c11_cao(tl)['X'] + 0.75
    mid = (lo + hi) / 2                                        # distância FIXA (zoom variando fazia o pé medir 3,6 px)
    return dict(pos=[mid, 1.0, -0.3 + 5.6], look=[mid, 0.66, -0.3])


SH['c11'] = PGN.Shot('c11', 0, T0k, T1k, B.fix(c11_cam, 52, -0.16), main='robert', pigs=[B.cao('collie', c11_cao)],
                     actors=[dict(name='robert', style='robert', XW=XW11, ZW=-0.35, fk=KR11, feet=FEETH, seed=111, extra=EX11,
                                  post=lambda lim, P, tl: B.cajado(lim, P, tl, 'L'))])


# ====================================================================== c12 CLÍMAX EM CLOSE: NO MEIO DO JUNCO... O MENINO. VIVO. (37,70-42,60)
T0l, T1l = 37.70, 42.60
XBz, ZBz = 0.80, -0.55                                          # o menino, encolhido no junco (lado de cá do muro)
tv12 = W('vivo') - T0l
K12B = AT.filled([
    (0.0, B.base(-40.0, expr='sad', blink=1.0, hip=HIP0 * 0.78, head_dy=16.0, htilt=18.0, lean=8.0, arm_fk={'R': (35.0, 110.0), 'L': (35.0, 110.0)}, hand_shape={'R': 'fist', 'L': 'fist'})),   # encolhido, abraçado de frio
    (W('fraco') - T0l, dict(shrug=10.0)), (W('fraco') - T0l + 0.17, dict(shrug=0.0)), (W('fraco') - T0l + 0.33, dict(shrug=10.0)),   # treme de frio
    (W('gelado') - T0l, dict(shrug=0.0)), (W('gelado') - T0l + 0.17, dict(shrug=10.0)), (W('gelado') - T0l + 0.33, dict(shrug=0.0)),
    (tv12 - 0.3, dict(blink=0.5, htilt=8.0, head_dy=8.0)),
    (tv12, dict(blink=0.0, expr='happy', htilt=0.0, head_dy=4.0, look=(0.6, 0.4))),                       # "VIVO": abre os olhos
    (4.90, dict(look=(0.5, 0.5))),
])


def c12_cao(tl):
    t = tl + T0l
    if t < W('menino', 1) - 0.2:                                # chega devagar, focinho no chão
        k = (t - T0l) / (W('menino', 1) - 0.2 - T0l)
        return dict(X=lin(2.1, 1.30, ease(k)), Z=-0.35, th=-80.0, pose='trote', fase=tl * 2.0, orelha=0.9, olhar=(-0.6, -0.4))
    lam = (int((t - T0l) * 3.0) % 2 == 0)                         # lambe sem parar (cada desenho a língua num lugar)
    return dict(X=1.30, Z=-0.35, th=-80.0, pose='sentado', lingua=lam, boca=0.5 if lam else 0.0, feliz=1.0 if t >= W('vivo') else 0.0,
                olhar=(-0.7, -0.3), orelha=0.9 + 0.1 * math.sin(tl * 9), sq=0.06 * math.sin(tl * 20), rabo=tl * 3.0, hy=0.012 * abs(math.sin(tl * 7)))


CX12, CY12, CD12, CL12 = 1.15, 1.20, 3.9, 0.0          # achado pelo _fit: os dois inteiros, rosto no terço de cima


def c12_cam(tl):
    k = ease(tl / 4.9)
    return dict(pos=[CX12 + 0.03 * math.sin(tl * 0.8), CY12, ZBz + CD12 - 0.22 * k], look=[CX12 + 0.02 * math.sin(tl * 0.8), CL12, ZBz])   # de cima pra baixo; aproxima e balança


def c12_over(im, tq, tf, shot, qd):
    t = tq + T0l
    stamp(im, 'VIVO', t, W('vivo'), 150, rot=-5, col=(40, 140, 60))
    return im


SH['c12'] = PGN.Shot('c12', 3, T0l, T1l, c12_cam, main='menino', pigs=[B.cao('collie', c12_cao)],
                     actors=[dict(name='menino', style='menino', XW=XBz, ZW=ZBz, fk=K12B, feet=FEETH, seed=121)], overlay=c12_over)


# ====================================================================== c13 POR QUE NINGUÉM ACHOU: O MURO DE 1,5 m (42,60-49,20)
T0m, T1m = 42.60, 49.20
_k13 = [(0.0, B.base(-30.0, expr='neutral', arm_fk={'R': (-120.0, 40.0), 'L': (120.0, -40.0)}, hand_shape={'R': 'open', 'L': 'open'}, look=(0.0, 0.8)))]   # mãos no muro
for _i in range(12):                                          # tenta escalar: encolhe e estica (pulinhos), cada vez diferente
    _a = 0.25 + _i * 0.5
    _k13 += [(_a, dict(squash=0.93, head_dy=8.0, arm_fk={'R': (-110.0, 60.0), 'L': (110.0, -60.0)})),
             (_a + 0.17, dict(squash=1.08 - 0.01 * (_i % 3), head_dy=-10.0, arm_fk={'R': (-150.0, 20.0), 'L': (150.0, -20.0)}, look=(0.2 * ((-1) ** _i), 0.9)))]
K13B = AT.filled(_k13 + [(6.6, dict(squash=1.0))])
LENTO = dict(adj='busca: passo lento, olhando pro chão', step=0.50, T=18, bob=1.2, sway=0.010, tilt=2.0, lift=1.5, arm=14, elbow=0.6, lean=3.0, twist=5)
EXP13, XWP13 = B.andar('vizinho', -90.0, 1.60, dirx=-1, perfil=LENTO)        # entram pela direita e andam pra esquerda,
EXM13, XWM13 = B.andar('mae', -90.0, 2.25, dirx=-1, perfil=LENTO)            # sem chegar no menino (ele fica do lado de cá)
t_in = W('ninguém', 1) - T0m + 1.2
EXP13b = lambda tl, e: EXP13(max(0.0, tl - t_in), e)
XWP13b = lambda tl: XWP13(max(0.0, tl - t_in))
EXM13b = lambda tl, e: EXM13(max(0.0, tl - t_in), e)
XWM13b = lambda tl: XWM13(max(0.0, tl - t_in))
KP13 = AT.filled([(0.0, B.base(-90.0, expr='neutral', look=(-0.6, 0.0))), (6.6, dict())])


def c13_cam(tl):
    k = ease(tl / 6.6)
    return dict(pos=[0.45 + 0.35 * math.sin(tl * 0.9), 1.05, 5.2 - 0.5 * k], look=[0.45 + 0.20 * math.sin(tl * 0.9), 0.80, -1.2])


def muro_na_frente(im, shot, qd, z_muro=-1.7, h=1.5, x0=-9.0, x1=9.0, menos=('menino',)):
    """Quem anda ATRÁS do muro aparece só da cintura pra cima: devolve os pixels do cenário (o muro) por cima dos atores,
    menos onde está quem fica do lado de cá (o menino)."""
    import os
    from PIL import Image as _I, ImageDraw as _D
    f = qd['f']
    if not hasattr(shot, 'BGD'):                                 # medida a seco: sem cenário renderizado
        return im
    bg = _I.open(os.path.join(shot.BGD, '%04d.jpg' % f)).convert('RGB')
    pts = [shot.proj(f, x0, 0.0, z_muro), shot.proj(f, x1, 0.0, z_muro), shot.proj(f, x1, h, z_muro), shot.proj(f, x0, h, z_muro)]
    m = _I.new('L', im.size, 0); d = _D.Draw(m); d.polygon([tuple(p) for p in pts], fill=255)
    for nm in menos:
        ai = qd['actors'].get(nm)
        if not ai: continue
        hx, hy = shot.to_screen(f, dict(XW=ai['XW'], ZW=ai['ZW']), ai['head'])
        gx, gy = shot.to_screen(f, dict(XW=ai['XW'], ZW=ai['ZW']), (540.0, PGN.G))
        w = 0.24 * PGN.PPM * ai['z']
        d.rectangle((min(hx, gx) - w, hy - 1.9 * w, max(hx, gx) + w, gy + 10), fill=0)
    im.paste(bg, (0, 0), m)
    return im


def c13_over(im, tq, tf, shot, qd):
    t = tq + T0m
    if tq >= t_in - 0.05:
        im = muro_na_frente(im, shot, qd)
    tb = []                                                     # caixas de TEXTO de verdade (o muro devolvido não é texto)
    if W('muro') <= t < W('ninguém', 1) - 0.7: tb.append((60, 560, 330, 1190))
    if t >= W('ninguém', 2): tb.append((150, 1640, 930, 1900))
    qd['ov_txt'] = tb
    from PIL import ImageDraw
    if W('muro') <= t < W('ninguém', 1) - 0.7:                    # régua do muro: 1,5 m (some antes dos vizinhos passarem)
        k = min(1.0, (t - W('muro')) / 0.4)
        d = ImageDraw.Draw(im)
        x = 110; y0 = 1170; y1 = int(1170 - 560 * k)
        d.line((x, y0, x, y1), fill=(196, 40, 40), width=10)
        for yy in (y0, y1):
            d.line((x - 30, yy, x + 30, yy), fill=(196, 40, 40), width=10)
        if k >= 1.0:
            PGN.label(im, '1,5 m', x + 90, (y0 + y1) // 2, 50)
    stamp(im, 'NINGUÉM OLHOU', t, W('ninguém', 2), 96, rot=-4)
    return im


SH['c13'] = PGN.Shot('c13', 3, T0m, T1m, B.fix(c13_cam, 46, -0.05), main='menino',
                     actors=[dict(name='menino', style='menino', XW=0.3, ZW=-1.40, fk=K13B, feet=FEETH, seed=131),
                             dict(name='vizinho', style='vizinho', XW=XWP13b, ZW=-2.5, fk=KP13, feet=FEETH, seed=132, extra=EXP13b, no_foot=True,
                                  on=lambda tl: tl >= t_in, post=lambda lim, P, tl: B.lanterna(lim, P, tl, 'R', luz=False)),
                             ],
                     overlay=c13_over)


# ====================================================================== c14 SÓ O CACHORRO OLHOU (49,20-50,40)
T0n, T1n = 49.20, 50.40


def c14_cao(tl):
    t = tl + T0n
    return dict(X=0.6, Z=-1.65, Y=1.5, th=-30.0, pose='em_pe', olhar=(0.0, 0.0), orelha=1.0, feliz=1.0 if t >= W('olhou', 1) else 0.0,
                blink=1.0 if 0.55 <= tl < 0.64 else 0.0)


def c14_cam(tl):
    k = ease(tl / 1.2)
    return dict(pos=[0.55, 1.95, -1.65 + 2.9 - 0.15 * k], look=[0.6, 1.80, -1.65])


SH['c14'] = PGN.Shot('c14', 3, T0n, T1n, B.fix_close(c14_cam, 0.0, 0.0, -0.15), pigs=[B.cao('collie', c14_cao)])


# ====================================================================== c15 CTA: SIM OU NÃO + LOOP (50,40-55,92)
T0o, T1o = 50.40, 55.92
tsim, tnao, tporq = W('sim') - T0o, W('não', 1) - T0o, W('porque') - T0o
K15 = AT.filled([
    (0.00, B.elad_base(th=20.0, hth=16.0, arm_fk={'R': (-40.0, 60.0), 'L': (35.0, 85.0)}, hand_shape={'R': 'point', 'L': 'fist'}, expr='happy', look=(0.6, 0.0))),   # aponta o collie
    (0.50, dict(arm_fk={'R': (-35.0, 55.0), 'L': (35.0, 85.0)}, htilt=6.0)),
    (1.30, dict(arm_fk={'R': (40.0, 130.0), 'L': (35.0, 85.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, look=(0.0, 0.0), htilt=-6.0, expr='suspicious')),   # mão no queixo: "perigo?"
    (1.55, dict(htilt=8.0, lean=4.0, head_dy=-4.0)), (1.80, dict(htilt=-8.0, lean=-2.0, head_dy=4.0)), (2.05, dict(htilt=6.0, lean=3.0, head_dy=-3.0)), (2.30, dict(htilt=-4.0, lean=0.0, head_dy=2.0)),
    (tsim - 0.15, dict(squash=0.96)),
    (tsim - 0.07, dict(arm_fk={'R': (-20.0, 60.0), 'L': (35.0, 85.0)}, hand_shape={'R': 'open', 'L': 'fist'})),           # breakdown
    (tsim, dict(squash=1.04, arm_fk={'R': (-70.0, -10.0), 'L': (35.0, 85.0)}, hand_shape={'R': 'open', 'L': 'fist'}, expr='happy')),
    (tnao, dict(arm_fk={'R': (20.0, 40.0), 'L': (-10.0, 60.0)}, hand_shape={'R': 'relax', 'L': 'open'}, htilt=8.0)),
    (tporq, dict(squash=1.0, htilt=0.0, look=(0.0, 0.0))),
    (4.90, dict(E_LOOP)), (5.52, dict(E_LOOP)),                                                          # termina na pose do 1º quadro (loop)
])


def c15_cao(tl):
    t = tl + T0o
    return dict(X=XC, Z=ZC, th=-75.0, pose='sentado', feliz=0.6 if t < W('sim') else 1.0, orelha=0.8 + 0.15 * math.sin(tl * 6), olhar=(-0.6, 0.4),
                lingua=W('sim') <= t < W('porque'), rabo=tl * 3.2, hy=0.01 * abs(math.sin(tl * 6)))


def c15_cam(tl):
    return c01_cam(min(1.6, (T1o - T0o) - tl))                    # termina como o c01 começa (loop)


def c15_over(im, tq, tf, shot, qd):
    t = tq + T0o
    if W('sim') <= t < W('porque'):
        PGN.stamp_text(im, 'SIM', 300, 1770, 120, t - W('sim'), rot=-6, color=(40, 140, 60), bg=(250, 244, 226))
    if W('não', 1) <= t < W('porque'):
        PGN.stamp_text(im, 'NÃO', 780, 1770, 120, t - W('não', 1), rot=6, color=(196, 40, 40), bg=(250, 244, 226))
    stamp(im, '3 NOITES...', t, W('porque') + 0.4, 110, t1=T1o - 0.25)
    return im


SH['c15'] = PGN.Shot('c15', 0, T0o, T1o, B.fix(c15_cam, 49, -0.10), main='elad', pigs=[B.cao('collie', c15_cao)],
                     actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=K15, feet=FEET, seed=1, talk=True,
                                  extra=lambda tl, e: dict(smear_k=True) if int(round(tl * 12)) in (30, 31, 32) else {},
                                  post=lambda lim, P, tl: B.gorro(lim, P, tl, 'L'))], overlay=c15_over)


# ====================================================================== c10b PRO MESMO LADO: o collie corre até o muro (34,70-35,70)  [NOVO]
T0j2, T1j2 = 34.70, 35.70


def c10b_cao(tl):
    x = -1.6 + 1.9 * tl
    return dict(X=x, Z=-0.15, th=80.0, pose='corre', fase=tl * 4.2, sq=-0.22 * abs(math.sin(tl * 13)), orelha=0.9, feliz=0.3,
                hy=0.05 * abs(math.sin(tl * 13)), olhar=(0.6, 0.1) if tl < 0.6 else (-1.0, 0.3))


def c10b_cam(tl):
    x = c10b_cao(tl)['X']
    return dict(pos=[x - 0.05, 0.62, -0.15 + 3.7], look=[x - 0.12, 0.40, -0.15])


def c10b_over(im, tq, tf, shot, qd):
    stamp(im, 'DE NOVO', tq + T0j2, W('novo'), 120, rot=5)
    return im


SH['c10b'] = PGN.Shot('c10b', 3, T0j2, T1j2, c10b_cam, pigs=[B.cao('collie', c10b_cao)], overlay=c10b_over)


# ====================================================================== c11b E FOI ATRÁS: o pastor atravessa o campo atrás do collie (36,80-37,70)  [NOVO]
T0k2, T1k2 = 36.80, 37.70
RAPIDO = dict(adj='pastor apressado', step=0.85, T=12, bob=1.8, sway=0.012, tilt=3.0, lift=2.4, arm=24, elbow=0.8, lean=7.0, twist=7)
EXR11b, XWR11b = B.andar('robert', 90.0, -1.4, perfil=RAPIDO)
KR11b = AT.filled([(0.0, B.base(90.0, expr='neutral', brow_up=0.5, look=(0.7, -0.2))), (0.5, dict(look=(0.8, 0.0))), (0.9, dict())])


def c11b_cao(tl):
    return dict(X=XWR11b(tl) + 1.15, Z=0.15, th=80.0, pose='trote', fase=tl * 3.0, olhar=(-1.0, 0.3), orelha=1.0, feliz=0.4)


def c11b_cam(tl):
    mx = XWR11b(tl) + 0.55
    return dict(pos=[mx, 1.0, -0.35 + 5.2], look=[mx, 0.68, -0.35])


SH['c11b'] = PGN.Shot('c11b', 3, T0k2, T1k2, B.fix(c11b_cam, 50, -0.12), main='robert', pigs=[B.cao('collie', c11b_cao)],
                      actors=[dict(name='robert', style='robert', XW=XWR11b, ZW=-0.35, fk=KR11b, feet=FEETH, seed=112, extra=EXR11b,
                                   post=lambda lim, P, tl: B.cajado(lim, P, tl, 'L'))])


ORDEM = ['c01', 'c02', 'c03', 'c04', 'c05', 'c06', 'c07', 'c08', 'c09', 'c10', 'c10b', 'c11', 'c11b', 'c12', 'c13', 'c14', 'c15']
INICIO = dict(c01=0.0, c02=6.30, c03=10.70, c04=13.45, c05=16.75, c06=19.20, c07=22.45, c08=24.50, c09=28.80, c10=31.50, c10b=34.70, c11=35.70, c11b=36.80, c12=37.70,
              c13=42.60, c14=49.20, c15=50.40)
