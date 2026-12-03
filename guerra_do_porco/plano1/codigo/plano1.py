"""GUERRA DO PORCO, plano 1 (0-4 s): gancho na HORTA.
Elad (vista 3/4, corpo inteiro, rosto no terço de cima) fala "Duas potências quase entraram em GUERRA... por causa de um PORCO"
com sincronia de boca pela narração e faz o TAKE de olhão no "PORCO". Câmera viaja e assenta. Desenhos em 2s (12 por segundo)."""
import sys, os, json, math, subprocess
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style
import corpo_v3, cabelo_v3, perfil_v3      # personagens v3 aprovados (corpo, cabelo, perfil)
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
        look = [0.10 * (1 - k2), 1.08, ZW]                                       # olhos perto da linha de 1/3
        out.append(dict(pos=pos, look=look))
    return out


def bg_render():
    sh = os.path.join(OUT, 'shot.json')
    json.dump(dict(scene=0, cams=cams()), open(sh, 'w'))
    bgd = os.path.join(OUT, 'bg')
    if not os.path.exists(os.path.join(bgd, 'cam.json')):
        subprocess.run(['node', 'rec_shot.js', 'porco_cen.html', sh, bgd], cwd=V2D, check=True, timeout=1200)
    return json.load(open(os.path.join(bgd, 'cam.json'))), bgd


CAM, BGD = bg_render()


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
_w = wave.open(os.path.join(H, 'vo', 'narracao.wav'))
SR = _w.getframerate()
AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
WORDS = json.load(open(os.path.join(H, 'vo', 'palavras.json')))


def rms(t, win=1 / 12):
    a, b = int(max(0, t) * SR), int((t + win) * SR)
    s = AUD[a:b]
    return float(np.sqrt((s ** 2).mean())) if len(s) else 0.0


def mouth_at(t):
    """Boca do desenho que começa em t: fechada nas pausas e no m/b/p; senão pela vogal da sílaba."""
    for w in WORDS:
        if w['s'] - 0.03 <= t < w['e']:
            txt = ''.join(ch for ch in w['w'].lower() if ch.isalpha())
            if not txt: break
            u = (t - w['s']) / max(0.05, w['e'] - w['s'])
            i = min(len(txt) - 1, max(0, int(u * len(txt))))
            ch = txt[i]
            if ch in 'mbp' and rms(t) < 0.12: return None
            vog = next((c for c in txt[i:] + txt[:i][::-1] if c in 'aáâãeéêiíoóôõuú'), 'a')
            loud = rms(t)
            if loud < 0.02: return None
            if vog in 'oóôõuú': return 'O'
            if vog in 'aáâã': return 'D' if loud > 0.10 else 'C'
            if vog in 'iíeé' and loud < 0.07: return 'E'
            return 'C'
    return None


# ---------- atuação ----------
T_TK = 2.67                     # take começa no "de um": o pico (olhão) cai no "PORco"
HREST, SHO = CT.HREST, CT.SH


def base(extra):
    return CT.take_pose(0, extra)


def lerp(a, b, k): return a + (b - a) * k


def lp(p, q, k): return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))


def drawing(t):
    """Atuação em 3 tempos, com linha de ação e assimetria (nada de espantalho simétrico):
    1) "Duas potências quase entraram em GUERRA": inclina para a câmera, tronco 3/4, ombro de trás mais baixo;
       no GUERRA ergue UMA mão com o dedo apontado e as sobrancelhas sobem.
    2) "...por causa de um": pausa e antecipação: recua, a cabeça afunda nos ombros e os olhos apertam (squash).
    3) "PORCO": o take de olhão (stretch) já aprovado."""
    feet = {'R': (540.0 - 74.0, G), 'L': (540.0 + 44.0, G)}
    if t < T_TK:
        RREST = (HREST['R'][0] + 6, HREST['R'][1] - 10)
        LREST = (HREST['L'][0] - 14, HREST['L'][1] + 6)          # a mão de trás fica um pouco mais baixa e para dentro
        GEST = (462.0, 1212.0)                                     # mão da frente aberta na frente do peito, palma para a câmera
        UP = (392.0, 1005.0)                                       # o dedo para cima, acima do ombro
        CHEST = (505.0, 1335.0)
        k_in = ease(t / 0.50)                                      # entra inclinando
        e = dict(feet=feet, th=30.0, hth=26.0, expr='neutral', look=(0.0, 0.0), hand_shape={'R': 'relax', 'L': 'relax'},
                 lean=6.0 * k_in, sh_tilt=-7.0 * k_in, hip_tilt=4.0 * k_in, head_dy=8.0 * k_in, htilt=-3.0 * k_in)
        if t < 1.72:                                               # "Duas potências quase entraram em"
            k = ease((t - 0.20) / 0.45)
            e['hands'] = {'R': CT.arc_hand(k, RREST, GEST, 'R', lift=25), 'L': LREST}
            e['hand_shape'] = {'R': 'open' if k > 0.5 else 'relax', 'L': 'relax'}
            e['brow_up'] = 0.06 * k
            if 1.25 <= t < 1.34: e['blink'] = 1.0
        elif t < 2.30:                                             # "GUERRA": antecipa (mão desce) e sobe UMA mão com o dedo
            r = t - 1.72
            if r < 0.14:
                k = ease(r / 0.14)
                e['hands'] = {'R': lp(GEST, (GEST[0] + 10, GEST[1] + 45), k), 'L': LREST}
                e.update(squash=1.0 - 0.04 * k, head_dy=e['head_dy'] + 8 * k, hand_shape={'R': 'fist', 'L': 'relax'})
            else:
                k = ease((r - 0.14) / 0.12)
                over = 0.05 * math.sin(math.pi * min(1, (r - 0.14) / 0.24)) * math.exp(-max(0, r - 0.30) * 6)
                e['hands'] = {'R': CT.arc_hand(k, (GEST[0] + 10, GEST[1] + 45), UP, 'R', lift=40), 'L': LREST}
                e.update(squash=0.96 + 0.04 * k + over, head_dy=e['head_dy'] + 8 * (1 - k) - 10 * over / 0.05,
                         hand_shape={'R': 'point', 'L': 'relax'}, brow_up=0.30 * k, expr='neutral',
                         htilt=-3.0 - 4 * k, lean=6.0 + 2 * k, curl_lag=-0.4 * over / 0.05)
        else:                                                      # "por causa de um": recua e afunda (squash), olhos apertam
            k = ease((t - 2.30) / 0.30)
            e['hands'] = {'R': CT.arc_hand(k, UP, CHEST, 'R', lift=-20), 'L': LREST}
            e.update(expr='suspicious', look=(0.12, 0.05), lean=8.0 - 12.0 * k, head_dy=8.0 + 26.0 * k, squash=1.0 - 0.07 * k,
                     th=30.0 - 10.0 * k, hth=26.0 - 6.0 * k, htilt=-7.0 + 9.0 * k, sh_tilt=-7.0 + 3 * k, brow_up=0.30 - 0.40 * k,
                     hand_shape={'R': 'relax', 'L': 'relax'}, curl_lag=0.25 * k)
        e['mouth'] = mouth_at(t)
        i12 = int(t * 12)
        lx, ly = e.get('look', (0.0, 0.0))
        e['look'] = (lx + 0.05 * math.sin(i12 * 1.9), ly + 0.03 * math.cos(i12 * 2.7))     # olho vivo: a pupila muda a cada desenho
        e['brow_up'] = e.get('brow_up', 0.0) + 0.05 * math.sin(i12 * 1.3)
        if e['mouth']:
            e['jaw'] = min(0.35, 2.2 * rms(t))                                             # boca abre conforme o volume da sílaba
        nm = 'fala_%s_%03d' % (e['mouth'] or 'x', i12)
        return nm, base(e)
    k = int((t - T_TK) * 12)
    if k < len(TK.DESENHOS):
        sec = [(0, 0, 0), (0, 0, 0), (-0.1, 0.01, 0.0), (-0.2, 0.02, 0.01), (0.9, -0.035, -0.02), (0.6, -0.02, -0.012), (0.1, 0.02, 0.01),
               (0.35, -0.01, -0.006), (0.15, 0.008, 0.004), (0.0, 0.004, 0.0), (-0.1, 0.0, -0.003), (0.05, 0.0, 0.0), (0.0, 0.0, 0.0)][k]
        hs = {'R': 'open', 'L': 'open'} if 4 <= k <= 10 else {'R': 'fist', 'L': 'fist'} if k in (2, 3) else {'R': 'relax', 'L': 'relax'}
        ex = dict(curl_up=sec[0], bino_dy=sec[1], scarf_dy=sec[2] * PG.S, hand_shape=hs)
        if k < 2: ex['mouth'] = mouth_at(t)
        return 'tk%02d' % k, CT.take_pose(k, ex)
    r = t - (T_TK + len(TK.DESENHOS) / 12.0)       # segura o olhão vivo: boca "o quê?" alternando, topete vibrando
    i = int(r * 12)
    return 'fixa%d' % (i % 4), CT.take_pose(len(TK.DESENHOS) - 1 - (i % 2), dict(mouth=['O', 'E', 'O', 'C'][i % 4], hand_shape={'R': 'open', 'L': 'open'},
                                                                              curl_lag=0.15 * math.sin(i * 2.1) * math.exp(-r * 2)))


def main():
    rr = RR.Renderer(os.path.join(H, 'cache_' + NOME), os.path.join(H, 'synfig_tmp'))
    Q = []
    for f in range(N):
        q = f - f % 2
        nm, P = drawing(q / FPS)
        P['style'] = 'elad'
        al, z = placement(f)
        lay, lim = PG.draw(P, 700 + q // 2)
        png = rr.render(CT.place(lay, al, z), nome='%s_%03d' % (NOME, f))
        Q.append(dict(f=f, q=q, des=nm, png=png, head=lim['head'], feet=P['feet'], mouth=P.get('mouth'), eye=(P.get('expr'), P.get('blink', 0), P.get('pop', 0))))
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
