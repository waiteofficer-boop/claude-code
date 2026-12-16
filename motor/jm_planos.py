"""O CACHORRO QUE MORREU EM 1896 E CONTINUA TRABALHANDO — os planos j01..j17, tempos pela narração (vo_jim/palavras.json, 67,36 s).
Cenários (jim_cen.html): 0 Slough dia 1894 | 1 Slough noite 1896 | 2 hoje, plataforma 5, vitrine | 3 Paddington | 4 estrada de Windsor | 5 mesa do escritório.
Regras: câmera que segue o olhar (cam_olhar), luz nos personagens (luz.py), texto nunca no rosto, protagonista acima da faixa da legenda,
rosto com 5% de margem, geral <= 1,2 s, nada parado > 0,5 s (respira, pisca, traço vivo)."""
import math
import jm_base as B
import plano_gen as PGN
import atua as AT
import cam_olhar as CO
import luz as LZ
from PIL import Image, ImageDraw

W = B.W
G = PGN.G
HIP0 = B.HIP0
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


def sepia(im, k=0.55):
    """flashback 1894-1896: tom sépia quente por cima de tudo (o vermelho do arreio resiste)"""
    import numpy as np
    a = np.asarray(im, np.float32)
    g = a @ np.array([0.30, 0.59, 0.11], np.float32)
    sep = np.stack([g * 1.07 + 18, g * 0.95 + 6, g * 0.76], -1)
    red = np.clip((a[..., 0] - a[..., 1] - 50) / 60, 0, 1)[..., None]           # arreio vermelho continua vermelho
    out = a * (1 - k * (1 - red)) + sep * k * (1 - red)
    return Image.fromarray(np.uint8(np.clip(out, 0, 255)))


# ====================================================================== j01 GANCHO: o Jim empalhado na vitrine (0,00-5,14)
T0a, T1a = 0.0, 5.14
VX, VZ, VY = 0.0, -1.62, 0.86                                   # o Jim sentado em cima do móvel, dentro da vitrine
tT = W('trabalhando') - T0a


def j01_jim(tl):
    return dict(X=VX, Z=VZ, Y=VY, th=4.0, pose='sentado', olhar=(0.0, -0.15), estufa=0.6, sem_coracao=True)


_g01b = CO.gancho_contra_plongee((VX, 1.20, VZ), 0.0, dur=4.0, dist=1.20, alt_peito=0.95)


def _g01(t):
    d = _g01b(t); d['look'] = [d['look'][0], 1.04, d['look'][2]]; return d          # mira abaixo do rosto: o rosto sobe pro terço de cima


_c01 = CO.viagem_olhar(_g01, [0.12, 0.78, -0.30], [0.0, 0.55, -1.62], tT)


def j01_over(im, tq, tf, shot, qd):
    t = tq + T0a
    f = qd['f']
    im = B.vidro(im, shot, f, -0.62, 0.62, 0.88, 2.30, -1.30, t, qd=qd)
    d = ImageDraw.Draw(im)
    tc = tT + 0.45                                               # a moeda cai na caixa de doação: plim
    if t >= tc - 0.35:
        k = min(1.0, (t - (tc - 0.35)) / 0.35)
        sx, sy = shot.proj(f, 0.0, 0.58, -1.55)
        y = sy - (1 - k * k) * 420
        if k < 1.0:
            B.moeda(d, sx, y, 42, brilho=0.7)
        else:
            B.plim(im, sx + 150, sy - 260, t - tc, size=96)
    lab(im, 'SLOUGH, INGLATERRA', t, 0.25, x=540, y=170, size=50)
    stamp(im, 'TRABALHANDO', t, W('trabalhando'), 104, rot=-4)
    qd['ov_txt'] = [(150, 120, 930, 230)] + ([(100, 1640, 980, 1900)] if t >= W('trabalhando') else [])
    return im


SH['j01'] = PGN.Shot('j01', 2, T0a, T1a, _c01, main=None, pigs=[B.cao('jim', j01_jim, vivo=False)], overlay=j01_over)
SH['j01'].luz = LZ.HOJE


# ====================================================================== j02 "CALMA. EU EXPLICO." o Elad entra e bate no vidro (5,14-6,39)
T0b, T1b = 5.14, 6.39
EXE, XWE = B.andar('elad', 90.0, -1.55)
tpara = 0.42


def j02_XW(tl):
    return XWE(min(tl, tpara))


tC2 = W('calma') - T0b
KE2 = AT.filled([
    (0.00, B.elad_base(th=70.0, hth=22.0, expr='happy')),
    (max(0.05, tC2 - 0.12), dict(th=55.0, hth=14.0, lean=-3.0, brow_up=0.6, arm_fk={'R': (-60.0, 60.0), 'L': (4.0, 12.0)}, hand_shape={'R': 'open', 'L': 'lado'})),   # "CALMA": mão aberta pra baixo
    (tC2 + 0.10, dict(head_dy=8.0, squash=0.96, arm_fk={'R': (-50.0, 75.0), 'L': (4.0, 12.0)})),
    (tC2 + 0.24, dict(head_dy=-4.0, squash=1.03, arm_fk={'R': (-60.0, 60.0), 'L': (4.0, 12.0)})),
    (tpara + 0.17, dict(th=45.0, hth=14.0, lean=3.0, arm_fk={'R': (-4.0, 12.0), 'L': (40.0, 95.0)}, hand_shape={'R': 'lado', 'L': 'point'}, htilt=-6.0, look=(0.7, 0.0), brow_up=0.2)),
    (tpara + 0.29, dict(arm_fk={'R': (-4.0, 12.0), 'L': (68.0, 38.0)}, htilt=4.0, head_dy=6.0)),                                     # toc no vidro (cabeça acompanha)
    (tpara + 0.41, dict(arm_fk={'R': (-4.0, 12.0), 'L': (60.0, 50.0)}, head_dy=-2.0)),
    (tpara + 0.53, dict(arm_fk={'R': (-4.0, 12.0), 'L': (70.0, 35.0)}, expr='smug', head_dy=5.0)),
    (1.25, dict(arm_fk={'R': (-4.0, 12.0), 'L': (65.0, 45.0)}, head_dy=0.0)),
])


def j02_cam(tl):
    k = ease(min(1.0, tl / 1.25))
    return dict(pos=[-0.62 + 0.05 * k, 1.12, 1.95 - 0.10 * k], look=[-0.50, 1.05, -1.5], fov=46.0)


def j02_over(im, tq, tf, shot, qd):
    t = tq + T0b
    im = B.vidro(im, shot, qd['f'], -0.62, 0.62, 0.88, 2.30, -1.30, t, qd=qd)
    if tq >= tpara + 0.29 and tq < tpara + 0.70:
        sx, sy = shot.proj(qd['f'], -0.20, 2.05, -1.30)
        PGN.comic(im, 'TOC TOC', int(sx), int(sy), 52, tq - tpara - 0.29)
    qd['ov_txt'] = []
    return im


SH['j02'] = PGN.Shot('j02', 2, T0b, T1b, B.fix(j02_cam, 46, -0.05), main='elad', pigs=[B.cao('jim', j01_jim, vivo=False)],
                     actors=[dict(name='elad', style='elad', XW=j02_XW, ZW=-0.95, fk=KE2, feet=dict(R=(480.0, G), L=(590.0, G)), seed=2, talk=True,
                                  extra=lambda tl, e: (EXE(tl, e) if tl < tpara else {}))], overlay=j02_over)
SH['j02'].luz = LZ.HOJE


# ====================================================================== j03 FLASHBACK 1894: grua na estação de Slough e o filhote no caixote (6,39-13,04)
T0c, T1c = 6.39, 13.04
CUT3 = W('filhotinho') - 0.04
PX, PZ = 2.3, -1.4
def rampa(t, a, b, c, d):                                         # 0 antes de a, sobe até b, segura até c, desce até d
    if t <= a or t >= d: return 0.0
    if t < b: return ease((t - a) / (b - a))
    if t <= c: return 1.0
    return 1.0 - ease((t - c) / (d - c))                                               # o caixote, perto da coluna
_grua3 = CO.grua((PX - 0.8, 0.4, PZ), 0.0, alto=11.0, baixo=3.0, dist=7.5)


def j03_cam(tl):
    t = tl + T0c
    if t < CUT3:
        return _grua3(tl)
    k = ease((t - CUT3) / (T1c - CUT3))
    return dict(pos=[PX - 0.05, 0.55, PZ + 1.35 - 0.20 * k], look=[PX, 0.24, PZ], fov=42.0)       # baixo, na altura do filhote


def j03_pup(tl):
    t = tl + T0c
    tr = 1 + (int(tl * 12) % 2)                                   # tremendo: 2 desenhos alternados, 12 por segundo
    return dict(X=PX, Z=PZ, Y=0.0, th=-60.0, pose='sentado', filhote=1, triste=0.7, tremor=tr, arreio=False, olhar=(-0.4, 0.3) if t > CUT3 + 1.0 else (0.0, -0.3))


def j03_over(im, tq, tf, shot, qd):
    t = tq + T0c
    im = sepia(im, 0.55)
    d = ImageDraw.Draw(im, 'RGBA')
    if tq < 0.35:                                                # borda sépia varrendo o quadro (entra o flashback)
        x = int(1080 * tq / 0.35)
        d.rectangle((x, 0, 1080, 1920), fill=(110, 80, 50, 210))
        d.rectangle((x - 30, 0, x, 1920), fill=(60, 40, 24, 255))
    for j in range(60):                                          # chuva fina
        x = (j * 137 + int(tq * 900)) % 1080; y = (j * 251 + int(tq * 2400)) % 1920
        d.line((x, y, x - 8, y + 40), fill=(230, 225, 210, 90), width=2)
    if t >= CUT3:                                                # o CAIXOTE na frente do filhote
        bx = B.pig_box(qd, 'jim')
        if bx:
            x0, y0, x1, y1 = bx
            w = x1 - x0; top = y1 - 0.34 * (y1 - y0)
            d.polygon([(x0 - 0.10 * w, top), (x1 + 0.10 * w, top), (x1 + 0.08 * w, y1 + 8), (x0 - 0.08 * w, y1 + 8)], fill=(150, 104, 60, 255), outline=(28, 20, 18, 255))
            for k in range(1, 3):
                yy = top + k * (y1 + 8 - top) / 3
                d.line((x0 - 0.09 * w, yy, x1 + 0.09 * w, yy), fill=(90, 60, 30, 255), width=5)
            d.line((x0 - 0.10 * w, top, x1 + 0.10 * w, top), fill=(28, 20, 18, 255), width=7)
    lab(im, '1894', t, W('mil', 1) + 0.05, x=540, y=170, size=64)
    qd['ov_txt'] = [(330, 110, 750, 240)] if t >= W('mil', 1) else []
    return im


EXD3, XWD3 = B.andar('dama', 90.0, -4.2)                       # passageiros entram pela borda durante a grua
EXC3, XWC3 = B.andar('cartola', -90.0, 4.6, dirx=-1)
KD3 = AT.filled([(0.0, B.base(90.0, expr='neutral', look=(0.6, -0.2))), (6.65, dict())])
KC3 = AT.filled([(0.0, B.base(-90.0, expr='neutral', look=(-0.6, -0.2))), (6.65, dict())])
_on3 = lambda tl: tl + T0c < CUT3
SH['j03'] = PGN.Shot('j03', 0, T0c, T1c, j03_cam, main=None, cuts=(int(round((CUT3 - T0c) * 24)),), pigs=[B.cao('jim', j03_pup, vivo=True, on=lambda tl: tl + T0c >= CUT3 - 0.5)],
                     actors=[B.gente('dama', 'dama', XWD3, -1.0, KD3, extra=EXD3, on=_on3), B.gente('cartola', 'cartola', XWC3, -2.0, KC3, extra=EXC3, on=_on3)],
                     overlay=j03_over)
SH['j03'].luz = LZ.PADRAO


def heads(shot, qd, nome):
    a = qd['actors'].get(nome)
    if not a: return None
    return shot.to_screen(qd['f'], a, a['head']), a['z']


# ====================================================================== j04 "O PESSOAL DA ESTAÇÃO CUIDOU DELE. LEITE, COBERTOR... E UM NOME: JIM." (13,04-16,98)
T0d, T1d = 13.04, 16.98
CUT4 = W('e', 2) if False else W('nome') - 0.55                 # contraplano: o carregador sorrindo com o bigode pingando
XC4, ZC4 = PX + 0.62, PZ - 0.05
K4 = AT.filled([
    (0.0, B.base(-80.0, expr='happy', hip=HIP0 * 0.45, lean=30.0, head_dy=18.0, look=(-0.7, -0.9), hand_shape={'R': 'open', 'L': 'open'},
                 arm_fk={'R': (55.0, 60.0), 'L': (45.0, 70.0)})),                       # agachado, mãos pra frente (pires e colete)
    (0.5, dict(arm_fk={'R': (60.0, 55.0), 'L': (50.0, 65.0)})), (1.2, dict(arm_fk={'R': (55.0, 60.0), 'L': (45.0, 70.0)})),
    (W('cobertor') - T0d - 0.35, dict(hip=HIP0 * 0.45, lean=30.0, head_dy=18.0)),
    (W('cobertor') - T0d, dict(hip=HIP0 * 0.36, lean=38.0, head_dy=24.0)),
    (CUT4 - T0d - 0.05, dict(hip=HIP0 * 0.36, lean=38.0, head_dy=24.0)),
    (CUT4 - T0d, dict(hip=HIP0 * 0.60, lean=18.0, head_dy=14.0)), (CUT4 - T0d + 0.25, dict(htilt=-6.0, look=(0.2, 0.2), lean=4.0, head_dy=4.0, expr='happy')),
    (3.94, dict(htilt=4.0)),
])


def j04_pup(tl):
    t = tl + T0d
    lam = int(tl * 6) % 2 == 0 and t < W('cobertor')
    return dict(X=PX, Z=PZ, Y=0.0, th=70.0, pose='sentado', filhote=1, triste=0.15, arreio=False, lingua=lam, boca=0.4 if lam else 0.0,
                feliz=0.6 if t > W('jim') else 0.0, sem_coracao=True, tremor=0, olhar=(0.6, 0.4) if t > W('jim') else (0.3, -0.9))


def j04_cam(tl):
    t = tl + T0d
    if t < CUT4:
        k = ease(tl / (CUT4 - T0d))
        return dict(pos=[PX + 0.20, 0.72, PZ + 2.05 - 0.12 * k], look=[PX + 0.20, 0.42, PZ], fov=46.0)
    k = ease((t - CUT4) / (T1d - CUT4))
    return dict(pos=[XC4 - 0.85, 1.12, ZC4 + 1.15 - 0.08 * k], look=[XC4, 1.06, ZC4], fov=40.0)


def j04_over(im, tq, tf, shot, qd):
    t = tq + T0d
    im = sepia(im, 0.50)
    d = ImageDraw.Draw(im, 'RGBA')
    an = qd['pigs'].get('jim', {}).get('anc')
    if an and t < CUT4:
        u = an['U']; hx, hy = an['cabeca']; gx, gy = qd['pigs']['jim']['al']
        if t < W('cobertor') + 0.3:                               # pires de leite embaixo do focinho
            cx, cy = hx + 0.10 * u, gy + 0.01 * u
            d.ellipse((cx - 0.16 * u, cy - 0.04 * u, cx + 0.16 * u, cy + 0.04 * u), fill=(240, 236, 228, 255), outline=(28, 20, 18, 255), width=5)
            d.ellipse((cx - 0.11 * u, cy - 0.022 * u, cx + 0.11 * u, cy + 0.022 * u), fill=(252, 250, 244, 255))
        if t >= W('cobertor'):                                    # o colete do carregador enrolado no filhote (cobertor), seguro pelas mãos dele
            k = ease(min(1.0, (t - W('cobertor')) / 0.3))
            bx_, by_ = an['costas']
            ex = hx + (bx_ - 0.16 * u - hx) * k
            pts = [(hx - 0.02 * u, hy + 0.10 * u), (ex, by_ - 0.04 * u), (ex - 0.02 * u, gy - 0.03 * u), (hx + 0.02 * u, gy - 0.05 * u)]
            d.polygon(pts, fill=(58, 50, 44, 255), outline=(28, 20, 18, 255))
            d.line([(hx - 0.01 * u, hy + 0.14 * u), (hx + 0.01 * u, gy - 0.08 * u)], fill=(40, 34, 30, 255), width=4)
    if t >= CUT4:                                                 # bigode pingando leite
        hh = heads(shot, qd, 'carregador')
        if hh:
            (hx, hy), z = hh
            for j in range(3):
                ph = ((tq * 1.6) + j / 3) % 1.0
                yy = hy + (0.62 + 0.40 * ph) * 150 * z; xx = hx + (-95 + 30 * j) * z
                d.ellipse((xx - 7 * z, yy - 9 * z, xx + 7 * z, yy + 9 * z), fill=(252, 250, 244, 230))
    stamp(im, 'JIM', t, W('jim'), 140, rot=-6)
    qd['ov_txt'] = [(200, 1620, 880, 1910)] if t >= W('jim') else []
    return im


tCob4 = W('cobertor') - T0d


def j04_toca(tl):
    if tl >= CUT4 - T0d - 0.05:
        return None
    ph = math.sin(tl * 2 * math.pi * 1.4)
    pet = dict(u=0.05 * ph, v=-0.07 + 0.02 * abs(ph))
    cob = dict(u=0.02, v=-0.01)
    k = min(1.0, max(0.0, (tl - (tCob4 - 0.30)) / 0.30))
    w = rampa(tl, 0.0, 0.25, 99, 100)
    if k < 0.5:
        out = [('R', dict(pig='jim', parte='cabeca', dx=pet['u'], dy=pet['v'], w=w, mao='open'))]
    else:
        out = [('R', dict(pig='jim', parte='cabeca', dx=-0.05, dy=0.13, w=w, mao='fist'))]
    if k > 0:
        out.append(('L', dict(pig='jim', parte='cabeca', dx=-0.14, dy=0.15 + 0.01 * math.sin(tl * 9), w=ease(k), mao='fist')))
    return out


_a4 = B.gente('carregador', 'carregador', XC4, ZC4, K4)
_a4.update(XW=lambda tl: (PX + 0.50 - 0.10 * ease(min(1.0, max(0.0, (tl - tCob4 + 0.35) / 0.35)))) if tl < CUT4 - T0d else XC4, toca=j04_toca)
SH['j04'] = PGN.Shot('j04', 0, T0d, T1d, j04_cam, main=None, cuts=(int(round((CUT4 - T0d) * 24)),), pigs=[B.cao('jim', j04_pup)],
                     actors=[_a4], overlay=j04_over)
SH['j04'].luz = LZ.PADRAO


# ====================================================================== j05 "QUANDO FICOU BOM, GANHOU UM UNIFORME: UM ARREIO COM UMA CAIXINHA" (16,98-20,69)
T0e, T1e = 16.98, 20.69
tU = W('uniforme') - T0e


def j05_jim(tl):
    t = tl + T0e
    vest = tl >= tU
    k = max(0.0, min(1.0, (tl - tU) / 0.5))
    pump = 0.0 if not vest else (1.0 if tl > tU + 0.5 else k)
    sq = 0.0
    if vest and tl < tU + 0.12: sq = 0.45                            # squash: se encolhe pra vestir
    elif vest and tl < tU + 0.30: sq = -0.35                         # stretch: estufa o peito
    return dict(X=0.4, Z=-0.6, th=55.0, pose='em_pe', arreio=vest, estufa=0.2 + 0.9 * pump, sq=sq, feliz=0.6 if vest else 0.2, sem_coracao=True,
                olhar=(0.4, 0.6) if vest else (0.0, 0.0), orelha=1.0 if vest else 0.7)


def j05_cam(tl):                                                    # plano americano de baixo pra cima (contra-plongée) com creep
    k = ease(tl / 3.71)
    return dict(pos=[0.40, 0.22, -0.6 + 1.45 - 0.10 * k], look=[0.32, 0.32, -0.6], fov=46.0 - 4.0 * k)


def j05_over(im, tq, tf, shot, qd):
    t = tq + T0e
    im = sepia(im, 0.35)
    if tq >= tU and tq < tU + 0.25:
        d = ImageDraw.Draw(im, 'RGBA')
        bx = B.pig_box(qd, 'jim')
        if bx:
            x0, y0, x1, y1 = bx
            for j in range(10):                                     # estrelinhas do "vestiu!"
                a = j * math.pi / 5; r = (x1 - x0) * (0.5 + 2.0 * (tq - tU))
                cx, cy = (x0 + x1) / 2 + math.cos(a) * r, (y0 + y1) / 2 + math.sin(a) * r * 0.7
                d.line((cx - 12, cy, cx + 12, cy), fill=(255, 236, 150, 230), width=5); d.line((cx, cy - 12, cx, cy + 12), fill=(255, 236, 150, 230), width=5)
    lab(im, 'UNIFORME', t, W('uniforme'), x=540, y=170, size=54)
    qd['ov_txt'] = [(300, 110, 780, 240)] if t >= W('uniforme') else []
    return im


SH['j05'] = PGN.Shot('j05', 0, T0e, T1e, j05_cam, main=None, pigs=[B.cao('jim', j05_jim)], overlay=j05_over)
SH['j05'].luz = LZ.PADRAO


# ====================================================================== j06 "O TRABALHO? PEDIR MOEDAS PRAS VIÚVAS E ÓRFÃOS DOS FERROVIÁRIOS." (20,69-24,23)
T0f, T1f = 20.69, 24.23
PASS = [('dama', 'dama', -1.30, -1.05), ('cartola', 'cartola', 0.10, -1.20), ('touca', 'touca', 1.50, -1.00), ('menino1', 'menino1', 2.85, -1.10)]
PARADAS = [(0.25, -1.30), (1.15, 0.10), (2.05, 1.50), (2.95, 2.85)]       # (tempo de chegar, x do passageiro)


def j06_jx(tl):
    x = -2.4
    prev_t, prev_x = 0.0, -2.4
    for (tc, xp) in PARADAS:
        if tl < tc:
            return lin(prev_x, xp + 0.30, ease((tl - prev_t) / (tc - prev_t)))
        prev_t, prev_x = tc + 0.45, xp + 0.30
        if tl < prev_t:
            return xp + 0.30
    return prev_x


def j06_jim(tl):
    x = j06_jx(tl)
    parado = any(tc <= tl < tc + 0.45 for tc, _ in PARADAS)
    return dict(X=x, Z=-0.55, th=-20.0 if parado else 80.0, pose='pedindo' if parado else 'trote', fase=tl * 3.2, feliz=0.6 if parado else 0.3,
                olhar=(0.0, 0.8) if parado else (0.6, 0.2), boca=0.2 if parado else 0.0, sem_coracao=True)


def j06_cam(tl):
    x = j06_jx(tl)
    return dict(pos=[x + 0.25, 1.05, 2.6], look=[x + 0.25, 0.75, -1.0], fov=46.0)


def j06_over(im, tq, tf, shot, qd):
    t = tq + T0f
    d = ImageDraw.Draw(im, 'RGBA')
    an = qd['pigs'].get('jim', {}).get('anc')
    for i in (1, 3):                                                # a moeda cai da mão do passageiro na caixinha
        tc = PARADAS[i][0]; nm = PASS[i][0]
        if an and nm in qd['actors'] and tc - 0.05 <= tq <= tc + 0.32:
            ai = qd['actors'][nm]; hx, hy = shot.to_screen(qd['f'], ai, ai['lim']['L']['hand'])
            cx, cy = an['caixa']
            k = 0.0 if tq < tc + 0.12 else min(1.0, (tq - tc - 0.12) / 0.16)
            B.moeda(d, hx + (cx - hx) * k, hy + (cy - hy) * k * k, 0.05 * an['U'], brilho=0.5 if k < 1 else 0.0)
    lab(im, 'FUNDO DAS VIÚVAS E ÓRFÃOS', t, W('viúvas'), x=540, y=170, size=44)
    qd['ov_txt'] = [(120, 110, 960, 230)] if t >= W('viúvas') else []
    return im


def _k6(i, th):
    tc = PARADAS[i][0]; ks = [(0.0, B.base(th, expr='neutral', look=(0.0, -0.7)))]
    hp, ln, hd = (0.50, 44.0, 26.0) if i == 1 else (0.70, 34.0, 20.0)
    if tc - 0.30 > 0.0: ks.append((tc - 0.30, dict()))
    ks += [(max(0.02, tc - 0.02), dict(expr='happy', hip=HIP0 * hp, lean=ln, head_dy=hd, look=(0.4, -0.9))),
           (tc + 0.40, dict(expr='happy', hip=HIP0 * hp, lean=ln, head_dy=hd, look=(0.4, -0.9))),
           (min(3.50, tc + 0.70), dict(expr='happy', look=(0.3, -0.6)))]
    if tc + 0.70 < 3.54: ks.append((3.54, dict()))
    return AT.filled(ks)


K6 = {n: _k6(i, th) for i, (n, th) in enumerate((('dama', 20.0), ('cartola', -20.0), ('touca', 15.0), ('menino1', -10.0)))}
def j06_toca_de(i):
    tc = PARADAS[i][0]
    def f(tl):
        w = rampa(tl, tc - 0.12, tc + 0.12, tc + 0.38, tc + 0.62)
        if w <= 0: return None
        if i % 2 == 0:                                              # carinho na cabeça
            ph = math.sin((tl - tc) * 2 * math.pi * 2.2)
            return [('L', dict(pig='jim', parte='cabeca', dx=0.04 * ph, dy=-0.03, w=w, mao='open'))]
        return [('L', dict(pig='jim', parte='caixa', dy=-0.30 if i == 1 else -0.12, w=w, mao='fist' if tl < tc + 0.12 else 'open'))]   # solta a moeda na caixinha
    return f


def j06_atores():
    out = []
    for i, (n, st, x, z) in enumerate(PASS):
        a = B.gente(n, st, x, z, K6[n]); tc = PARADAS[i][0]
        a.update(toca=j06_toca_de(i), zs=(lambda tl, tc=tc, z=z: -0.54 if tc - 0.15 <= tl <= tc + 0.65 else z))
        out.append(a)
    return out


SH['j06'] = PGN.Shot('j06', 0, T0f, T1f, j06_cam, main=None, pigs=[B.cao('jim', j06_jim)],
                     actors=j06_atores(), overlay=j06_over)
SH['j06'].luz = LZ.PADRAO


# ====================================================================== j07 "E A CADA MOEDA QUE CAÍA... ELE LATIA." (24,23-26,50)
T0g, T1g = 24.23, 26.50
CUT7 = W('latia') - 0.12
K7 = AT.filled([(0.0, B.base(-30.0, expr='neutral', look=(0.0, -0.8), arm_fk={'R': (60.0, 40.0), 'L': (-6.0, -14.0)})),
                (CUT7 - T0g, dict()),
                (CUT7 - T0g + 0.10, dict(squash=0.90, head_dy=10.0)),                                      # antecipação
                (CUT7 - T0g + 0.22, dict(squash=1.12, head_dy=-18.0, expr='shock', brow_up=0.8, arm_fk={'R': (-140.0, 20.0), 'L': (140.0, -20.0)}, hand_shape={'R': 'open', 'L': 'open'})),  # TAKE
                (CUT7 - T0g + 0.45, dict(squash=1.04, head_dy=-6.0)), (2.27, dict(squash=1.0))])


def j07_jim(tl):
    t = tl + T0g
    L = W('latia') - 0.05
    d = dict(X=0.55, Z=-0.55, th=-70.0, pose='sentado', sem_coracao=True, olhar=(-0.5, 0.6), feliz=0.0)
    if L - 0.17 <= t < L:                                         # antecipação: encolhe a cabeça e fecha o olho, puxa o ar
        k = (t - (L - 0.17)) / 0.17
        d.update(sq_cab=-0.5 * k, blink=0.6, sq=0.25 * k, boca=0.0)
    elif L <= t < L + 0.20:                                       # AU!: cabeça achata pra frente, bocão com dentes, orelhas pro alto, pulinho
        k = (t - L) / 0.20
        d.update(boca=1.0, sq_cab=1.0, orelhas_sobem=1.0, blink=1.0, sq=-0.30, hy=0.06 * math.sin(math.pi * min(1.0, k * 1.4)), estufa=1.0)
    elif L + 0.20 <= t < L + 0.42:                                # recuo (follow-through): a boca fecha devagar, orelhas balançam
        k = (t - L - 0.20) / 0.22
        d.update(boca=0.5 * (1 - k), sq_cab=0.3 * (1 - k), orelha=0.5 + 0.5 * math.cos(k * 9), olhar=(-0.4, 0.4), estufa=1.0)
    elif t >= L + 0.42:                                           # orgulhoso com a moeda
        d.update(feliz=0.6, estufa=1.0, olhar=(-0.4, 0.7))
    return d


def j07_cam(tl):
    t = tl + T0g
    if t < CUT7:                                                  # close da fenda (de cima, a moeda entra)
        return dict(pos=[0.72, 0.88, -0.55 + 0.55], look=[0.60, 0.40, -0.58], fov=34.0)
    k = ease((t - CUT7) / (T1g - CUT7))
    return dict(pos=[0.10, 1.05, 2.30 - 0.25 * k], look=[0.10, 0.85, -0.8], fov=46.0)


def j07_over(im, tq, tf, shot, qd):
    t = tq + T0g
    d = ImageDraw.Draw(im, 'RGBA')
    if t < CUT7:
        sx, sy = 400, 560                                         # a fenda, no close (em cima da caixinha)
        k = min(1.0, max(0.0, (t - (W('moeda') + 0.1)) / 0.45))
        if k < 1.0:
            B.moeda(d, sx, sy - (1 - k * k) * 520, 46, brilho=0.6)
        else:
            B.plim(im, sx + 260, sy - 180, t - W('moeda') - 0.55, size=110)
    else:                                                          # a cartola voando em arco (follow-through)
        hh = heads(shot, qd, 'cartola')
        if hh and t > CUT7 + 0.20:
            (hx, hy), z = hh
            k = min(1.0, (t - CUT7 - 0.20) / 0.9)
            cx = hx + 520 * k * z; cy = hy - (120 + 700 * k - 520 * k * k) * z
            ang = 200 * k
            w_, h_ = 70 * z, 80 * z
            pts = [(-w_, h_), (w_, h_), (w_ * 0.8, -h_), (-w_ * 0.8, -h_)]
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            P_ = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
            d.polygon(P_, fill=(26, 26, 30, 255), outline=(10, 10, 12, 255))
            b_ = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in ((-w_ * 1.5, h_), (w_ * 1.5, h_), (w_ * 1.5, h_ + 14 * z), (-w_ * 1.5, h_ + 14 * z))]
            d.polygon(b_, fill=(26, 26, 30, 255))
        L = W('latia') - 0.05
        if L <= t < L + 0.45:                                     # ondas de som saindo da boca
            bx = B.pig_box(qd, 'jim')
            if bx:
                mx, my = bx[0] + 0.02 * (bx[2] - bx[0]), bx[1] + 0.35 * (bx[3] - bx[1])
                for j in range(3):
                    r = 50 + 90 * j + 260 * (t - L)
                    al = int(255 * max(0.0, 1 - (t - L) / 0.45))
                    d.arc((mx - r, my - r, mx + r * 0.6, my + r), 120, 240, fill=(255, 255, 255, al), width=10)
                    d.arc((mx - r, my - r, mx + r * 0.6, my + r), 120, 240, fill=(30, 20, 15, al), width=4)
        if W('latia') <= t < W('latia') + 0.7:
            bx = B.pig_box(qd, 'jim')
            if bx: PGN.comic(im, 'AU!', int(bx[0] - 40), int(bx[1] - 120), 120, t - W('latia'))
    stamp(im, 'LATIA', t, W('latia'), 120, rot=5)
    qd['ov_txt'] = [(200, 1620, 880, 1910)] if t >= W('latia') else []
    return im


SH['j07'] = PGN.Shot('j07', 0, T0g, T1g, j07_cam, main=None, cuts=(int(round((CUT7 - T0g) * 24)),), pigs=[B.cao('jim', j07_jim)],
                     actors=[B.gente('cartola', 'cartola', -0.25, -0.75, K7, on=lambda tl: tl + T0g >= CUT7, extra=lambda tl, e: dict(noHat=tl + T0g >= CUT7 + 0.20))],
                     overlay=j07_over)
SH['j07'].luz = LZ.PADRAO


# ====================================================================== j08 "MAS O JIM NÃO ERA UM CACHORRO QUALQUER. SENTAR, PEDIR, SE FINGIR DE MORTO..." (26,50-31,28)
T0h, T1h = 26.50, 31.28
TR = [(W('sentar'), dict(pose='sentado')), (W('pedir', 1), dict(pose='pedindo', boca=0.3, lingua=True)),
      (W('morto'), dict(pose='morto', th=88.0, blink=1.0, lingua=True, boca=0.6, arreio=False))]
CUTS8 = [int(round((tt - 0.06 - T0h) * 24)) for tt, _ in TR]


def j08_jim(tl):
    t = tl + T0h
    d = dict(X=0.0, Z=-0.6, th=60.0, pose='em_pe', estufa=1.0, feliz=0.5, sem_coracao=True, olhar=(0.4, 0.5))
    for tt, p in TR:
        if t >= tt - 0.06:
            d = dict(X=0.0, Z=-0.6, th=60.0, estufa=0.8, sem_coracao=True, olhar=(0.4, 0.4), feliz=0.4); d.update(p)
    return d


def j08_cam(tl):
    t = tl + T0h
    if t < TR[0][0] - 0.06:                                       # o Jim orgulhoso, câmera de baixo assentando
        k = CO.ease_out(tl / 0.6)
        return dict(pos=[0.25, 0.30 + 0.05 * k, 0.85 - 0.10 * k], look=[0.05, 0.32, -0.6], fov=44.0)
    if t >= W('morto') - 0.06:                                    # o morto é comprido: abre um pouco pra caber inteiro
        return dict(pos=[-0.20, 0.62, 1.30], look=[-0.28, 0.20, -0.6], fov=44.0)
    return dict(pos=[0.20, 0.48, 0.95], look=[0.0, 0.25, -0.6], fov=44.0)      # os 3 truques no MESMO enquadramento (jump cuts)


def j08_over(im, tq, tf, shot, qd):
    t = tq + T0h
    nm = None
    for tt, (txt) in zip([x[0] for x in TR], ('SENTA', 'PEDE', 'MORTO')):
        if t >= tt: nm = (txt, tt)
    if nm and nm[0] == 'MORTO':
        bx = B.pig_box(qd, 'jim')
        if bx:
            d = ImageDraw.Draw(im, 'RGBA')
            x0, y0, x1, y1 = bx
            hx, hy = x0 + 0.80 * (x1 - x0), y0 + 0.70 * (y1 - y0)
            for j in range(3):                                      # estrelinhas de tontura girando
                a = tq * 5.0 + j * 2.094
                cx, cy = hx + math.cos(a) * 120, hy - 150 + math.sin(a) * 36
                r1, r2 = 30, 12
                pts = [(cx + (r1 if q % 2 == 0 else r2) * math.cos(q * math.pi / 5 - math.pi / 2), cy + (r1 if q % 2 == 0 else r2) * math.sin(q * math.pi / 5 - math.pi / 2)) for q in range(10)]
                d.polygon(pts, fill=(255, 220, 70, 255), outline=(40, 28, 20, 255))
    if nm:
        stamp(im, nm[0], t, nm[1], 110, rot=-5 if nm[0] != 'PEDE' else 5)
    qd['ov_txt'] = [(200, 1620, 880, 1910)] if nm else []
    return im


SH['j08'] = PGN.Shot('j08', 0, T0h, T1h, j08_cam, main=None, cuts=tuple(CUTS8), pigs=[B.cao('jim', j08_jim)], overlay=j08_over)
SH['j08'].luz = LZ.PADRAO


# ====================================================================== j09 "...E SENTAR NUMA CADEIRA, DE CACHIMBO NA BOCA E BONÉ NA CABEÇA." (31,28-34,51)
T0i, T1i = 31.28, 34.51
CX9 = 0.0
K9 = AT.filled([(0.0, B.base(-40.0, expr='happy', look=(-0.6, -0.3), arm_fk={'R': (60.0, 40.0), 'L': (-6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'}, mouth='A')),
                (0.3, dict(squash=0.96, head_dy=6.0)), (0.5, dict(squash=1.04, head_dy=-4.0)), (0.7, dict(squash=0.96, head_dy=6.0)), (0.9, dict(squash=1.03)),
                (1.1, dict(squash=0.97, head_dy=5.0)), (1.3, dict(squash=1.02)), (3.23, dict())])


def j09_jim(tl):
    return dict(X=CX9, Z=-0.6, Y=0.30, th=25.0, pose='sentado', estufa=0.4, feliz=0.0, olhar=(-0.2, -0.3), blink=0.45, sem_coracao=True)


def j09_cam(tl):
    k = ease(tl / 3.23)
    return dict(pos=[0.36, 0.80, 2.05 - 0.10 * k], look=[0.36, 0.55, -0.7], fov=46.0)


def j09_over(im, tq, tf, shot, qd):
    t = tq + T0i
    d = ImageDraw.Draw(im, 'RGBA')
    bx = B.pig_box(qd, 'jim')
    if bx:
        x0, y0, x1, y1 = bx; w = x1 - x0; h = y1 - y0
        # cadeira: assento na frente do traseiro, pernas até o chão, encosto atrás (lado esquerdo)
        sy = y1 - 0.02 * h
        d.rectangle((x0 - 0.10 * w, sy, x1 + 0.05 * w, sy + 0.06 * h), fill=(120, 76, 40, 255), outline=(28, 20, 18, 255), width=6)
        gy = shot.proj(qd['f'], CX9, 0.0, -0.6)[1]
        for xx in (x0 - 0.05 * w, x1 - 0.02 * w):
            d.rectangle((xx - 8, sy + 0.06 * h, xx + 8, gy), fill=(100, 62, 32, 255), outline=(28, 20, 18, 255), width=4)
        if t >= W('boné') - 0.05:                                 # boné de ferroviário torto, apoiado nas orelhas
            hx, hy = x0 + 0.60 * w, y0 + 0.13 * h
            cw = 0.36 * w
            d.chord((hx - cw, hy - 0.55 * cw, hx + cw, hy + 0.45 * cw), 180, 360, fill=(38, 44, 62, 255), outline=(14, 14, 18, 255), width=6)
            d.polygon([(hx - 0.2 * cw, hy - 0.02 * cw), (hx + 1.25 * cw, hy + 0.10 * cw), (hx + 1.10 * cw, hy + 0.28 * cw), (hx - 0.2 * cw, hy + 0.16 * cw)], fill=(20, 22, 30, 255), outline=(10, 10, 14, 255))
            d.ellipse((hx - 0.10 * cw, hy - 0.45 * cw, hx + 0.10 * cw, hy - 0.25 * cw), fill=(216, 176, 72, 255))
        if t >= W('cachimbo') - 0.05:                             # cachimbo nos dentes + fumacinha
            mx, my = x0 + 0.86 * w, y0 + 0.30 * h
            d.line((mx, my, mx + 0.14 * w, my + 0.06 * w), fill=(70, 40, 20, 255), width=10)
            d.rounded_rectangle((mx + 0.12 * w, my - 0.02 * w, mx + 0.20 * w, my + 0.10 * w), 6, fill=(90, 52, 26, 255), outline=(28, 20, 18, 255), width=4)
            for j in range(3):
                ph = (tq * 0.9 + j / 3) % 1.0
                r = 10 + 18 * ph
                d.ellipse((mx + 0.16 * w - r + 20 * math.sin(ph * 6), my - 0.05 * w - 160 * ph - r, mx + 0.16 * w + r + 20 * math.sin(ph * 6), my - 0.05 * w - 160 * ph + r), fill=(240, 236, 230, int(150 * (1 - ph))))
        # jornal aberto na frente das patas
        jx, jy = x0 + 0.50 * w, y0 + 0.80 * h
        d.polygon([(jx - 0.28 * w, jy - 0.13 * h), (jx + 0.28 * w, jy - 0.16 * h), (jx + 0.30 * w, jy + 0.05 * h), (jx - 0.26 * w, jy + 0.07 * h)], fill=(236, 228, 206, 255), outline=(28, 20, 18, 255))
        for j in range(3):
            yy = jy - 0.09 * h + j * 0.05 * h
            d.line((jx - 0.24 * w, yy, jx + 0.24 * w, yy - 0.01 * h), fill=(90, 80, 70, 200), width=4)
    if W('cadeira') <= t:
        hh = heads(shot, qd, 'menino1')
    qd['ov_txt'] = []
    return im


SH['j09'] = PGN.Shot('j09', 0, T0i, T1i, j09_cam, main=None, pigs=[B.cao('jim', j09_jim)],
                     actors=[B.gente('menino1', 'menino1', 0.78, -0.95, K9)], overlay=j09_over)
SH['j09'].luz = LZ.PADRAO


# ====================================================================== j10 "ELE APAGAVA FÓSFORO ACESO... ROSNANDO." (34,51-36,97) detalhe extremo
T0j, T1j = 34.51, 36.97
tR = W('rosnando') - T0j


def j10_jim(tl):
    ros = tl >= tR - 0.1
    return dict(X=0.0, Z=-0.6, th=85.0, pose='sentado', boca=0.25 if ros else 0.0, olhar=(0.8, -0.2), orelha=0.3 + 0.7 * abs(math.sin(tl * 9)) if ros else 0.8,
                sq_cab=0.25 * abs(math.sin(tl * 16)) if ros else 0.0, sem_coracao=True)


def j10_cam(tl):
    k = ease(tl / 2.46)
    return dict(pos=[0.22, 0.50, -0.6 + 1.05 - 0.08 * k], look=[0.26, 0.38, -0.6], fov=38.0)


def j10_over(im, tq, tf, shot, qd):
    t = tq + T0j
    d = ImageDraw.Draw(im, 'RGBA')
    bx = B.pig_box(qd, 'jim')
    if bx:
        x0, y0, x1, y1 = bx
        w = x1 - x0; s_ = min(1.15, w / 520.0)
        fx, fy = min(985, x1 + 70 * s_), y0 + 0.22 * (y1 - y0)
        d.line((fx + 60 * s_, fy + 300 * s_, fx, fy + 25 * s_), fill=(28, 20, 18, 255), width=int(20 * s_))
        d.line((fx + 60 * s_, fy + 300 * s_, fx, fy + 25 * s_), fill=(226, 200, 150, 255), width=int(12 * s_))      # o palito
        d.ellipse((fx - 14 * s_, fy + 10 * s_, fx + 14 * s_, fy + 40 * s_), fill=(160, 40, 30, 255), outline=(28, 20, 18, 255), width=3)
        apaga = tq >= tR + 0.35
        if not apaga:
            fl = 1.0 + 0.25 * math.sin(tq * 40)
            d.ellipse((fx - 30 * s_ * fl, fy - 85 * s_ * fl, fx + 30 * s_ * fl, fy + 22 * s_), fill=(255, 170, 40, 235))
            d.ellipse((fx - 15 * s_ * fl, fy - 48 * s_ * fl, fx + 15 * s_ * fl, fy + 14 * s_), fill=(255, 245, 190, 255))
            g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)                       # a chama ilumina o focinho
            gd.ellipse((fx - 260 * s_, fy - 260 * s_, fx + 260 * s_, fy + 260 * s_), fill=(255, 190, 90, 40))
            im = Image.alpha_composite(im.convert('RGBA'), g).convert('RGB'); d = ImageDraw.Draw(im, 'RGBA')
        else:                                                       # fsss: a fumacinha sobe em arco
            k = min(1.0, (tq - tR - 0.35) / 1.0)
            for j in range(6):
                u = min(1.0, k * 1.3 - j * 0.12)
                if u <= 0: continue
                xx = fx + 90 * s_ * math.sin(u * 3.2) * u; yy = fy - 420 * s_ * u
                r = (16 + 40 * u) * s_
                d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(214, 214, 218, int(180 * (1 - u))))
            if tq < tR + 0.9:
                PGN.comic(im, 'FSSS', int(min(940, fx)), int(fy - 300 * s_), 64, tq - tR - 0.35)
    if tq >= tR and tq < tR + 0.6 and bx:
        PGN.comic(im, 'GRRR', int(max(160, bx[0] + 60)), int(max(320, bx[1] - 30)), 80, tq - tR)
    qd['ov_txt'] = []
    return im


SH['j10'] = PGN.Shot('j10', 0, T0j, T1j, j10_cam, main=None, pigs=[B.cao('jim', j10_jim)], overlay=j10_over)
SH['j10'].luz = LZ.PADRAO


# ====================================================================== j11 "ÀS VEZES SUBIA NO TREM ERRADO. FOI PARAR EM PADDINGTON." (36,97-40,16)
T0k, T1k = 36.97, 40.16
CUT11 = W('parar') - 0.20
tP = CUT11 - T0k
KG = AT.filled([(0.0, B.base(-70.0, expr='angry', look=(-0.4, -0.7))), (0.9, dict(htilt=-5.0)),
                (2.0, dict(htilt=4.0)),
                (2.6, dict(arm_fk={'R': (-95.0, 0.0), 'L': (-6.0, -14.0)}, hand_shape={'R': 'point', 'L': 'relax'}, look=(0.6, 0.0))),     # aponta o trem de volta
                (3.19, dict())])


def j11_jim(tl):                                                    # Slough: entra no vagão errado
    k = ease(tl / tP)
    return dict(X=lin(1.2, -0.9, k), Z=-1.4, th=-80.0, pose='trote', fase=tl * 3.2, olhar=(-0.6, 0.3), feliz=0.5, sem_coracao=True)


def j11_cam(tl):                                                    # viagem lateral rápida junto do trem saindo
    k = tl / tP
    x = lin(0.9, -1.4, k * k)
    return dict(pos=[x, 1.05, 1.6], look=[x - 0.2, 0.70, -2.5], fov=48.0)


def j11_over(im, tq, tf, shot, qd):
    t = tq + T0k
    im = sepia(im, 0.35)
    d = ImageDraw.Draw(im, 'RGBA')
    v = min(1.0, tq / tP)
    for j in range(14):                                             # rastro leve de velocidade
        y = 300 + j * 95
        d.line((0, y, 1080, y + 6), fill=(255, 250, 235, int(60 * v)), width=6)
    if tq > 0.5:
        PGN.comic(im, 'PIUÍ!', 760, 360, 70, tq - 0.5)
    qd['ov_txt'] = []
    return im


SH['j11'] = PGN.Shot('j11', 0, T0k, CUT11, j11_cam, main=None, pigs=[B.cao('jim', j11_jim)], overlay=j11_over)
SH['j11'].luz = LZ.PADRAO
T0k2 = CUT11
tF = W('paddington') + 0.15 - T0k2                                 # snap no Jim logo depois de PADDINGTON


def j11b_jim(tl):
    return dict(X=0.55, Z=-0.80, th=-70.0 if tl < tF - CO.ANTES else -40.0, pose='sentado', olhar=(-0.5, 0.9), feliz=0.0, sem_coracao=True, estufa=0.8)


def j11b_cam(tl):                                                   # guarda × Jim se encarando (plano médio) + snap 3/4 no rosto do Jim
    c0 = dict(pos=[0.10, 1.30, 2.70], look=[0.10, 1.00, -0.75], fov=46.0)
    if tl < tF - CO.ANTES:
        k = CO.ease_out(tl / 0.6)
        return dict(pos=[c0['pos'][0], c0['pos'][1], c0['pos'][2] + 0.10 * (1 - k)], look=c0['look'], fov=46.0)
    k = CO.ease_snap((tl - (tF - CO.ANTES)) / 0.35)
    c1 = dict(pos=[0.32, 0.55, 0.30], look=[0.55, 0.32, -0.80], fov=40.0)
    return dict(pos=CO.lerp3(c0['pos'], c1['pos'], k), look=CO.lerp3(c0['look'], c1['look'], k), fov=46.0 - 6.0 * k)


def j11b_over(im, tq, tf, shot, qd):
    t = tq + T0k2
    lab(im, 'PADDINGTON', t, W('paddington'), x=700, y=640, size=56)
    qd['ov_txt'] = [(420, 580, 980, 700)] if t >= W('paddington') else []
    return im


KG2 = AT.filled([(0.0, B.base(55.0, expr='angry', look=(0.6, -0.8))), (0.6, dict(htilt=-5.0)),
                 (0.45, dict(look=(0.6, 0.0), head_dy=4.0)),                                                                 # de costas: só balança a cabeça
                 (3.2, dict())])
SH['j11b'] = PGN.Shot('j11b', 3, T0k2, T1k, j11b_cam, main=None, cuts=(), pigs=[B.cao('jim', j11b_jim)],
                      actors=[B.gente('guarda', 'guarda', -0.30, -0.95, KG2)], overlay=j11b_over)
SH['j11b'].luz = LZ.PADRAO


# ====================================================================== j12 "UMA VEZ FOI PRA WINDSOR... RECUSOU... E VOLTOU ANDANDO." (40,16-45,30)
T0l, T1l = 40.16, 45.30
CUT12 = W('voltou') - 0.15
tRe = W('recusou') - T0l
K12 = AT.filled([(0.0, B.base(-70.0, expr='happy', arm_fk={'R': (-80.0, 10.0), 'L': (-6.0, -14.0)}, hand_shape={'R': 'open', 'L': 'relax'}, look=(-0.5, -0.6))),
                 (tRe, dict(expr='shock', brow_up=0.6)), (tRe + 0.6, dict(expr='sad')), (CUT12 - T0l, dict())])


def j12_jim(tl):
    t = tl + T0l
    if t < W('recusou'):
        return dict(X=0.25, Z=-0.55, th=-60.0, pose='sentado', olhar=(-0.6, 0.6), feliz=0.0, sem_coracao=True)
    if t < CUT12:                                                 # vira a cara, empina o nariz e sai
        k = min(1.0, (t - W('recusou')) / 0.25)
        return dict(X=0.25 + 0.6 * max(0.0, t - W('recusou') - 0.4), Z=-0.55, th=lin(-60.0, 80.0, k), pose='sentado' if t < W('recusou') + 0.4 else 'trote',
                    fase=tl * 2.6, olhar=(0.6, 1.0), blink=0.6, feliz=0.0, sem_coracao=True)
    x = -1.5 + 0.85 * (t - CUT12)                                  # na estrada: marcha de rabo em pé, cabeça alta
    return dict(X=x, Z=0.0, th=80.0, pose='trote', fase=(t - CUT12) * 2.2, olhar=(0.6, 1.0), blink=0.55, rabo=(t - CUT12) * 3.0, estufa=1.0, feliz=0.0,
                sq=0.10 * math.sin((t - CUT12) * 8.0), sem_coracao=True)


def j12_cam(tl):
    t = tl + T0l
    if t < CUT12:
        k = ease(tl / (CUT12 - T0l))
        return dict(pos=[-0.22, 1.05, 2.55 - 0.2 * k], look=[-0.22, 0.80, -1.0], fov=46.0)
    u = t - CUT12
    if u < 0.55:                                                   # geral curto (0,55 s) com Eton ao fundo
        return dict(pos=[-0.4, 2.6, 7.5], look=[-0.4, 1.4, -6.0], fov=48.0)
    x = -1.5 + 0.85 * u
    return dict(pos=[x + 0.05, 0.55, 2.2], look=[x + 0.08, 0.40, 0.0], fov=46.0)


def j12_over(im, tq, tf, shot, qd):
    t = tq + T0l
    if t < CUT12: im = sepia(im, 0.35)
    lab(im, 'WINDSOR', t, W('windsor'), x=540, y=170, size=58, t1=CUT12)
    lab(im, 'WINDSOR → A PÉ', t, CUT12, x=540, y=170, size=52)
    stamp(im, 'ANDANDO', t, W('andando'), 110, rot=-4)
    qd['ov_txt'] = [(180, 110, 900, 240)] + ([(150, 1620, 930, 1910)] if t >= W('andando') else [])
    return im


SH['j12'] = PGN.Shot('j12', 0, T0l, CUT12, j12_cam, main=None, pigs=[B.cao('jim', j12_jim)],
                     actors=[B.gente('carregador', 'carregador', -0.70, -1.10, K12)], overlay=j12_over)
SH['j12'].luz = LZ.PADRAO
T0l2 = CUT12


def j12b_jim(tl):
    return j12_jim(tl + T0l2 - T0l)


def j12b_cam(tl):
    return j12_cam(tl + T0l2 - T0l)


def j12b_over(im, tq, tf, shot, qd):
    return j12_over(im, tq + T0l2 - T0l, tf, shot, qd)


SH['j12b'] = PGN.Shot('j12b', 4, T0l2, T1l, j12b_cam, main=None, cuts=(13,), pigs=[B.cao('jim', j12b_jim)], overlay=j12b_over)
SH['j12b'].luz = dict(LZ.PADRAO, sol=(-0.95, -0.30), somb_shear=1.8, somb_flat=0.30)          # sol baixo na estrada: sombra comprida


# ====================================================================== j13 "NUM DESFILE EM 1896, 265 MOEDAS. SÓ CINCO ERAM DE PRATA." (45,30-52,33)
T0m, T1m = 45.30, 52.33
CUT13 = W('prata') - 0.25


def j13_jim(tl):
    t = tl + T0m
    tk = t >= W('prata')
    return dict(X=0.45, Z=0.45, Y=0.0, th=-40.0, pose='sentado', olhao=0.8 if tk else 0.0, olhar=(-0.5, -0.6) if not tk else (-0.3, -0.3), boca=0.4 if tk else 0.0,
                feliz=0.0, sem_coracao=True)


def j13_cam(tl):
    t = tl + T0m
    if t < CUT13:                                                  # plongée na mesa, perto
        k = ease(tl / (CUT13 - T0m))
        return dict(pos=[-0.10, 1.75 - 0.15 * k, 1.55], look=[-0.10, 0.0, 0.70], fov=46.0)
    k = CO.ease_snap((t - CUT13) / 0.35)                           # snap no olhão do Jim
    return dict(pos=[lin(-0.10, 0.62, k), lin(1.6, 0.52, k), lin(1.55, 1.40, k)], look=[lin(-0.10, 0.47, k), lin(0.0, 0.28, k), lin(0.70, 0.45, k)], fov=lin(46.0, 38.0, k))


def _rc(shot, f, x, z, r=0.022):
    a = shot.proj(f, x, 0.0, z); b = shot.proj(f, x + r, 0.0, z)
    return a, max(6.0, abs(b[0] - a[0]))


def j13_over(im, tq, tf, shot, qd):
    t = tq + T0m
    d = ImageDraw.Draw(im, 'RGBA')
    f = qd['f']
    if t < CUT13 + 0.4:
        import random
        R = random.Random(7)
        t0c = W('caixinha', 1) - 0.2
        caixa = shot.proj(f, -0.55, 0.30, 0.55)                    # a caixinha virada (de onde caem)
        for i in range(150):                                      # cascata: cada moeda cai da caixinha e assenta com sombra de contato
            ti = t0c + i * 0.016
            if t < ti: break
            ax, az = R.uniform(-0.55, 0.30), R.uniform(0.45, 1.00)
            (sx, sy), r = _rc(shot, f, ax, az)
            k = min(1.0, (t - ti) / 0.28)
            x = caixa[0] + (sx - caixa[0]) * k; y = caixa[1] + (sy - caixa[1]) * k - 120 * math.sin(math.pi * k)
            if k >= 1.0:
                d.ellipse((sx - r * 1.1 + 3, sy - r * 0.35 + 5, sx + r * 1.1 + 3, sy + r * 0.6 + 5), fill=(40, 24, 10, 110))
            B.moeda(d, x, y, r)
        if t >= W('prata') - 0.4:                                   # as 5 de prata separadas, brilhando
            for i in range(5):
                (sx, sy), r = _rc(shot, f, -0.10 + 0.07 * i, 0.82, 0.026)
                B.moeda(d, sx, sy, r, prata=True, brilho=0.6 + 0.4 * math.sin(tq * 10 + i))
        if t >= W('duzentas'):
            k = min(1.0, (t - W('duzentas')) / 1.2)
            PGN.label(im, '%d' % int(265 * k), 540, 220, 110, None)
    stamp(im, 'PRATA', t, W('prata'), 120, rot=5, col=(120, 120, 140))
    qd['ov_txt'] = [(300, 120, 780, 320)] + ([(200, 1620, 880, 1910)] if t >= W('prata') else [])
    return im


SH['j13'] = PGN.Shot('j13', 5, T0m, T1m, j13_cam, main=None, cuts=(int(round((CUT13 - T0m) * 24)),), pigs=[B.cao('jim', j13_jim, on=lambda tl: tl + T0m >= CUT13 - 0.5)], overlay=j13_over)
SH['j13'].luz = LZ.INTERIOR


# ====================================================================== j14 "EM DOIS ANOS, ELE JUNTOU QUARENTA LIBRAS. UNS CINCO MIL DE HOJE." (52,33-56,63)
T0n, T1n = 52.33, 56.63


def pilha(tl):                                                       # altura da pilha de moedas (m)
    return 0.55 * ease(tl / 2.6)


def j14_jim(tl):
    sobe = tl >= 2.7
    if not sobe:                                                     # do lado da pilha, olhando ela crescer
        return dict(X=0.65, Z=-0.55, Y=0.0, th=-30.0, pose='sentado', estufa=0.5, feliz=0.0, sem_coracao=True, olhar=(-0.3, 0.8),
                    hy=0.08 * max(0.0, math.sin((tl - 2.5) * 6.0)) if 2.5 < tl < 2.7 else 0.0)
    return dict(X=0.0, Z=-0.85, Y=pilha(tl) + 0.02, th=10.0, pose='sentado', estufa=1.0, feliz=0.8, sem_coracao=True, olhar=(0.0, 0.0))


def j14_cam(tl):                                                    # grua subindo com a pilha, assenta no Jim
    k = CO.ease_out(tl / 3.2)
    return dict(pos=[0.15, 0.55 + 0.55 * k, 1.9 - 0.25 * k], look=[0.05, 0.35 + 0.45 * k, -0.85], fov=46.0)


def j14_over(im, tq, tf, shot, qd):
    t = tq + T0n
    d = ImageDraw.Draw(im, 'RGBA')
    f = qd['f']
    hp = pilha(tq)
    camadas = int(hp / 0.03)
    for c in range(camadas):                                          # pirâmide de moedas (de baixo pra cima)
        y = 0.03 * c
        lw = 0.42 * (1 - c / max(1, camadas + 3))
        n = max(1, int(lw / 0.05))
        for i in range(n):
            x = -lw + (2 * lw) * (i + 0.5) / n
            sx, sy = shot.proj(f, x, y, -0.85 + 0.05)
            r = 0.045 * 260 / 0.42 * (sy / 1400) * 0.9
            B.moeda(d, sx, sy, max(8, r))
    lab(im, '£40 ≈ £5.000 HOJE', t, W('cinco', 2), x=540, y=170, size=56)
    stamp(im, 'HOJE', t, W('hoje', 1), 120, rot=-4)
    qd['ov_txt'] = [(120, 110, 960, 240)] + ([(200, 1620, 880, 1910)] if t >= W('hoje', 1) else [])
    return im


SH['j14'] = PGN.Shot('j14', 0, T0n, T1n, j14_cam, main=None, pigs=[B.cao('jim', j14_jim)], overlay=j14_over)
SH['j14'].luz = LZ.PADRAO


# ====================================================================== j15 "ATÉ QUE, NUMA NOITE DE NOVEMBRO... O JIM DEITOU NA PLATAFORMA. E NÃO LEVANTOU MAIS." (56,63-61,00)
T0o, T1o = 56.63, 61.00
tD = W('deitou') - T0o
tN = W('levantou') - T0o
K15 = AT.filled([(0.0, B.base(-70.0, expr='neutral', look=(-0.5, -0.6))),
                 (tD + 0.15, dict(expr='sad', look=(-0.6, -0.9), brow_up=0.5)),
                 (tD + 0.85, dict(expr='sad', hip=HIP0 * 0.36, lean=34.0, head_dy=24.0, look=(-0.6, -0.9), arm_fk={'R': (30.0, 40.0), 'L': (-6.0, -14.0)})),   # ajoelha do lado
                 (tN - 0.05, dict(expr='sad', hip=HIP0 * 0.36, lean=34.0, head_dy=24.0)),
                 (tN + 0.30, dict(arm_fk={'R': (-150.0, 30.0), 'L': (-6.0, -14.0)}, hand_shape={'R': 'fist', 'L': 'open'}, head_dy=20.0)),         # tira o boné
                 (4.37, dict(head_dy=22.0))])


def j15_jim(tl):
    if tl < tD:
        return dict(X=-3.05, Z=-1.55, th=70.0, pose='em_pe', olhar=(0.4, -0.2), blink=0.3, estufa=0.3, feliz=0.0, sem_coracao=True, rabo=tl * 0.6)
    k = min(1.0, (tl - tD) / 1.4)                                    # deita devagar, ainda de arreio
    return dict(X=-3.05, Z=-1.55, th=70.0, pose='sentado' if k < 0.45 else 'deitado', blink=min(1.0, 0.3 + k), olhar=(0.0, -0.4), feliz=0.0, sem_coracao=True,
                cabeca_chao=max(0.0, min(1.0, (k - 0.45) / 0.4)),
                rabo=0.0, resp=0.0 if tl > tN + 0.4 else tl / 2.5)


def j15_cam(tl):                                                    # câmera parada, plano médio baixo
    return dict(pos=[-2.70, 0.95, 1.25], look=[-2.75, 0.70, -1.8], fov=46.0)


def j15_over(im, tq, tf, shot, qd):
    t = tq + T0o
    d = ImageDraw.Draw(im, 'RGBA')
    if tq >= tN + 0.6:                                               # uma moeda escorrega da caixinha, roda no chão e para
        bx = B.pig_box(qd, 'jim')
        if bx:
            x0, y0, x1, y1 = bx
            k = min(1.0, (tq - tN - 0.6) / 1.4)
            cx = (x0 + x1) / 2 + 260 * CO.ease_out(k); cy = y1 + 6 - 30 * math.sin(min(1.0, k * 3) * math.pi) * (1 - k)
            r = 16
            sq = 0.35 + 0.65 * abs(math.cos(k * 10 * (1 - k)))
            d.ellipse((cx - r * sq, cy - r, cx + r * sq, cy + r), fill=(196, 140, 64, 255), outline=(28, 20, 18, 255), width=3)
    lab(im, '19 DE NOVEMBRO DE 1896', t, W('novembro'), x=540, y=430, size=48)
    qd['ov_txt'] = [(100, 370, 980, 500)] if t >= W('novembro') else []
    return im


def j15_toca(tl):
    w = rampa(tl, tD + 0.55, tD + 1.0, 99, 100)
    if w <= 0: return None
    ph = math.sin((tl - tD) * 2 * math.pi * 0.6)
    return [('L', dict(pig='jim', parte='cabeca', dx=-0.06 + 0.05 * ph, dy=-0.08, w=w, mao='open'))]


SH['j15'] = PGN.Shot('j15', 1, T0o, T1o, j15_cam, main=None, pigs=[B.cao('jim', j15_jim)],
                     actors=[dict(B.gente('carregador', 'carregador', -2.62, -1.62, K15, extra=lambda tl, e: dict(noHat=tl >= tN + 0.40)), toca=j15_toca)], overlay=j15_over)
SH['j15'].luz = dict(LZ.NOITE, sol=(-0.9, -0.4))


# ====================================================================== j16 "OS PASSAGEIROS FIZERAM UMA VAQUINHA... PRA ELE NUNCA SAIR DA ESTAÇÃO." (61,00-64,10)
T0p, T1p = 61.00, 64.10
EXK, XWK = B.andar('menino2', 90.0, -1.6)
tK = 1.3
K16 = AT.filled([(0.0, B.base(80.0, expr='neutral', look=(0.6, 0.3))), (tK, dict(th=30.0, hth=20.0, look=(0.4, 0.6))),
                 (tK + 0.5, dict(arm_fk={'R': (-6.0, 14.0), 'L': (60.0, 40.0)}, hand_shape={'R': 'relax', 'L': 'fist'}, expr='happy')),
                 (tK + 0.9, dict(arm_fk={'R': (-6.0, 14.0), 'L': (45.0, 55.0)}, hand_shape={'R': 'relax', 'L': 'open'})), (3.10, dict())])


def j16_XW(tl):
    return XWK(min(tl, tK))


def j16_cam(tl):                                                   # push-in lento na criança e no Jim
    k = ease(tl / 3.1)
    return dict(pos=[-0.15, 1.15, 2.6 - 0.55 * k], look=[-0.15, 1.00, -1.5], fov=46.0)


def j16_over(im, tq, tf, shot, qd):
    t = tq + T0p
    im = B.vidro(im, shot, qd['f'], -0.62, 0.62, 0.88, 2.30, -1.30, t, qd=qd)
    d = ImageDraw.Draw(im, 'RGBA')
    tc = tK + 0.85
    if tq >= tc - 0.3:
        sx, sy = shot.proj(qd['f'], 0.0, 0.58, -1.55)
        k = min(1.0, (tq - (tc - 0.3)) / 0.3)
        if k < 1.0:
            B.moeda(d, sx - 40 * (1 - k), sy - 80 * (1 - k), 18, brilho=0.4)
        else:
            B.plim(im, sx + 100, sy - 120, tq - tc)
    qd['ov_txt'] = []
    return im


SH['j16'] = PGN.Shot('j16', 2, T0p, T1p, j16_cam, main=None, pigs=[B.cao('jim', j01_jim, vivo=False)],
                     actors=[dict(name='menino2', style='menino2', XW=j16_XW, ZW=-0.80, fk=K16, feet=dict(R=(500.0, G), L=(585.0, G)), seed=16,
                                  extra=lambda tl, e: (EXK(tl, e) if tl < tK else {}))], overlay=j16_over)
SH['j16'].luz = LZ.HOJE


# ====================================================================== j17 "ELE TÁ LÁ ATÉ HOJE. AINDA ARRECADANDO. CÊ DEIXARIA UMA MOEDA?" (64,10-67,90) -> loop pro j01
T0q, T1q = 64.10, 67.90
tW = W('moeda', 1) - T0q
tL17 = W('lá') - T0q
tA17 = W('arrecadando') - T0q
tCe = W('cê') - T0q
K17 = AT.filled([(0.0, B.elad_base(th=30.0, hth=14.0, expr='happy', lean=-3.0, arm_fk={'R': (-4.0, 12.0), 'L': (4.0, 12.0)})),
                 (tL17 - 0.15, dict(arm_fk={'R': (-4.0, 12.0), 'L': (45.0, 70.0)}, hand_shape={'R': 'lado', 'L': 'point'})),         # antecipação
                 (tL17, dict(arm_fk={'R': (-4.0, 12.0), 'L': (65.0, 40.0)}, look=(0.7, 0.1), head_dy=6.0, htilt=-5.0)),              # "LÁ": aponta a vitrine
                 (tL17 + 0.25, dict(head_dy=-2.0)),
                 (tA17, dict(head_dy=6.0, brow_up=0.5, squash=0.97)), (tA17 + 0.2, dict(head_dy=-3.0, squash=1.02)),                  # "arrecadando": balança a cabeça
                 (tCe - 0.12, dict(arm_fk={'R': (-60.0, 70.0), 'L': (60.0, 70.0)}, hand_shape={'R': 'open', 'L': 'open'}, look=(0.0, 0.0), expr='happy')),
                 (tCe + 0.05, dict(arm_fk={'R': (-80.0, 40.0), 'L': (80.0, 40.0)}, brow_up=0.8, shrug=10.0, head_dy=-6.0)),          # mãos abertas: "cê deixaria?"
                 (tCe + 0.6, dict(shrug=0.0, head_dy=4.0)),
                 (tW + 0.15, dict(expr='smug', blink=0.0, htilt=-8.0, arm_fk={'R': (-60.0, 70.0), 'L': (4.0, 12.0)}, hand_shape={'R': 'point', 'L': 'lado'})),   # pisca e aponta pra câmera
                 (3.80, dict(htilt=0.0))])


def j17_cam(tl):                                                   # termina no MESMO enquadramento do começo do j01 (loop)
    k = ease(tl / 3.8)
    c0 = dict(pos=[-0.68 + 0.05 * k, 1.12, 2.20 - 0.15 * k], look=[-0.58, 1.02, -1.4], fov=46.0)
    c1 = _g01(0.0)
    kk = CO.ease_out(max(0.0, (tl - 3.0) / 0.8))
    return dict(pos=[lin(c0['pos'][i], c1['pos'][i], kk) for i in range(3)], look=[lin(c0['look'][i], c1['look'][i], kk) for i in range(3)], fov=lin(44.0, c1['fov'], kk))


def j17_over(im, tq, tf, shot, qd):
    t = tq + T0q
    im = B.vidro(im, shot, qd['f'], -0.62, 0.62, 0.88, 2.30, -1.30, t, qd=qd)
    if 2.2 <= tq < 2.2 + 6 / 24:                                     # no reflexo do vidro, por 6 quadros, o Jim parece abanar o rabo
        bx = B.pig_box(qd, 'jim')
        if bx:
            d = ImageDraw.Draw(im, 'RGBA')
            x0, y0, x1, y1 = bx
            ph = math.sin((tq - 2.2) * 40)
            cx, cy = x0 + 0.15 * (x1 - x0), y1 - 0.25 * (y1 - y0)
            d.arc((cx - 60 + 20 * ph, cy - 80, cx + 20 + 20 * ph, cy + 20), 200, 330, fill=(255, 255, 255, 140), width=8)
    if tq >= tW + 0.2 and tq < tW + 0.8:
        PGN.comic(im, 'AU!', 760, 420, 60, tq - tW - 0.2)
    qd['ov_txt'] = []
    return im


SH['j17'] = PGN.Shot('j17', 2, T0q, T1q, j17_cam, main='elad', pigs=[B.cao('jim', j01_jim, vivo=False)],
                     actors=[dict(name='elad', style='elad', XW=-0.92, ZW=-0.95, fk=K17, on=lambda tl: tl < 3.0, feet=dict(R=(480.0, G), L=(590.0, G)), seed=17, talk=True)], overlay=j17_over)
SH['j17'].luz = LZ.HOJE


ORDEM = ['j01', 'j02', 'j03', 'j04', 'j05', 'j06', 'j07', 'j08', 'j09', 'j10', 'j11', 'j11b', 'j12', 'j12b', 'j13', 'j14', 'j15', 'j16', 'j17']
INICIO = {k: SH[k].t0 for k in ORDEM}
