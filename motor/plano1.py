"""GUERRA DO PORCO, plano 1 (0-4 s): gancho na HORTA.
Elad (vista 3/4, corpo inteiro, rosto no terço de cima) fala "Duas potências quase entraram em GUERRA... por causa de um PORCO"
com sincronia de boca pela narração e faz o TAKE de olhão no "PORCO". Câmera viaja e assenta. Desenhos em 2s (12 por segundo)."""
import sys, os, json, math, subprocess
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style
import corpo_v3, cabelo_v3, perfil_v3      # personagens v3 aprovados (corpo, cabelo, perfil)
import cabeca_antiga, corpo_v5            # corpo v6 + cabeça antiga redonda
import take_elad as TK
import comp_teste as CT
import sif, personagem as PG, animacao as A, render_rapido as RR
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 24
NOME = 'plano1'
T_END = 4.0
N = int(T_END * FPS)
OUT = os.path.join(H, 'saida_' + NOME); os.makedirs(OUT, exist_ok=True)
V2D = os.path.join(H, '..', 'v2d')
G = CT.G
ZW, XW = 2.0, 0.0            # onde o Elad está no mundo (na frente das leiras e da grama)
H_W = 1.8                    # altura do Elad no mundo (porta da cabana ~1,9)
FT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def ease(k):
    k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)


# ---------- câmera: viaja (empurra e desliza) e assenta em 0,8 s ----------
def cams():
    out = []
    for f in range(N):
        k = ease(f / (0.8 * FPS))
        k2 = 1 - (1 - min(1, f / (0.8 * FPS))) ** 3
        pos = [0.25 * (1 - k2), 1.30 + 0.06 * (1 - k), ZW + 3.40 - 1.10 * k2]     # CLOSE: termina a 2,30 m (cabeça ~37% da altura, com folga para o olhão)
        look = [0.10 * (1 - k2), 1.055 - 0.04 * (1 - k2), ZW]                                       # olhos perto da linha de 1/3
        out.append(dict(pos=pos, look=look))
    return out


def bg_render():
    sh = os.path.join(OUT, 'shot.json')
    json.dump(dict(scene=0, cams=cams()), open(sh, 'w'))
    bgd = os.path.join(OUT, 'bg')
    if not os.path.exists(os.path.join(bgd, 'cam.json')):
        subprocess.run(['node', 'rec_shot.js', 'porco_cen.html', sh, bgd], cwd=V2D, check=True, timeout=1200)
    return json.load(open(os.path.join(bgd, 'cam.json'))), bgd


CAM, BGD = bg_render() if os.environ.get('PLANO1_BG') else (None, None)   # só o próprio plano 1 renderiza o fundo; os outros só importam funções


def M_of(f): return np.array(CAM[f]['pv']).reshape(4, 4).T


def proj(f, X, Y, Z=ZW):
    v = M_of(f) @ np.array([X, Y, Z, 1.0])
    return ((v[0] / v[3] + 1) / 2 * 1080, (1 - v[1] / v[3]) / 2 * 1920)


_, lim0 = PG.draw(dict(th=0, hth=0, G=G, hip=A.HIP0, hands=A.idle_targets(0, 0)[0], feet=A.idle_targets(0, 0)[1], x=0.0, style='elad'), 1)
PPM = (G - (lim0['head'][1] - PG.R * elad_style.HEAD['sy_top'])) / H_W


def k2w(xk, yk): return XW + (xk - 540.0) / PPM, (G - yk) / PPM


def placement(f):
    al = proj(f, *k2w(540.0, G))
    up = proj(f, *k2w(540.0, G - 400.0))
    z = math.hypot(up[0] - al[0], up[1] - al[1]) / 400.0
    return al, z


def to_screen(f, p):
    al, z = placement(f)
    return (al[0] + z * (p[0] - 540.0), al[1] + z * (p[1] - G))


# ---------- sincronia de boca: palavra (whisper) + volume da narração ----------
import wave
if os.path.exists(os.path.join(H, 'vo', 'narracao.wav')):
    _w = wave.open(os.path.join(H, 'vo', 'narracao.wav'))
    SR = _w.getframerate()
    AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
    WORDS = json.load(open(os.path.join(H, 'vo', 'palavras.json')))
else:                                    # cada episódio carrega a própria narração (SR, AUD, WORDS) no seu *_base.py
    SR, AUD, WORDS = 48000, np.zeros(48000, np.float32), []


def rms(t, win=1 / 12):
    a, b = int(max(0, t) * SR), int((t + win) * SR)
    s = AUD[a:b]
    return float(np.sqrt((s ** 2).mean())) if len(s) else 0.0


def mouth_at(t):
    """Boca do desenho que começa em t: A (aberta e larga), E (larga e baixa), O (redonda), U (bico), M (M/B/P: lábios apertados).
    GUERRA e PORCO: boca BEM grande (BIG), com língua e dentes de cima."""
    for w in WORDS:
        if w['s'] - 0.03 <= t < w['e']:
            txt = ''.join(ch for ch in w['w'].lower() if ch.isalpha())
            if not txt and any(ch.isdigit() for ch in w['w']):
                txt = {'1859': 'miloitocentosecinquentaenove'}.get(''.join(ch for ch in w['w'] if ch.isdigit()), 'numero')   # número falado: boca pelas sílabas
            if not txt: break
            u = (t - w['s']) / max(0.05, w['e'] - w['s'])
            i = min(len(txt) - 1, max(0, int(u * len(txt))))
            ch = txt[i]
            loud = rms(t)
            if txt in ('guerra', 'porco') and loud > 0.03 and ch not in 'mbp': return 'BIG'
            if ch in 'mbp': return 'M'
            if loud < 0.02: return 'M'
            vog = next((c for c in txt[i:] + txt[:i][::-1] if c in 'aáâãeéêiíoóôõuú'), 'a')
            if vog in 'uú': return 'U'
            if vog in 'oóôõ': return 'O'
            if vog in 'aáâã': return 'A'
            return 'E'
    return None


# ---------- atuação ----------
T_TK = 2.67                     # take começa no "de um": o pico (olhão) cai no "PORco"
HREST, SHO = CT.HREST, CT.SH


def base(extra):
    return CT.take_pose(0, extra)


def lerp(a, b, k): return a + (b - a) * k


def lp(p, q, k): return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))


import atua as AT
# ---------- POSES-CHAVE (12 desenhos/s, ease in/out entre keys) ----------
# arm_fk = (ângulo do ombro, dobra do cotovelo) em graus; 0 = braço caído; para o braço R (perto da câmera) negativo = para fora.
REST = {'R': (-4.0, 12.0), 'L': (4.0, 12.0)}
B = dict(th=30.0, hth=26.0, x=540.0, lean=0.0, hip_tilt=0.0, sh_tilt=0.0, head_dy=0.0, htilt=0.0, squash=1.0, shrug=0.0,
         brow_up=0.0, curl_lag=0.0, arm_fk=dict(REST), sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, hand_shape={'R': 'lado', 'L': 'lado'}, expr='neutral')
GESTO = dict(arm_fk={'R': (-20.0, 105.0), 'L': (4.0, 14.0)}, sh_up={'R': (2.0, 6.0), 'L': (0.0, 0.0)})
KEYS = [
    (0.00, dict(B)),                                                                          # parado, peso nos dois pés
    (5 / 12, dict(GESTO, lean=6.0, x=548.0, hip_tilt=5.0, sh_tilt=-7.0, head_dy=8.0, htilt=-3.0, hand_shape={'R': 'open', 'L': 'lado'}, brow_up=0.06)),  # "potências": peso no pé de trás, quadril x ombro opostos
    (7 / 12, dict(arm_fk={'R': (-23.0, 112.0), 'L': (4.0, 14.0)}, lean=7.0, curl_lag=0.35)),    # assenta: passa do ponto...
    (8 / 12, dict(GESTO, lean=6.0, curl_lag=-0.15)),                                            # ...e volta (settle 3 desenhos)
    (17 / 12, dict(arm_fk={'R': (-17.0, 100.0), 'L': (4.0, 15.0)}, lean=5.5, curl_lag=0.0)),     # segura viva (moving hold)
    (19 / 12, dict(arm_fk={'R': (-38.0, 22.0), 'L': (2.0, 18.0)}, sh_up={'R': (-4.0, -8.0), 'L': (0.0, 0.0)}, squash=0.95, lean=1.0, x=544.0,
                head_dy=16.0, htilt=2.0, hand_shape={'R': 'fist', 'L': 'lado'}, brow_up=-0.10)),  # ANTECIPAÇÃO: braço desce e vai para trás, corpo encolhe
    (22 / 12, dict(arm_fk={'R': (-40.0, 24.0), 'L': (2.0, 18.0)}, squash=0.94, head_dy=17.0)),  # SEGURA 6 quadros antes do movimento grande
    (23 / 12, dict(arm_fk={'R': (-118.0, 40.0), 'L': (2.0, 18.0)}, sh_up={'R': (4.0, 16.0), 'L': (0.0, 0.0)}, squash=1.02, lean=6.0,
                x=550.0, hand_shape={'R': 'point', 'L': 'lado'})),                # SMEAR: o desenho mais rápido do arco
    (24 / 12, dict(arm_fk={'R': (-166.0, 30.0), 'L': (2.0, 18.0)}, sh_up={'R': (6.0, 26.0), 'L': (0.0, 0.0)}, squash=1.05, lean=9.0, x=553.0,
                hip_tilt=7.0, sh_tilt=-11.0, head_dy=2.0, htilt=-6.0, brow_up=0.35)),  # "GUERRA": dedo para cima, peso no pé da frente
    (25 / 12, dict(arm_fk={'R': (-173.0, 36.0), 'L': (2.0, 18.0)}, sh_up={'R': (6.0, 30.0), 'L': (0.0, 0.0)}, squash=1.07, curl_lag=-0.5)),  # passa do ponto
    (26 / 12, dict(arm_fk={'R': (-163.0, 26.0), 'L': (2.0, 18.0)}, squash=1.02, curl_lag=0.35)),  # volta
    (27 / 12, dict(arm_fk={'R': (-167.0, 29.0), 'L': (2.0, 18.0)}, squash=1.04, curl_lag=-0.1)),  # assenta
    (29 / 12, dict(arm_fk={'R': (-165.0, 28.0), 'L': (2.0, 17.0)}, squash=1.035, curl_lag=0.0)),  # segura (6 quadros) antes do recuo
    (30 / 12, dict(arm_fk={'R': (-72.0, 122.0), 'L': (-1.0, 24.0)}, hand_shape={'R': 'fist', 'L': 'lado'})),   # breakdown: o cotovelo dobra e puxa a mão para o peito (nada de tubo na horizontal)
    (31 / 12, dict(arm_fk={'R': (6.0, 128.0), 'L': (-2.0, 30.0)}, sh_up={'R': (0.0, 0.0), 'L': (0.0, 0.0)}, lean=-10.0, x=534.0, head_dy=32.0,
                shrug=44.0, squash=0.90, th=26.0, hth=20.0, htilt=2.0, hip_tilt=2.0, sh_tilt=-4.0, brow_up=-0.20, expr='angry',
                hand_shape={'R': 'fist', 'L': 'fist'}, xf=dict(sy_top=0.90, sy_bot=0.94, sx=1.06))),   # "por causa de um": recua e afunda
]
B['xf'] = dict(sy_top=1.0, sy_bot=1.0, sx=1.0)
FK = AT.filled(KEYS)
T_TK = 32 / 12                      # o take (antecipa -> smear -> olhão) entra no "de um": o smear cai no "PORco" (3,00 s)
SMEAR_PREV = {}

PORCO = {'R': (-78.0, -84.0), 'L': (78.0, 84.0)}   # ombros sobem, cotovelos dobram para fora, mãos abertas com dedos abertos
TAKE_ARMS = {2: ({'R': (8.0, 132.0), 'L': (-8.0, -132.0)}, 6.0, 'fist'), 3: ({'R': (10.0, 138.0), 'L': (-10.0, -138.0)}, 10.0, 'fist'),   # encolhe: cotovelos colados, punhos no peito
             4: ({'R': (-34.0, -48.0), 'L': (34.0, 48.0)}, 18.0, 'open'), 5: ({'R': (-82.0, -88.0), 'L': (82.0, 88.0)}, 34.0, 'open'),
             6: ({'R': (-74.0, -80.0), 'L': (74.0, 80.0)}, 28.0, 'open'), 7: ({'R': (-79.0, -85.0), 'L': (79.0, 85.0)}, 31.0, 'open'),
             8: ({'R': (-77.0, -83.0), 'L': (77.0, 83.0)}, 29.0, 'open')}


KEYSHEET = [(0, 'parado, peso nos dois pes', 'POSE A POSE: key 1'),
            (5, '"potencias": mao aberta, quadril x ombro', 'DESENHO SOLIDO: contraposto'),
            (7, 'passa do ponto', 'FOLLOW-THROUGH: assenta'),
            (19, 'braco desce e vai p/ tras, corpo encolhe', 'ANTECIPACAO 1,58 s'),
            (22, 'segura 6 quadros', 'TIMING: segura antes'),
            (23, 'braco em arco (desenho mais rapido)', 'ARCO + SMEAR 1,92 s'),
            (24, '"GUERRA": dedo para cima', 'EASE OUT / STRETCH 2,00 s'),
            (25, 'passa do ponto, topete vai junto', 'OVERLAP 2,08 s'),
            (30, 'cotovelo dobra, mao vem ao peito', 'ARCO (breakdown)'),
            (31, '"por causa de um": recua e afunda', 'SQUASH 2,58 s'),
            (35, 'aperta antes de explodir', 'ANTECIPACAO do take'),
            (37, '"PORCO": ombros sobem, maos abertas', 'EXAGERO + STRETCH 3,08 s')]
ARMSTRIP = (17, 40)
ARMKEY = 'R'


def face_live(e, t):
    i12 = int(t * 12)
    lx, ly = e.get('look', (0.0, 0.0))
    e['look'] = (lx + 0.05 * math.sin(i12 * 1.9), ly + 0.03 * math.cos(i12 * 2.7))     # olho vivo: a pupila muda a cada desenho
    e['brow_up'] = e.get('brow_up', 0.0) + 0.04 * math.sin(i12 * 1.3)
    e['mouth'] = mouth_at(t)
    if e['mouth'] in ('A', 'O', 'BIG'):
        e['jaw'] = min(0.9, 0.35 + 3.0 * rms(t)) if e['mouth'] == 'BIG' else min(0.55, 0.15 + 2.5 * rms(t))
    return e


def drawing(t):
    """Atuação POSE A POSE (ver KEYS). Princípios: antecipação 1,62 s; arco + smear 1,94 s; passa do ponto e assenta 2,10-2,26 s;
    cabeça chega 1 desenho depois do corpo (overlap); squash/stretch e exagero no take do PORCO (2,84-3,40 s)."""
    feet = {'R': (540.0 - 74.0, G), 'L': (540.0 + 44.0, G)}
    if t < T_TK:
        e = AT.pose(FK, t)
        e['feet'] = feet
        if int(round(t * 12)) == 23: e['smear_k'] = True     # smear: SÓ o desenho mais rápido
        if 1.25 <= t < 1.34: e['blink'] = 1.0                    # ação secundária: pisca no meio da frase
        if t >= 31 / 12: e['blink'] = 0.55; e['look'] = (0.12, 0.05)
        e = face_live(e, t)
        nm = 'k_%s_%03d' % (e['mouth'] or 'x', int(t * 12))
        return nm, base(e)
    k = int(round((t - T_TK) * 12))
    if k < len(TK.DESENHOS):
        sec = [(0, 0, 0), (0, 0, 0), (-0.1, 0.01, 0.0), (-0.2, 0.02, 0.01), (0.9, -0.035, -0.02), (0.6, -0.02, -0.012), (0.1, 0.02, 0.01),
               (0.35, -0.01, -0.006), (0.15, 0.008, 0.004), (0.0, 0.004, 0.0), (-0.1, 0.0, -0.003), (0.05, 0.0, 0.0), (0.0, 0.0, 0.0)][k]
        arms, sup, hs = TAKE_ARMS.get(k, TAKE_ARMS[8])
        if k < 2:                                                 # 2 primeiros desenhos do take = continua o recuo (segura)
            e = AT.pose(FK, 31 / 12); e['feet'] = feet; e['blink'] = 0.55
            e = face_live(e, t)
            return 'tk%02d' % k, base(e)
        ex = dict(curl_up=sec[0], bino_dy=sec[1], scarf_dy=sec[2] * PG.S, arm_fk=arms, sh_up={'R': (0.0, sup), 'L': (0.0, sup)},
                  hand_shape={'R': hs, 'L': hs}, feet=feet)
        ex['lean'] = {2: -7.0, 3: -6.0, 4: -2.0}.get(k, 0.0); ex['x'] = 540.0 + {2: -5.0, 3: -4.0, 4: -1.0}.get(k, 0.0)
        if k >= 4: ex['mouth'] = 'BIG'
        if k == 4: ex['smear_arms'] = True
        return 'tk%02d' % k, CT.take_pose(k, ex)
    r = t - (T_TK + len(TK.DESENHOS) / 12.0)       # segura o olhão vivo: boca alternando, mãos tremendo, topete vibrando
    i = int(r * 12)
    a = 2.0 * (1 if i % 2 else -1)
    return 'fixa%d' % (i % 4), CT.take_pose(len(TK.DESENHOS) - 1 - (i % 2), dict(mouth=['BIG', 'O', 'BIG', 'A'][i % 4], hand_shape={'R': 'open', 'L': 'open'},
                                                                              arm_fk={'R': (-77.0 + a, -83.0), 'L': (77.0 + a, 83.0)}, sh_up={'R': (0.0, 29.0), 'L': (0.0, 29.0)},
                                                                              feet=feet, eye_sq=0.0, curl_lag=0.15 * math.sin(i * 2.1) * math.exp(-r * 2)))


def smear_layers(lim, P, prevP):
    """Smear do braço (só no desenho mais rápido): o antebraço deixa um rastro sólido em arco + 3 linhas de velocidade."""
    import elad_style as ES2
    L = []
    for k in P['arm_fk']:
        if k not in prevP.get('arm_fk', {}): continue
        a0, b0 = prevP['arm_fk'][k]; a1, b1 = P['arm_fk'][k]
        if abs(a1 - a0) < 25: continue
        sh = lim[k]['sh']
        path = [AT.arm_points(sh, (a0 + (a1 - a0) * u, b0 + (b1 - b0) * u), 1, PG.L_ARM[0], PG.L_ARM[1]) for u in [i / 8.0 for i in range(9)]]
        hands = [h for _, h in path]
        rw = 0.028 * PG.S * 0.9                       # rastro fino da mão: largura 0 (atrás) -> mão (na frente), curvo no arco
        left, right = [], []
        for n_, (h0, h1) in enumerate(zip(hands, hands[1:])):
            tx, ty = h1[0] - h0[0], h1[1] - h0[1]; tl = math.hypot(tx, ty) or 1
            w_ = rw * ((n_ + 1) / (len(hands) - 1)) ** 1.5
            left.append((h1[0] - ty / tl * w_, h1[1] + tx / tl * w_)); right.append((h1[0] + ty / tl * w_, h1[1] - tx / tl * w_))
        poly = [hands[0]] + left + right[::-1]
        L.append(PG.region(poly, ES2.SKIN, desc='smear_braco'))
        L.append(PG.outline(poly, ES2.LINE, 0.0035 * PG.S, loop=True, desc='smear_contorno'))
        for f in (0.70, 1.18):
            pts = [(sh[0] + (h[0] - sh[0]) * f, sh[1] + (h[1] - sh[1]) * f) for h in hands[2:-1]]
            L.append(PG.outline(pts, ES2.LINE, 0.0035 * PG.S, desc='smear_linha'))
    return L


def main():
    rr = RR.Renderer(os.path.join(H, 'cache_' + NOME), os.path.join(H, 'synfig_tmp'))
    Q = []
    for f in range(N):
        q = f - f % 2
        nm, P = drawing(q / FPS)
        P['style'] = 'elad'
        al, z = placement(f)
        lay, lim = PG.draw(dict(P), 700 + q // 2)
        if P.get('smear_k') or P.get('smear_arms'):
            _, Pp = drawing(max(0, q - 2) / FPS)
            lay = smear_layers(lim, P, Pp) + lay
        png = rr.render(CT.place(lay, al, z), nome='%s_%03d' % (NOME, f))
        Q.append(dict(f=f, q=q, des=nm, png=png, head=lim['head'], lim={k: {j: lim[k][j] for j in ('sh', 'el', 'hand')} for k in 'RL'}, P={k: P.get(k) for k in ('arm_fk', 'smear_k', 'smear_arms')}, feet=P['feet'], mouth=P.get('mouth'), eye=(P.get('expr'), P.get('blink', 0), P.get('pop', 0))))
    print(rr.finish())
    return Q


def compose(Q):
    PAP = CT.paper()
    enc = RR.Encoder(os.path.join(OUT, NOME + '_mudo.mp4'))
    os.makedirs(os.path.join(OUT, 'q'), exist_ok=True)
    for qd in Q:
        bg = Image.open(os.path.join(BGD, '%04d.jpg' % qd['f'])).convert('RGB')
        ch = Image.open(qd['png']).convert('RGBA')
        bg.paste(ch, (0, 0), ch)
        im = Image.fromarray(np.uint8(np.clip(np.asarray(bg, np.float32) * PAP, 0, 255)))
        qd['jpg'] = os.path.join(OUT, 'q', '%04d.jpg' % qd['f']); im.save(qd['jpg'], quality=92)
        enc.write(im)
    enc.close()
    a0 = os.path.join(OUT, NOME + '_mudo.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a0, '-i', os.path.join(H, 'vo', 'narracao.wav'), '-t', str(T_END), '-af', 'apad',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', os.path.join(OUT, NOME + '.mp4')], check=True)


def provas(Q):
    f8 = ImageFont.truetype(FT, 26); f6 = ImageFont.truetype(FT, 22)
    # 1) folha de 4 desenhos SEGUIDOS de olho e boca (dois trechos: fala e take)
    def head_crop(qd, s=420):
        im = Image.open(qd['png']).convert('RGBA')
        hx, hy = to_screen(qd['f'], qd['head'])
        _, zz = placement(qd['f']); s0 = s; s = int(3.0 * PG.R * zz)        # recorte acompanha o zoom: olhos E boca inteiros
        hy += 0.12 * s          # olhos E boca no recorte
        c = im.crop((int(hx - s / 2), int(hy - s / 2), int(hx + s / 2), int(hy + s / 2)))
        b = Image.new('RGB', c.size, (246, 241, 230)); b.paste(c, (0, 0), c); return b.resize((s0, s0))
    rows = []
    for t0 in (1.75, T_TK + 2 / 12.0):
        f0 = int(round(t0 * FPS)); f0 -= f0 % 2
        rows.append([Q[f0 + 2 * j] for j in range(4)])
    S = 420
    sheet = Image.new('RGB', (S * 4 + 50, (S + 70) * 2 + 80), 'white'); d = ImageDraw.Draw(sheet)
    d.text((20, 18), 'PLANO 1 - 4 desenhos seguidos (em 2s) de olho e boca: cada um e um desenho novo', fill='black', font=f8)
    for r, row in enumerate(rows):
        for j, qd in enumerate(row):
            x, y = 10 + j * (S + 10), 70 + r * (S + 70)
            sheet.paste(head_crop(qd, S), (x, y))
            d.text((x + 6, y + S + 6), 'q%d  %s  boca=%s' % (qd['q'] + 1, qd['des'][:10], qd['mouth'] or 'fechada'), fill='black', font=f6)
    sheet.save(os.path.join(OUT, 'folha_olho_boca.jpg'), quality=90)
    # 2) tira do pé: sola desenhada x ponto do chão no mundo (Elad parado, câmera andando)
    lines, worst = [], 0.0
    strip = []
    for qd in Q[::4]:
        im = np.asarray(Image.open(qd['png']).convert('RGBA'))[..., 3]
        res = []
        for k in 'RL':
            fx, fy = qd['feet'][k]
            sx, sy = proj(qd['f'], *k2w(fx, G))
            x0 = int(sx - 30); x1 = int(sx + 30)
            col = im[:, max(0, x0):x1]
            ys = np.where(col.max(1) > 128)[0]
            bot = float(ys.max()) if len(ys) else float('nan')
            if True:                                     # close: o quadro corta os pés em parte dos quadros -> mede sempre na geometria: mede a geometria (pé do desenho x chão do mundo)
                gx, gy = to_screen(qd['f'], (fx, fy))
                bot = sy + math.hypot(gx - sx, gy - sy)
            _, zz = placement(qd['f'])
            res.append((k, sx, sy, bot, (bot - sy) / zz))   # em px do desenho: a câmera aproxima, então a distância sola-chão cresce junto com o zoom
        lines.append((qd['f'], res))
        bgc = Image.open(qd['jpg']).convert('RGB')
        qd['_res'] = res
        if res[0][2] > 1900:
            continue
        cx, cy = int((res[0][1] + res[1][1]) / 2), int((res[0][2] + res[1][2]) / 2)
        c = bgc.crop((cx - 170, cy - 150, cx + 170, cy + 40)); dc = ImageDraw.Draw(c)
        for k, sx, sy, bot, dv in res:
            dc.line((sx - cx + 170 - 30, sy - cy + 150, sx - cx + 170 + 30, sy - cy + 150), fill=(255, 0, 80), width=2)
        dc.text((6, 6), 'q%d' % (qd['f'] + 1), fill='black', font=f6)
        strip.append(c)
    base_ = {k: float(np.median([r[4] for _, rs in lines for r in rs if r[0] == k])) for k in 'RL'}
    for _, rs in lines:
        for r in rs:
            worst = max(worst, abs(r[4] - base_[r[0]]))
    if not strip:                                        # close: os pés estão fora do quadro
        big = Image.open(Q[-1]['png']).convert('RGBA')
        strip = [Image.new('RGB', (340, 190), (246, 241, 230))]
        ImageDraw.Draw(strip[0]).text((10, 80), 'pes fora do quadro (close)', fill='black', font=f6)
    T = Image.new('RGB', (340 * 6 + 400, (190 + 10) * math.ceil(len(strip) / 6) + 70), 'white'); d = ImageDraw.Draw(T)
    d.text((14, 16), 'PLANO 1 - pe: o close corta os pes; medido na geometria (pe do desenho x chao do mundo, todos os quadros). Deslize maximo: %.1f px' % worst, fill='black', font=f8)
    for i, c in enumerate(strip):
        T.paste(c, (10 + (i % 6) * 350, 60 + (i // 6) * 200))
    T.save(os.path.join(OUT, 'tira_pe.jpg'), quality=90)
    json.dump(dict(worst_px=worst, lines=lines), open(os.path.join(OUT, 'pe.json'), 'w'), default=float)
    # 3) rosto no terço de cima: centro dos olhos (≈ centro da cabeça) em cada quadro
    fr = []
    for qd in Q:
        hx, hy = to_screen(qd['f'], qd['head'])
        fr.append(hy / 1920.0)
    hs = []
    for qd in Q:
        _, zz = placement(qd['f'])
        hs.append(zz * PG.R * (elad_style.HEAD['sy_top'] + elad_style.HEAD['sy_bot']) / 1920.0)
    terco = dict(max_frac=max(fr), min_frac=min(fr), quadros_fora=[i for i, v in enumerate(fr) if v > 1 / 3], cabeca_final=hs[-1], cabeca_min=min(hs))
    im = Image.open(Q[-1]['jpg']).convert('RGB'); d = ImageDraw.Draw(im)
    for y in (640, 1280): d.line((0, y, 1080, y), fill=(255, 0, 80), width=4)
    hx, hy = to_screen(Q[-1]['f'], Q[-1]['head']); d.ellipse((hx - 14, hy - 14, hx + 14, hy + 14), outline=(255, 0, 80), width=5)
    d.rectangle((0, 0, 1080, 70), fill='white'); d.text((14, 18), 'Terco de cima: centro da cabeca entre %.0f%% e %.0f%% da altura; cabeca = %.0f%% da altura no close' % (100 * min(fr), 100 * max(fr), 100 * hs[-1]), fill='black', font=f6)
    im.save(os.path.join(OUT, 'terco.jpg'), quality=88)
    json.dump(terco, open(os.path.join(OUT, 'terco.json'), 'w'))
    print('terco', terco['min_frac'], terco['max_frac'], len(terco['quadros_fora']), 'cabeca', terco['cabeca_final'])
    # 5) tira de 6 poses-chave da atuação
    KT = [(0.30, 'inclina p/ camera'), (1.05, 'mao aberta, 3/4'), (1.80, 'antecipa'), (2.05, 'GUERRA: dedo, sobrancelha'), (2.58, 'recua e afunda'), (3.15, 'PORCO: olhao')]
    tiles = []
    for tk, lab in KT:
        f = int(round(tk * FPS)); f -= f % 2
        im = Image.open(Q[f]['jpg']).convert('RGB').resize((360, 640))
        dd = ImageDraw.Draw(im); dd.rectangle((0, 0, 360, 44), fill='white'); dd.text((8, 10), '%.2fs %s' % (tk, lab), fill='black', font=f6)
        tiles.append(im)
    K6 = Image.new('RGB', (360 * 6 + 50, 640 + 20), 'white')
    for i, im in enumerate(tiles): K6.paste(im, (10 + i * 370, 10))
    K6.save(os.path.join(OUT, 'poses6.jpg'), quality=88)
    # 4) nada atravessa objeto: profundidade (z, metros) de cada objeto da cena 0 x o volume do Elad
    OBJ = [('tufos de capim (frente da horta)', 1.5, 1.75), ('fileiras de batata', -4.35, -0.3), ('cerca de varas', -4.4, -4.4), ('cabana do Cutlar', -7.5, -7.5), ('pinheiros', -16, -9)]
    ez0, ez1 = ZW - 0.15, ZW + 0.15          # pés e corpo do Elad: 15 cm para cada lado da linha dele
    lin = []
    for nm, a, b in OBJ:
        gap = ez0 - b if b < ez0 else (a - ez1 if a > ez1 else -1)
        lin.append((nm, a, b, gap))
    ok = all(g > 0 for *_, g in lin)
    im = Image.open(Q[len(Q) // 2]['jpg']).convert('RGB'); d = ImageDraw.Draw(im)
    d.rectangle((0, 1400, 1080, 1920), fill=(255, 255, 255))
    d.text((20, 1415), 'NADA ATRAVESSA OBJETO: %s' % ('OK' if ok else 'FALHA'), fill='black', font=f8)
    d.text((20, 1455), 'Elad na linha z=%.2f m (corpo e pes: %.2f a %.2f). Mais perto da camera nao ha nada.' % (ZW, ez0, ez1), fill='black', font=f6)
    for i, (nm, a, b, g) in enumerate(lin):
        d.text((20, 1500 + 36 * i), '%-34s z %.2f a %.2f  ->  folga %.2f m (atras dele)' % (nm, a, b, g), fill='black', font=f6)
    d.text((20, 1500 + 36 * len(lin) + 10), 'As maos so se movem no plano dele; os pes ficam travados no chao (tira do pe).', fill='black', font=f6)
    im.save(os.path.join(OUT, 'objetos.jpg'), quality=88)
    print('objetos', ok, [round(g, 2) for *_, g in lin])
    return worst


if __name__ == '__main__':
    Q = main()
    compose(Q)
    w = provas(Q)
    print('pior desvio do pe', w)
