"""PLANO 8 (38,2-50,0 s).
8a MAPA (38,2-43,8): a ilha dividida ao meio, as duas bandeiras fincadas (STRAIGHT-AHEAD: a linha de divisão é riscada desenho a desenho, 38,4 s);
   calendário vira de 1860 a 1872 com EASE IN/OUT (devagar-rápido-devagar, 40,4-42,0 s); "1872" chega com SQUASH/STRETCH (42,02 s).
8b SALA DO KAISER (43,8-50,0): a câmera desce do quadro da águia até o Kaiser (EASE IN/OUT, ENCENAÇÃO); peito estufado no "imperador" (45,2 s);
   DESENHO SÓLIDO: vira de 3/4 para 3/4 passando pela frente (47,3-47,7 s); ANTECIPAÇÃO (punho no alto, 47,9 s) -> ARCO por cima + SMEAR ->
   bate o punho na palma no "é dos" (48,7 s, TUM!); FOLLOW-THROUGH: o capacete pula e assenta; carimbo "EUA" (49,26 s)."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
import plano_gen as PGN
import plano2 as P2
import atua as AT
import comp_teste as CT
import render_rapido as RR

ease = PGN.ease
T0A, T1A = 38.2, 43.8


def lp(a, b, k): return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def cal_year(t):
    if t < 40.40: return 1860, 0.0
    u = min(1.0, (t - 40.40) / (42.02 - 40.40))
    v = 12 * ease(u)
    return 1860 + int(v), v - int(v)


MB8 = None


def map8(t):
    global MB8
    if MB8 is None: MB8 = P2.map_base(labels=False)     # sem texto que a câmera cortaria na borda
    MB = MB8
    zc = 1.55 + 0.10 * ease((t - T0A) / 5.0)
    cx, cy = 700, 1330
    cw, ch = 1080 / zc, 1920 / zc
    im = MB.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((1080, 1920), Image.BICUBIC).convert('RGBA')
    m2s = lambda p: ((p[0] - (cx - cw / 2)) * zc, (p[1] - (cy - ch / 2)) * zc)
    d = ImageDraw.Draw(im)
    # linha de divisão riscada desenho a desenho (straight-ahead)
    k = min(1.0, max(0.0, (t - 38.38) / 0.6))
    a, b = m2s((700, 1150)), m2s((700, 1510))
    n = int(18 * k)
    for i in range(n):
        p0 = lp(a, b, i / 18); p1 = lp(a, b, (i + 0.6) / 18)
        d.line([(p0[0] + 4 * math.sin(i * 1.7), p0[1]), (p1[0] + 4 * math.sin(i * 1.7 + 1), p1[1])], fill=(150, 30, 30), width=12)
    # bandeiras fincadas: cada uma na sua metade, tremulando (ação secundária: se inclinam uma contra a outra)
    for kind, pos, sg in (('uk', (630, 1420), -1), ('us', (770, 1420), 1)):
        F = P2.flag(kind, t + (0.5 if kind == 'uk' else 0), 200)
        if kind == 'uk': F = F.transpose(Image.FLIP_LEFT_RIGHT)
        tilt = sg * (6 + 4 * math.sin(t * 3.1 + sg))
        F = F.resize((int(F.width * 1.05), int(F.height * 1.05)))
        piv = (int(15 * F.width / 230.0), F.height)
        if kind == 'uk': piv = (F.width - piv[0], piv[1])
        side = 2 * max(F.width, F.height) + 4
        Sq = Image.new('RGBA', (side, side), (0, 0, 0, 0)); Sq.paste(F, (side // 2 - piv[0], side // 2 - piv[1]), F)
        Fr = Sq.rotate(tilt, resample=Image.BICUBIC)
        bx, by = m2s(pos)
        im.paste(Fr, (int(bx - side / 2), int(by - side / 2)), Fr)
    im = im.convert('RGB')
    PGN.label(im, 'DIVIDIRAM A ILHA', 540, 250, 58, int(max(0, t - 38.38) / 0.04), fill=(170, 30, 40))
    # calendário de parede (ease in/out na virada)
    y, ph = cal_year(t)
    cx_, cy_ = 540, 1560
    land = int(round((t - 42.02) * 12))
    sx, sy = 1.0, 1.0
    if t >= 42.02:
        sx, sy = {0: (1.18, 0.80), 1: (0.92, 1.12), 2: (1.04, 0.97)}.get(land, (1.0, 1.0))   # SQUASH/STRETCH ao chegar no 1872
    W, Hc = 360 * sx, 300 * sy
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    dl.rounded_rectangle((cx_ - W / 2 + 10, cy_ - Hc / 2 + 12, cx_ + W / 2 + 10, cy_ + Hc / 2 + 12), 18, fill=(0, 0, 0, 70))
    dl.rounded_rectangle((cx_ - W / 2, cy_ - Hc / 2, cx_ + W / 2, cy_ + Hc / 2), 18, fill=(250, 246, 236, 255), outline=(40, 30, 25, 255), width=8)
    dl.rectangle((cx_ - W / 2 + 4, cy_ - Hc / 2 + 4, cx_ + W / 2 - 4, cy_ - Hc / 2 + 70 * sy), fill=(190, 35, 35, 255))
    for rx in (-100, 0, 100):
        dl.ellipse((cx_ + rx * sx - 12, cy_ - Hc / 2 - 16, cx_ + rx * sx + 12, cy_ - Hc / 2 + 8), fill=(120, 120, 128, 255), outline=(40, 30, 25, 255), width=4)
    dl.text((cx_, cy_ + 30 * sy), str(y), font=PGN.font(int(130 * min(sx, sy) if t >= 42.02 else 130)), fill=(40, 30, 25, 255), anchor='mm')
    if 0.0 < ph < 0.5 and t < 42.02:                    # a folha de cima subindo (virada): só a ponta enrolando, o ano novo aparece
        hh = (Hc - 70) * 0.40 * (1 - 2 * ph)
        dl.polygon([(cx_ - W / 2 + 6, cy_ - Hc / 2 + 70), (cx_ + W / 2 - 6, cy_ - Hc / 2 + 70), (cx_ + W / 2 - 16, cy_ - Hc / 2 + 70 + hh), (cx_ - W / 2 + 16, cy_ - Hc / 2 + 70 + hh)],
                   fill=(236, 230, 214, 255), outline=(40, 30, 25, 255))
    im.paste(L, (0, 0), L)
    PGN.stamp_text(im, '10 ANOS', 540, 440, 100, t - 40.38, rot=-5)
    return im


def run8a():
    out = os.path.join(PGN.H, 'saida_plano8a'); os.makedirs(os.path.join(out, 'q'), exist_ok=True)
    PAP = CT.paper()
    enc = RR.Encoder(os.path.join(out, 'plano8a_mudo.mp4'))
    N = int(round((T1A - T0A) * 24)); bad = 0
    cache = {}
    for f in range(N):
        q = f - f % 2
        if q not in cache:
            cache = {q: map8(T0A + q / 24)}
        im = Image.fromarray(np.uint8(np.clip(np.asarray(cache[q], np.float32) * PAP, 0, 255)))
        im.save(os.path.join(out, 'q', '%04d.jpg' % f), quality=92); enc.write(im)
        bad += PGN.faixa_preta(np.asarray(im.convert('L')))
    enc.close()
    print({'nome': 'plano8a', 'borda_preta': bad})


# ---------------- 8b + 9: sala do Kaiser ----------------
T0B, T1B = 43.8, 50.0
XK, ZK = 0.85, 0.7
FEET = {'R': (540.0 - 60.0, PGN.G), 'L': (540.0 + 52.0, PGN.G)}
BEHIND = {'R': (-18.0, -25.0), 'L': (18.0, 25.0)}
PALM = (15.0, 85.0)
B = dict(th=-25.0, hth=-25.0, x=540.0, lean=-3.0, squash=1.0, head_dy=0.0, htilt=-4.0, hip_tilt=0.0, sh_tilt=0.0, brow_up=0.0, expr='smug', mouth='M',
         look=(-0.3, -0.1), arm_fk=dict(BEHIND), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'fist', 'L': 'fist'}, cap_dy=0.0, shrug=0.0)
KEYS = [
    (0 / 12, dict(B)),                                                                                     # de costas para nós, olhando o quadro
    (8 / 12, dict(hth=-5.0, look=(0.3, 0.0))),                                                             # "um juiz": olha para a câmera
    (10 / 12, dict(hth=-8.0)),
    (15 / 12, dict(squash=0.96, head_dy=6.0)),                                                              # ANTECIPAÇÃO
    (17 / 12, dict(squash=1.07, head_dy=-8.0, lean=-7.0, htilt=-8.0, sh_up={'R': (0.0, 10.0), 'L': (0.0, 10.0)}, brow_up=0.2)),   # "IMPERADOR": estufa o peito
    (18 / 12, dict(squash=1.09)),                                                                           # passa do ponto
    (19 / 12, dict(squash=1.05, lean=-6.0)),                                                                # assenta
    (42 / 12, dict(squash=1.04, lean=-5.0, hth=-10.0)),
    (44 / 12, dict(th=0.0, hth=5.0, squash=0.97, lean=0.0, head_dy=4.0, look=(0.0, 0.0), arm_fk={'R': (-8.0, -10.0), 'L': (8.0, 10.0)})),   # vira: passa pela frente
    (46 / 12, dict(th=25.0, hth=25.0, squash=1.0, htilt=0.0, arm_fk={'R': (5.0, 10.0), 'L': PALM}, hand_shape={'R': 'fist', 'L': 'open'}, expr='angry', brow_up=-0.3)),
    (47 / 12, dict(th=28.0, hth=28.0)),                                                                    # passa do ponto
    (48 / 12, dict(th=25.0, hth=25.0)),                                                                    # assenta
    (49 / 12, dict(arm_fk={'R': (-68.0, 54.0), 'L': PALM}, squash=0.97, head_dy=5.0)),
    (50 / 12, dict(arm_fk={'R': (-110.0, 44.0), 'L': PALM}, squash=0.95, head_dy=8.0)),                        # breakdown: o cotovelo sobe primeiro
    (51 / 12, dict(arm_fk={'R': (-150.0, 30.0), 'L': PALM}, squash=0.94, head_dy=10.0, lean=-4.0, sh_up={'R': (0.0, 14.0), 'L': (0.0, 0.0)},
                   look=(0.2, -0.3))),                                                                     # ANTECIPAÇÃO: punho lá no alto
    (56 / 12, dict(arm_fk={'R': (-155.0, 32.0), 'L': PALM}, squash=0.93, head_dy=12.0)),                     # segura
    (57 / 12, dict(arm_fk={'R': (-190.0, 24.0), 'L': PALM}, squash=1.0, head_dy=0.0)),                       # ARCO por cima
    (58 / 12, dict(arm_fk={'R': (-245.0, 24.0), 'L': PALM}, squash=1.04)),                                   # o desenho mais rápido (SMEAR)
    (59 / 12, dict(arm_fk={'R': (-300.0, 26.0), 'L': (18.0, 82.0)}, squash=0.90, head_dy=14.0, lean=4.0, cap_dy=-46.0, mouth='BIG', brow_up=-0.5)),   # TUM!
    (60 / 12, dict(squash=0.95, cap_dy=-60.0, head_dy=8.0)),                                                # o corpo parou, o capacete continua (FOLLOW-THROUGH)
    (61 / 12, dict(squash=1.02, cap_dy=-14.0, head_dy=2.0, mouth='M')),
    (62 / 12, dict(squash=1.0, cap_dy=0.0)),                                                               # assenta
    (64 / 12, dict(expr='smug', brow_up=0.1, lean=-3.0, htilt=-5.0, look=(0.0, 0.0))),                       # "Estados Unidos": satisfeito
    (74 / 12, dict(htilt=-6.0, squash=1.01)),
]
FK = AT.filled(KEYS)


def extra(tl, e):
    i = int(round(tl * 12))
    if i == 58: return dict(smear_k=True)
    if 51 <= i < 56:                                     # treme segurando o punho (tensão)
        a = 2.0 * (1 if i % 2 else -1)
        return dict(arm_fk={'R': (-150.0 + a, 30.0), 'L': PALM})
    return {}


def cam(tl):
    k = ease((tl - 0.1) / 1.2)
    a = dict(pos=[0.35, 4.3, 3.2], look=[0.35, 4.45, -4.95])
    b = dict(pos=[XK - 0.05, 1.30, ZK + 3.9], look=[XK - 0.05, 0.93, ZK])
    return dict(pos=[a['pos'][j] + (b['pos'][j] - a['pos'][j]) * k for j in range(3)], look=[a['look'][j] + (b['look'][j] - a['look'][j]) * k for j in range(3)])


def overlay(im, tq, tf, shot, qd):
    t = tq + T0B
    if t >= 44.50:
        PGN.label(im, 'O JUIZ:', 540, 230, 52, int((t - 44.50) / 0.05))
    if t >= 46.36:
        PGN.label(im, 'GUILHERME I · IMPERADOR ALEMÃO', 540, 320, 40, int((t - 46.36) / 0.03), fill=(170, 30, 40))
    a = qd['actors'].get('kaiser')
    if a and 48.72 <= t < 49.3:
        hx, hy = shot.to_screen(qd['f'], dict(XW=a['XW'], ZW=a['ZW']), a['lim']['L']['hand'])
        PGN.comic(im, 'TUM!', int(min(hx + 90, 870)), int(hy - 170), 90, t - 48.72)
    if t >= 49.26:
        k = t - 49.26
        F = P2.flag('us', t, 220)
        sc = 1.0 + 0.5 * max(0.0, 1 - k / 0.12) - 0.08 * math.sin(min(1, k / 0.25) * math.pi)
        F = F.resize((int(F.width * sc), int(F.height * sc)))
        im.paste(F, (int(250 - F.width / 2), int(1250 - F.height / 2)), F)
        PGN.stamp_text(im, 'EUA', 260, 1560, 120, k, color=(30, 60, 140), rot=-6)
    return im


SHOTB = PGN.Shot('plano8b', 3, T0B, T1B, cam, main='kaiser', main_t0=1.4,
                 actors=[dict(name='kaiser', style='kaiser', XW=XK, ZW=ZK, fk=FK, feet=FEET, seed=9, extra=extra)], overlay=overlay)

if __name__ == '__main__':
    import sys
    if 'a' in sys.argv[1:] or len(sys.argv) == 1: run8a()
    if 'b' in sys.argv[1:] or len(sys.argv) == 1: SHOTB.run()
