"""GUERRA DO PORCO, plano 2 (3,5-9,5 s da narração).
A (3,50-6,26): MIRANTE. Elad em 3/4 no morro, olha a ilha do outro lado da água com a mão na testa (pala) e aponta;
   no "1859" vira a cabeça para a câmera, sobrancelhas sobem. Carimbo "ILHA DE SAN JUAN · 1859".
B (6,26-9,50): MAPA. Pergaminho desenhado: Ilha de Vancouver (britânicos), continente (EUA ao sul), San Juan no meio.
   Bandeira dos EUA pula no "Estados Unidos", a britânica no "Inglaterra"; no "diziam" se encaram; "essa ilha é MINHA": empurra-empurra."""
import sys, os, json, math, subprocess
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style
import corpo_v3, cabelo_v3, perfil_v3
import cabeca_antiga, corpo_v5
import comp_teste as CT
import sif, personagem as PG, animacao as A, render_rapido as RR
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import plano1 as P1                     # sincronia de boca (palavras + volume) já aprovada

FPS = 24
NOME = 'plano2'
T0 = 3.5                                # início do plano na narração
T_MAP = 6.26 - T0                       # corte para o mapa
T_END = 9.5 - T0
N = int(round(T_END * FPS))
NA = int(round(T_MAP * FPS))            # quadros da parte A
OUT = os.path.join(H, 'saida_' + NOME); os.makedirs(OUT, exist_ok=True)
V2D = os.path.join(H, '..', 'v2d')
G = CT.G
ZW, XW = 2.0, -0.22
H_W = 1.8
FT = P1.FT
ease, lerp, lp = P1.ease, P1.lerp, P1.lp


def cams():
    out = []
    for f in range(NA):
        k2 = 1 - (1 - min(1, f / (1.0 * FPS))) ** 3
        pos = [0.10 + 0.35 * (1 - k2), 1.15 + 0.20 * (1 - k2), ZW + 3.55 + 0.9 * (1 - k2)]
        look = [0.10, 0.90, ZW]                                   # rosto no terço de cima, pés no quadro
        out.append(dict(pos=pos, look=look))
    return out


def bg_render():
    sh = os.path.join(OUT, 'shot.json')
    json.dump(dict(scene=5, cams=cams()), open(sh, 'w'))
    bgd = os.path.join(OUT, 'bg')
    if not os.path.exists(os.path.join(bgd, 'cam.json')):
        subprocess.run(['node', 'rec_shot.js', 'porco_cen.html', sh, bgd], cwd=V2D, check=True, timeout=1500)
    return json.load(open(os.path.join(bgd, 'cam.json'))), bgd


CAM, BGD = bg_render()


def M_of(f): return np.array(CAM[f]['pv']).reshape(4, 4).T


def proj(f, X, Y, Z=ZW):
    v = M_of(f) @ np.array([X, Y, Z, 1.0])
    return ((v[0] / v[3] + 1) / 2 * 1080, (1 - v[1] / v[3]) / 2 * 1920)


PPM = P1.PPM


def k2w(xk, yk): return XW + (xk - 540.0) / PPM, (G - yk) / PPM


def placement(f):
    al = proj(f, *k2w(540.0, G))
    up = proj(f, *k2w(540.0, G - 400.0))
    return al, math.hypot(up[0] - al[0], up[1] - al[1]) / 400.0


def to_screen(f, p):
    al, z = placement(f)
    return (al[0] + z * (p[0] - 540.0), al[1] + z * (p[1] - G))


HREST = CT.HREST
FEET = {'R': (540.0 - 58.0, G), 'L': (540.0 + 52.0, G)}
ANT = (500.0, 1350.0)         # antecipação: mão fechada junta no peito, tronco recua          # mão na testa (pala), do lado da frente do rosto
POINT = (735.0, 1185.0)         # aponta para a ilha: cotovelo abaixo do ombro, antebraço sobe em arco


import atua as AT
FEET = {'R': (540.0 - 72.0, G), 'L': (540.0 + 66.0, G)}       # base mais aberta: pernas sem joelho para dentro
# braço L (do lado da ilha, na tela à direita): positivo = para fora; R (perto da câmera): negativo = para fora
B2 = dict(th=52.0, hth=40.0, x=540.0, lean=2.0, hip_tilt=0.0, sh_tilt=0.0, head_dy=4.0, htilt=-2.0, squash=1.0, brow_up=0.0, curl_lag=0.0,
          look=(0.55, -0.05), arm_fk={'R': (-4.0, 12.0), 'L': (4.0, 12.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)},
          hand_shape={'R': 'lado', 'L': 'lado'}, expr='neutral', xf=dict(sy_top=1.0, sy_bot=1.0, sx=1.0))
APONTA = {'R': (-62.0, 84.0), 'L': (100.0, 14.0)}
KEYS2 = [
    (0 / 12, dict(B2)),
    (2 / 12, dict(arm_fk={'R': (-40.0, 70.0), 'L': (-22.0, 34.0)}, lean=-3.0, x=535.0, squash=0.96, head_dy=10.0,
                  hand_shape={'R': 'fist', 'L': 'fist'}, brow_up=0.08)),                     # ANTECIPAÇÃO: o braço de apontar recua, o corpo enrola
    (5 / 12, dict(arm_fk={'R': (-50.0, 80.0), 'L': (-24.0, 36.0)}, squash=0.955, head_dy=11.0)),   # segura 6 quadros ("ilha de")
    (6 / 12, dict(arm_fk=dict(APONTA, L=(106.0, 18.0)), lean=9.0, x=549.0, hip_tilt=-5.0, sh_tilt=8.0, sh_up={'R': (0.0, 0.0), 'L': (6.0, 12.0)},
                  squash=1.04, head_dy=0.0, htilt=-5.0, hand_shape={'R': 'fist', 'L': 'point'}, brow_up=0.20)),   # "JUAN": aponta a ilha (silhueta limpa no céu)
    (7 / 12, dict(arm_fk=dict(APONTA, L=(97.0, 12.0)), lean=8.0, squash=1.0, curl_lag=0.4)),          # passa do ponto e volta
    (8 / 12, dict(arm_fk=dict(APONTA, L=(101.0, 15.0)), squash=1.02, curl_lag=-0.2)),
    (9 / 12, dict(arm_fk=dict(APONTA), squash=1.01, curl_lag=0.0)),                                # assenta
    (11 / 12, dict(arm_fk=dict(APONTA, L=(99.0, 14.0)), look=(-0.10, 0.0))),                       # "1859": o OLHO vai primeiro para a câmera...
    (14 / 12, dict(hth=8.0, htilt=4.0, brow_up=0.32, head_dy=-4.0, look=(0.0, 0.0), squash=1.03, curl_lag=0.45)),   # ...a cabeça vem depois
    (15 / 12, dict(hth=12.0, curl_lag=-0.25, squash=1.0)),                                          # passa do ponto
    (16 / 12, dict(hth=10.0, curl_lag=0.0)),                                                        # assenta
    (26 / 12, dict(arm_fk=dict(APONTA, L=(95.0, 12.0)), lean=7.0, brow_up=0.26)),                  # segura viva
    (33 / 12, dict(arm_fk=dict(APONTA, L=(97.0, 13.0)), lean=7.5)),
]
FK2 = AT.filled(KEYS2)
KEYSHEET = [(0, 'olha a ilha', 'POSE A POSE: key 1'), (2, 'braco recua, corpo enrola', 'ANTECIPACAO 3,67 s'),
            (5, 'segura 6 quadros', 'TIMING'), (6, '"JUAN": aponta a ilha', 'ENCENACAO 4,00 s'),
            (7, 'passa do ponto', 'FOLLOW-THROUGH'), (11, 'o olho vai antes', 'OVERLAP 4,42 s'),
            (14, '"1859": a cabeca chega depois', 'EASE IN/OUT 4,67 s'), (16, 'assenta, carimbo bate', 'ACAO SECUNDARIA 4,83 s')]
ARMSTRIP = (0, 16)
ARMKEY = 'L'
SHEET_W = 2.3


def drawing(tl):
    """tl = tempo local do plano (0 = 3,50 s da narração). Pose a pose (KEYS2)."""
    t = tl + T0
    i12 = int(round(tl * 12))
    e = AT.pose(FK2, tl)
    e['feet'] = FEET
    if 2.30 <= tl < 2.40: e['blink'] = 1.0
    e['mouth'] = P1.mouth_at(t)
    if e['mouth'] in ('A', 'O', 'BIG'):
        e['jaw'] = min(0.55, 0.15 + 2.5 * P1.rms(t))
    lx, ly = e['look']
    e['look'] = (lx + 0.05 * math.sin(i12 * 1.9), ly + 0.03 * math.cos(i12 * 2.7))
    e['brow_up'] = e.get('brow_up', 0.0) + 0.04 * math.sin(i12 * 1.3)
    return 'a_%s_%03d' % (e['mouth'] or 'x', i12), CT.take_pose(0, e)


# ---------- render dos desenhos (parte A) ----------
def main():
    rr = RR.Renderer(os.path.join(H, 'cache_' + NOME), os.path.join(H, 'synfig_tmp'))
    Q = []
    for f in range(NA):
        q = f - f % 2
        nm, P = drawing(q / FPS)
        P['style'] = 'elad'
        al, z = placement(f)
        lay, lim = PG.draw(dict(P), 800 + q // 2)
        png = rr.render(CT.place(lay, al, z), nome='%s_%03d' % (NOME, f))
        Q.append(dict(f=f, q=q, des=nm, png=png, head=lim['head'], feet=P['feet'], mouth=P.get('mouth')))
    print(rr.finish())
    return Q


# ---------- carimbo (parte A) ----------
def stamp(im, tl):
    d = ImageDraw.Draw(im)
    txt = 'ILHA DE SAN JUAN'
    f1 = ImageFont.truetype(FT, 54)
    n = int(max(0, (tl + T0 - 3.54)) / 0.045)                  # letra por letra no "ilha de San Juan"
    if n > 0:
        s = txt[:min(len(txt), n)]
        w = d.textlength(txt, font=f1)
        x0, y0 = 1080 - 56 - w, 250                            # alinhado à direita, inteiro dentro do quadro
        d.rounded_rectangle((x0 - 24, y0 - 14, x0 + w + 24, y0 + 76), 14, fill=(250, 244, 226), outline=(40, 30, 25), width=6)
        d.text((x0, y0), s, font=f1, fill=(40, 30, 25))
    k = tl + T0 - 4.50                                         # "1859": carimbo vermelho bate
    if k > 0:
        sc = 1.0 + 0.7 * max(0.0, 1 - k / 0.12) ** 2 - 0.06 * math.sin(min(1, max(0, k - 0.12) / 0.2) * math.pi)
        L = Image.new('RGBA', (520, 260), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        f2 = ImageFont.truetype(FT, 150)
        dl.rounded_rectangle((14, 14, 506, 246), 26, outline=(196, 40, 40, 235), width=14)
        dl.text((260, 132), '1859', font=f2, fill=(196, 40, 40, 235), anchor='mm')
        L = L.rotate(-7, expand=True, resample=Image.BICUBIC)
        L = L.resize((int(L.width * sc * 0.82), int(L.height * sc * 0.82)), Image.BICUBIC)
        a = np.asarray(L).copy(); rng = np.random.default_rng(5)          # tinta falhada de carimbo
        a[..., 3] = (a[..., 3] * (rng.random(a.shape[:2]) > 0.10)).astype(np.uint8)
        L = Image.fromarray(a)
        im.paste(L, (int(800 - L.width / 2), int(438 - L.height / 2)), L)       # acima do dedo que aponta
    return im


# ---------- mapa (parte B) ----------
INK = (78, 52, 32)
LAND = (226, 205, 158)
WATER = (172, 196, 186)


def blob(cx, cy, rx, ry, seed, n=90, rot=0.0, amp=0.10):
    rng = np.random.default_rng(seed); ph = rng.random(4) * 6.28
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + amp * (math.sin(3 * a + ph[0]) * 0.6 + math.sin(7 * a + ph[1]) * 0.3 + math.sin(13 * a + ph[2]) * 0.15)
        x, y = rx * r * math.cos(a), ry * r * math.sin(a)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return pts


def map_base(labels=True):
    W, Hh = 1400, 2400                                         # maior que a tela: a câmera do mapa aproxima
    im = Image.new('RGB', (W, Hh), WATER); d = ImageDraw.Draw(im)
    for i in range(60):                                        # linhas de água de mapa antigo
        y = 40 + i * 40
        d.line([(x, y + 6 * math.sin(x * 0.02 + i)) for x in range(0, W, 20)], fill=(150, 178, 170), width=2)
    van = blob(250, 900, 330, 1000, 11, rot=0.45, amp=0.08)     # Ilha de Vancouver (britânica), a oeste
    main_ = [(905 + 40 * math.sin(y * 0.01) + 30 * math.sin(y * 0.031), y) for y in range(0, Hh + 20, 20)] + [(W, Hh), (W, 0)]   # continente a leste
    sj = blob(700, 1330, 128, 165, 21, rot=0.3, amp=0.12)       # San Juan no meio
    for poly in (van, main_, sj):
        d.polygon(poly, fill=LAND)
        d.line(poly + [poly[0]], fill=INK, width=7, joint='curve')
    for x in range(925, W, 40):                               # fronteira no paralelo 49 (continente) e a linha que ninguém sabia onde passava
        d.line([(x, 980), (x + 22, 980)], fill=(150, 40, 40), width=6)
    fl = ImageFont.truetype(FT, 46); fs = ImageFont.truetype(FT, 38)
    if labels:
        d.text((430, 700), 'BRITÂNICOS', font=fl, fill=INK, anchor='mm')
        d.text((430, 752), '(Ilha de Vancouver)', font=ImageFont.truetype(FT, 30), fill=INK, anchor='mm')
        d.text((1040, 1720), 'EUA', font=ImageFont.truetype(FT, 80), fill=INK, anchor='mm')
    d.text((700, 1565), 'SAN JUAN', font=fl, fill=(150, 30, 30), anchor='mm')
    cx, cy = -999, -999                                        # (sem rosa dos ventos: atrapalhava o EUA)
    d.polygon([(cx, cy - 90), (cx + 18, cy), (cx, cy + 90), (cx - 18, cy)], fill=INK)
    d.polygon([(cx - 90, cy), (cx, cy - 18), (cx + 90, cy), (cx, cy + 18)], fill=(150, 120, 90))
    d.text((cx, cy - 120), 'N', font=fl, fill=INK, anchor='mm')
    a = np.asarray(im, np.float32)                             # bordas queimadas do pergaminho
    yy, xx = np.mgrid[0:Hh, 0:W]
    e = np.minimum.reduce([xx, W - xx, yy, Hh - yy]).astype(np.float32)
    burn = 1 - 0.45 * np.clip(1 - e / 160, 0, 1) ** 2
    return Image.fromarray(np.uint8(a * burn[..., None]))


def flag(kind, wave_t, size=200):
    w, h = size, int(size * 0.62)
    F = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(F)
    if kind == 'us':
        for i in range(13):
            d.rectangle((0, i * h / 13, w, (i + 1) * h / 13), fill=(190, 30, 45) if i % 2 == 0 else (250, 246, 236))
        d.rectangle((0, 0, w * 0.42, h * 7 / 13), fill=(40, 50, 110))
        for j in range(4):
            for i in range(5):
                x, y = 8 + i * w * 0.42 / 5.4, 6 + j * h * 7 / 13 / 4.3
                d.ellipse((x, y, x + 6, y + 6), fill=(250, 246, 236))
    else:
        d.rectangle((0, 0, w, h), fill=(30, 50, 120))
        for a, b in (((0, 0), (w, h)), ((0, h), (w, 0))):
            d.line([a, b], fill=(250, 246, 236), width=int(h * 0.22)); d.line([a, b], fill=(200, 30, 40), width=int(h * 0.08))
        d.rectangle((w / 2 - h * 0.16, 0, w / 2 + h * 0.16, h), fill=(250, 246, 236)); d.rectangle((0, h / 2 - h * 0.16, w, h / 2 + h * 0.16), fill=(250, 246, 236))
        d.rectangle((w / 2 - h * 0.09, 0, w / 2 + h * 0.09, h), fill=(200, 30, 40)); d.rectangle((0, h / 2 - h * 0.09, w, h / 2 + h * 0.09), fill=(200, 30, 40))
    a = np.asarray(F); out = np.zeros((h + 30, w, 4), np.uint8)    # tremula: cada coluna sobe e desce
    for x in range(w):
        dy = int(10 + 9 * math.sin(x * 0.045 - wave_t * 9) * x / w)
        out[dy:dy + h, x] = a[:, x]
    F = Image.fromarray(out); d = ImageDraw.Draw(F)
    al = np.asarray(F)[..., 3] > 0                            # contorno de tinta
    edge = Image.fromarray(np.uint8(al * 255)).filter(ImageFilter.MaxFilter(7))
    P = Image.new('RGBA', (w + 30, h + 330), (0, 0, 0, 0)); dp = ImageDraw.Draw(P)
    ink = Image.new('RGBA', F.size, INK + (255,)); P.paste(ink, (20, 4), edge)
    P.paste(F, (20, 4), F)
    dp.rounded_rectangle((8, 0, 22, h + 320), 6, fill=(110, 75, 45), outline=INK, width=4)     # mastro
    dp.ellipse((4, -8, 26, 14), fill=(220, 180, 60), outline=INK, width=3)
    return P                                                    # ponto de apoio: base do mastro (15, h+320)


MAPB = None


def map_frame(tm):
    """tm = tempo desde o corte (0 = 6,26 s)."""
    global MAPB
    if MAPB is None: MAPB = map_base()
    t = tm + 6.26
    zc = 1.0 + 0.18 * ease(tm / 3.2)                           # aproxima devagar da ilha
    shake = 0.0
    if t > 8.92: shake = 10 * math.exp(-(t - 8.92) * 8) * math.sin((t - 8.92) * 70)
    cx, cy = 700 + shake, 1240 + 0.5 * shake
    cw, ch = 1080 / zc, 1920 / zc
    im = MAPB.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((1080, 1920), Image.BICUBIC).convert('RGBA')
    def m2s(p): return ((p[0] - (cx - cw / 2)) * zc, (p[1] - (cy - ch / 2)) * zc)
    d = ImageDraw.Draw(im)
    rr_ = 190 + 8 * math.sin(t * 9)                            # círculo vermelho em volta de San Juan
    sx, sy = m2s((700, 1330))
    for a in range(0, 360, 14):
        a0, a1 = math.radians(a), math.radians(a + 8)
        d.line([(sx + rr_ * zc * math.cos(a0), sy + rr_ * zc * 1.15 * math.sin(a0)), (sx + rr_ * zc * math.cos(a1), sy + rr_ * zc * 1.15 * math.sin(a1))], fill=(190, 35, 35), width=7)
    # bandeiras: posição (mapa), escala do pulo e inclinação
    def fl_state(kind):
        t_in = 6.36 if kind == 'us' else 7.22
        home = (1040, 1540) if kind == 'us' else (360, 1290)
        isl = (765, 1400) if kind == 'us' else (635, 1400)
        sg = 1 if kind == 'us' else -1                        # inclinação para a ilha (PIL: + = anti-horário)
        if t < t_in: return None
        k = (t - t_in) / 0.25
        sc = (1.25 * ease(k * 1.6)) if k < 0.6 else (1.25 - 0.25 * ease((k - 0.6) / 0.4))
        pos, tilt = home, 0.0
        if t >= 7.58: tilt = 12 * sg * ease((t - 7.58) / 0.2)          # "diziam": se inclinam uma para a outra
        tj = 8.14 if kind == 'us' else 8.36                             # "essa ilha": cada uma pula para a ilha
        if t >= tj:
            kj = ease((t - tj) / 0.22)
            pos = lp(home, isl, kj); hop = 120 * math.sin(math.pi * min(1, (t - tj) / 0.22))
            pos = (pos[0], pos[1] - hop)
            if t > tj + 0.22:                                             # empurra-empurra
                ph = (t - 8.5) * 2 * math.pi * 3.2
                push = 22 * math.sin(ph + (0 if kind == 'us' else math.pi)) if 8.5 < t < 8.92 else 0.0
                pos = (pos[0] + sg * push, pos[1])
                tilt = sg * (13 + 6 * math.sin(ph))
            if t >= 8.92:                                                 # "MINHA": trombam, amassam e tremem
                kb = (t - 8.92)
                pos = (isl[0] - sg * 18 * math.exp(-kb * 6), isl[1])
                tilt = sg * (14 + 7 * math.exp(-kb * 5) * math.cos(kb * 30))
                sc = 1.0 + 0.15 * math.exp(-kb * 6)
        return pos, sc, tilt
    order = ['uk', 'us']
    for kind in order:
        st = fl_state(kind)
        if st is None: continue
        pos, sc, tilt = st
        F = flag(kind, t + (0.5 if kind == 'uk' else 0))
        if kind == 'uk': F = F.transpose(Image.FLIP_LEFT_RIGHT)      # a britânica tremula para a esquerda: as duas ficam de costas uma para a outra
        F = F.resize((max(1, int(F.width * sc * zc * 0.9)), max(1, int(F.height * sc * zc * 0.9))), Image.BICUBIC)
        piv = (int(15 * F.width / 230.0), F.height)              # base do mastro
        if kind == 'uk': piv = (F.width - piv[0], piv[1])
        side = 2 * max(F.width, F.height) + 4
        Sq = Image.new('RGBA', (side, side), (0, 0, 0, 0)); Sq.paste(F, (side // 2 - piv[0], side // 2 - piv[1]), F)
        Fr = Sq.rotate(tilt, resample=Image.BICUBIC)            # gira em volta da base do mastro, sem cortar
        bx, by = m2s(pos)
        im.paste(Fr, (int(bx - side / 2), int(by - side / 2)), Fr)
    if 8.92 <= t < 9.20:                                       # estrela de impacto no "MINHA"
        kb = (t - 8.92) / 0.28
        ix, iy = m2s((700, 1110)); R1 = 70 + 90 * kb
        pts = [(ix + (R1 if i % 2 == 0 else R1 * 0.45) * math.cos(i * math.pi / 8), iy + (R1 if i % 2 == 0 else R1 * 0.45) * math.sin(i * math.pi / 8)) for i in range(16)]
        d = ImageDraw.Draw(im)
        d.polygon(pts, fill=(255, 226, 90), outline=INK, width=6)
    k_in = ease(tm / 0.20)                                     # o mapa entra deslizando por cima do mirante
    return im.convert('RGB'), k_in


def compose(Q):
    PAP = CT.paper()
    enc = RR.Encoder(os.path.join(OUT, NOME + '_mudo.mp4'))
    os.makedirs(os.path.join(OUT, 'q'), exist_ok=True)
    last = None
    for f in range(N):
        tl = f / FPS
        if f < NA:
            qd = Q[f]
            bg = Image.open(os.path.join(BGD, '%04d.jpg' % f)).convert('RGB')
            ch = Image.open(qd['png']).convert('RGBA')
            bg.paste(ch, (0, 0), ch)
            bg = stamp(bg, tl)
            last = bg
        else:
            mp, k_in = map_frame(tl - T_MAP)
            if k_in < 1:                                       # chicote: o mapa empurra o mirante para a esquerda
                bg = Image.new('RGB', (1080, 1920))
                xo = int(1080 * (1 - k_in))
                bg.paste(last, (xo - 1080, 0)); bg.paste(mp, (xo, 0))
                ImageDraw.Draw(bg).line((xo, 0, xo, 1920), fill=INK, width=8)
            else:
                bg = mp
        im = Image.fromarray(np.uint8(np.clip(np.asarray(bg, np.float32) * PAP, 0, 255)))
        p = os.path.join(OUT, 'q', '%04d.jpg' % f); im.save(p, quality=92)
        if f < NA: Q[f]['jpg'] = p
        enc.write(im)
    enc.close()
    a0 = os.path.join(OUT, NOME + '_mudo.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a0, '-ss', str(T0), '-i', os.path.join(H, 'vo', 'narracao.wav'), '-t', str(T_END), '-af', 'apad',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', os.path.join(OUT, NOME + '.mp4')], check=True)
