"""Motor genérico dos planos 3-11 (mesmo padrão do plano 1): cena 3D desenhada + personagens do kit + porco.
Atores: pose a pose (atua.py, 12 desenhos/s, braço por ângulos, cabeça chega depois), boca pela narração só de quem fala.
Cada plano é uma configuração (cena, câmera por quadro, atores, porco, efeitos 2D) -> saida_<nome>/q/*.jpg + mudo.mp4 + medidas."""
import sys, os, json, math, subprocess
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style
import corpo_v3, cabelo_v3, perfil_v3
import cabeca_antiga, corpo_v5
import elad_style as ES2
import atua as AT
import comp_teste as CT
import porco as PORCO
import sif, personagem as PG, animacao as A, render_rapido as RR
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import plano1 as P1

FPS = 24
G = CT.G
PPM = P1.PPM                          # px do kit por metro (Elad = 1,8 m)
PIG_PPM = PORCO.U / 0.65              # px do desenho do porco por metro: porco de ~0,95 m de comprimento
FT = P1.FT
V2D = os.path.join(H, '..', 'v2d')
PAP = None
RECORTE = False                       # visual "figurinha de papel" (referência oficial do Elad): borda creme + sombra suave nos personagens


def recorte(ch, borda=0, cor=(248, 241, 222), sombra=(9, 12), alpha_sombra=0.28):
    """Personagens como recorte de papel: borda creme fininha em volta da silhueta e sombra suave deslocada (como na referência)."""
    from PIL import ImageFilter
    a = ch.split()[3]
    b = a.filter(ImageFilter.MaxFilter(2 * borda + 1)) if borda else a   # Waite: sem a linha creme em volta (só a sombra)
    sh = b.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * alpha_sombra))
    out = Image.new('RGBA', ch.size, (0, 0, 0, 0))
    out.paste(Image.new('RGBA', ch.size, (40, 28, 20, 255)), sombra, sh)
    if borda:
        out.paste(Image.new('RGBA', ch.size, cor + (255,)), (0, 0), b)
    out.alpha_composite(ch)
    return out
PAGE = 'porco_cen.html'                # cenário 3D (troca por episódio)


def ease(k):
    k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)


def font(sz): return ImageFont.truetype(FT, sz)


class Shot:
    def __init__(self, nome, scene, t0, t1, cams, actors=(), pigs=(), overlay=None, fx=None, hide=None, cuts=(), main=None, main_t0=0.0, zfx=None):
        self.nome, self.scene, self.t0, self.t1 = nome, scene, t0, t1
        self.N = int(round((t1 - t0) * FPS))
        self.cams = [cams(f / FPS) for f in range(self.N)] if callable(cams) else cams
        self.actors, self.pigs, self.overlay, self.fx, self.hide = list(actors), list(pigs), overlay, fx, hide
        self.cuts = set(cuts)                         # quadros onde há corte dentro do plano (troca de câmera)
        self.main = main                              # ator cujo rosto tem de ficar no terço de cima
        self.main_t0 = main_t0                        # mede o terço só depois deste tempo (ex.: câmera passando pelos navios)
        self.zfx = zfx                                # peças 2D com profundidade (móveis na frente dos atores): f(f, tl, shot) -> [(Z, group)]
        self.OUT = os.path.join(H, 'saida_' + nome); os.makedirs(self.OUT, exist_ok=True)

    # ---------- operador de câmera (operador.py): segue o personagem com atraso de operador e câmera na mão ----------
    def operar(self, ator=None, altura=1.62, grupo=None, **kw):
        """grupo=[nomes]: enquadra o grupo (centro entre as cabeças), pra plano com mais de um personagem"""
        import operador as OP
        ator = ator or self.main
        a = next((x for x in self.actors if x['name'] == ator), None)
        if a is None: return self
        G_ = [x for x in self.actors if grupo and x['name'] in grupo]
        base = list(self.cams)
        cam = lambda tl: base[min(len(base) - 1, int(round(tl * FPS)))]
        XW = a['XW'] if callable(a['XW']) else (lambda tl, v=a['XW']: v)
        ZW = a['ZW'] if callable(a['ZW']) else (lambda tl, v=a['ZW']: v)
        def alvo(tl):
            q = AT.pose(a['fk'], tl) if 'fk' in a else {}
            return (XW(tl), altura - q.get('head_dy', 0.0) / 524.55 + (q.get('squash', 1.0) - 1.0) * 0.8, ZW(tl))
        olhar = (lambda tl: AT.pose(a['fk'], tl).get('th', 0.0)) if 'fk' in a else None
        if G_:
            alvo0 = alvo
            def alvo(tl):
                p = alvo0(tl); ps = [p] + [((x['XW'](tl) if callable(x['XW']) else x['XW']), altura - 0.05, (x['ZW'](tl) if callable(x['ZW']) else x['ZW'])) for x in G_]
                return tuple(sum(q[i] for q in ps) / len(ps) for i in range(3))
            olhar = None
        op = OP.operador(cam, alvo, olhar, **kw)
        self.cams = [op(f / FPS) for f in range(self.N)]
        return self

    # ---------- fundo ----------
    def bg(self):
        sh = os.path.join(self.OUT, 'shot.json')
        new = dict(scene=self.scene, cams=self.cams, hide=self.hide or [], **getattr(self, 'bl', {}))
        bgd = os.path.join(self.OUT, 'bg')
        old = json.load(open(sh)) if os.path.exists(sh) else None
        if old != json.loads(json.dumps(new)) or not os.path.exists(os.path.join(bgd, 'cam.json')):
            json.dump(new, open(sh, 'w'))
            try:
                pg = getattr(self, 'page', None) or PAGE
                if pg.endswith('.py'):                # cenário do Blender (bl_render.py): luz física, texturas de foto
                    subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 1280x1024x24', 'blender', '-b', '-P', 'bl_render.py', '--', pg, sh, bgd], cwd=V2D, check=True, timeout=36000,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    subprocess.run(['node', 'rec_shot.js', pg, sh, bgd], cwd=V2D, check=True, timeout=3000)
            except Exception:
                os.remove(sh); raise                      # falhou: na próxima vez o fundo é refeito
        self.CAM = json.load(open(os.path.join(bgd, 'cam.json'))); self.BGD = bgd

    def proj(self, f, X, Y, Z):
        M = np.array(self.CAM[f]['pv']).reshape(4, 4).T
        v = M @ np.array([X, Y, Z, 1.0])
        return ((v[0] / v[3] + 1) / 2 * 1080, (1 - v[1] / v[3]) / 2 * 1920)

    def place(self, f, XW, ZW, YW=0.0):
        al = self.proj(f, XW, YW, ZW); up = self.proj(f, XW, YW + 1.0, ZW)
        return al, math.hypot(up[0] - al[0], up[1] - al[1])      # ponto no chão e px de tela por metro

    def to_screen(self, f, a, p):
        al, ppm = self.place(f, a['XW'](0) if callable(a['XW']) else a['XW'], a['ZW'], a.get('YW', 0.0))
        z = ppm / PPM
        return (al[0] + z * (p[0] - 540.0), al[1] + z * (p[1] - G))

    # ---------- desenho de um ator ----------
    def actor_pose(self, a, tl):
        e = AT.pose(a['fk'], tl) if 'fk' in a else {}
        if a.get('extra'):
            e.update(a['extra'](tl, e) or {})
        e.setdefault('feet', a['feet'])
        t = tl + self.t0
        i12 = int(round(tl * 12))
        lx, ly = e.get('look', (0.0, 0.0))
        if not e.get('no_live'):
            e['look'] = (lx + 0.05 * math.sin(i12 * 1.9 + a.get('seed', 0)), ly + 0.03 * math.cos(i12 * 2.7))
            e['brow_up'] = e.get('brow_up', 0.0) + 0.04 * math.sin(i12 * 1.3 + a.get('seed', 0))
        if not a.get('no_life') and not e.get('no_life'):
            vida(e, tl + self.t0, a.get('seed', 0))
        if a.get('talk'):
            m = P1.mouth_at(t)
            e['mouth'] = m
            if m in ('A', 'O', 'BIG'):
                e['jaw'] = min(0.9, 0.35 + 3.0 * P1.rms(t)) if m == 'BIG' else min(0.55, 0.15 + 2.5 * P1.rms(t))
        if 'fk' in a and 'arm_fk' in e and not e.get('braco_duro'):
            braco_vivo(a, tl, e)
        if not e.get('pop_ok'):                   # regra do dono (16/12): o olho que pula pra fora NÃO entra, só se pedirem
            e['pop'] = 0.0
        P = CT.take_pose(0, e)
        P['style'] = a['style']
        return P

    def aplica_toque(self, a, P, tl, f, XW, info, seed):
        sp = a['toca'](tl)
        if not sp:
            return
        for lado, alvo in (sp if isinstance(sp, list) else [sp]):
            pi = info['pigs'].get(alvo['pig'], {}); w = alvo.get('w', 1.0)
            if w <= 0:
                continue
            if 'parte' in alvo:                          # ponto do corpo do bicho (cabeça, costas, caixinha) + desvio em metros do bicho
                an = pi.get('anc', {})
                if alvo['parte'] not in an:
                    continue
                sx = an[alvo['parte']][0] + alvo.get('dx', 0.0) * an['U']; sy = an[alvo['parte']][1] + alvo.get('dy', 0.0) * an['U']
            else:
                pb = pi.get('box')
                if not pb:
                    continue
                sx = pb[0] + alvo['u'] * (pb[2] - pb[0]); sy = pb[1] + alvo['v'] * (pb[3] - pb[1])
            al, ppm = self.place(f, XW, a['ZW'], a.get('YW', 0.0)); z = ppm / PPM
            tx, ty = (sx - al[0]) / z + 540.0, (sy - al[1]) / z + G
            P['arm_fk'] = dict(P['arm_fk']); a0 = tuple(P['arm_fk'][lado]); x = list(a0)
            def mao(v):
                Q = dict(P); Q['arm_fk'] = dict(P['arm_fk']); Q['arm_fk'][lado] = (v[0], v[1])
                return PG.draw(Q, seed)[1][lado]['hand']
            def newton(x):
                x = list(x)
                for _ in range(12):
                    h = mao(x); ex, ey = tx - h[0], ty - h[1]
                    if math.hypot(ex, ey) < 2.0:
                        break
                    J = []
                    for k in (0, 1):
                        v = list(x); v[k] += 2.0; hk = mao(v); J.append(((hk[0] - h[0]) / 2.0, (hk[1] - h[1]) / 2.0))
                    A = np.array([[J[0][0], J[1][0]], [J[0][1], J[1][1]]])
                    dx = np.linalg.solve(A.T @ A + 4.0 * np.eye(2), A.T @ np.array([ex, ey]))
                    n = float(np.hypot(*dx))
                    if n > 25.0:
                        dx = dx * 25.0 / n
                    x = [x[0] + float(dx[0]), min(160.0, max(-20.0, x[1] + float(dx[1])))]
                h = mao(x)
                return math.hypot(tx - h[0], ty - h[1]), x
            chave = (a['name'], lado)
            cands = [a0] + ([self._ik_ult[chave]] if chave in getattr(self, '_ik_ult', {}) else [])
            best = min((newton(c) for c in cands), key=lambda r: r[0])
            if best[0] > 8.0:                            # preso num mínimo local: varre o braço inteiro e refina o melhor
                grid = []
                for g1 in range(-180, 181, 30):
                    for g2 in range(-20, 161, 30):
                        h = mao((g1, g2)); grid.append((math.hypot(tx - h[0], ty - h[1]), (g1, g2)))
                grid.sort(key=lambda r: r[0])
                for _, c in grid[:2]:
                    r = newton(c)
                    if r[0] < best[0]:
                        best = r
            x = best[1]
            if not hasattr(self, '_ik_ult'):
                self._ik_ult = {}
            self._ik_ult[chave] = tuple(x)
            P['arm_fk'][lado] = (a0[0] + w * (x[0] - a0[0]), a0[1] + w * (x[1] - a0[1]))
            if alvo.get('mao'):
                P['hand_shape'] = dict(P.get('hand_shape', {})); P['hand_shape'][lado] = alvo['mao']

    def layers_at(self, f):
        q = f if getattr(self, 'uns', False) else f - f % 2      # uns: desenho novo a CADA quadro (24/s)
        tl = q / FPS
        groups, info = [], {'f': f, 'q': q, 'actors': {}, 'pigs': {}}
        items = []
        for pg in self.pigs:
            if pg.get('on') and not pg['on'](tl):
                continue
            st = pg['state'](tl)
            X, Z, Y = st.pop('X'), st.pop('Z'), st.pop('Y', 0.0)
            al, ppm = self.place(f, X, Z, Y)
            gal, gppm = self.place(f, X, Z, 0.0)
            MOD = pg.get('mod', PORCO)                # outro bicho no mesmo esquema (urubu): mod.draw, mod.U, mod.GVR, pg['ppm']
            mppm = pg.get('ppm', PIG_PPM)
            zp = ppm / mppm
            P = dict(th=90.0, look=(0.1, 0.0)); P.update(st)
            lay = MOD.draw(P)
            if not pg.get('no_shadow'):
                sw = 0.55 * MOD.U * (1.0 - 0.35 * min(1.0, Y / 0.6))
                sh_ = sif.group([PG.region(PG.ellipse(540.0, MOD.GVR + 6, sw * abs(math.sin(math.radians(P['th']))) + 0.32 * MOD.U, 0.07 * MOD.U, 40), (0, 0, 0, 0.22 * max(0.0, 1 - Y / 3.0)), desc='sombra_porco')],
                                scale=gppm / mppm, dx_px=gal[0] - 540.0, dy_px=gal[1] - 960.0 - gppm / mppm * (MOD.GVR - 960.0))
                items.append((Z - 0.001, sh_))
            items.append((Z, sif.group(lay, desc=pg['name'], scale=zp, dx_px=al[0] - 540.0, dy_px=al[1] - 960.0 - zp * (MOD.GVR - 960.0))))
            _pts = [(float(a_), float(b_)) for a_, b_ in _PT.findall(''.join(lay))]
            _bx = None
            if _pts:
                _xs = [al[0] + (540 + u * 60 - 540) * zp for u, _ in _pts]; _ys = [al[1] + (960 - v * 60 - MOD.GVR) * zp for _, v in _pts]
                _m = 8 * zp; _bx = (min(_xs) - _m, min(_ys) - _m, max(_xs) + _m, max(_ys) + _m)
            _anc = {}
            if getattr(MOD, 'ANC', None) and P.get('pose') != 'morto':
                _anc = {n: (al[0] + (p[0] - 540.0) * zp, al[1] + (p[1] - MOD.GVR) * zp) for n, p in MOD.ANC.items() if n != 'U'}
                _anc['U'] = MOD.ANC['U'] * zp
            info['pigs'][pg['name']] = dict(X=X, Z=Z, Y=Y, al=gal, box=_bx, anc=_anc)
        for a in self.actors:
            if a.get('on') and not a['on'](tl):
                continue
            XW = a['XW'](tl) if callable(a['XW']) else a['XW']
            P = self.actor_pose(a, tl)
            if a.get('toca'):                         # mão que encosta de verdade no bicho (IK de 2 ossos no motor)
                self.aplica_toque(a, P, tl, f, XW, info, a.get('seed', 0) * 1000 + 700 + (q if getattr(self, 'uns', False) else q // 2))
            ov = a.get('cast', lambda t: {})(tl)
            saved = {k: ES2.CAST[a['style']].get(k) for k in ov}
            ES2.CAST[a['style']].update(ov)
            lay, lim = PG.draw(dict(P), a.get('seed', 0) * 1000 + 700 + (q if getattr(self, 'uns', False) else q // 2))
            if P.get('smear_k') and 'fk' in a:       # smear do braço desenhado no motor (só no desenho mais rápido)
                lay = lay + smear_arm(lim, P, self.actor_pose(a, max(0.0, tl - 1 / 12)))
            if a.get('post'):
                lay = lay + a['post'](lim, P, tl)
            if a.get('pre'):
                lay = a['pre'](lim, P, tl) + lay
            ES2.CAST[a['style']].update(saved)
            al, ppm = self.place(f, XW, a['ZW'], a.get('YW', 0.0))
            z = ppm / PPM
            if a.get('ang'):
                ang = a['ang'](tl)
                if ang:
                    px, py = a.get('pivo', (540.0, G - 330.0))
                    lay = [sif.group([sif.group([sif.group(lay, dx_px=540.0 - px, dy_px=960.0 - py)], angle=ang)], dx_px=px - 540.0, dy_px=py - 960.0)]
            items.append(((a['zs'](tl) if callable(a.get('zs')) else a.get('zs', a['ZW'])), sif.group(lay, desc=a['name'], scale=z, dx_px=al[0] - 540.0, dy_px=al[1] - 960.0 - z * (G - 960.0))))
            info['actors'][a['name']] = dict(lim={k: {j: lim[k][j] for j in ('sh', 'el', 'hand', 'hp', 'foot')} for k in 'RL'}, head=lim['head'],
                                             feet=P['feet'], style=a['style'], XW=XW, ZW=a['ZW'], YW=a.get('YW', 0.0), no_foot=a.get('no_foot', False), al=al, z=z, smear=bool(P.get('smear_k')))
        if self.zfx:
            items += list(self.zfx(f, tl, self))
        items.sort(key=lambda it: it[0])
        if self.fx:
            items += [(99, g) for g in self.fx(f, tl, self, info)]
        return [g for _, g in items], info

    def render(self):
        self.bg()
        rr = RR.Renderer(os.path.join(H, 'cache_' + self.nome), os.path.join(H, 'synfig_tmp'))
        Q = []
        for f in range(self.N):
            lay, info = self.layers_at(f)
            info['png'] = rr.render(sif.canvas(lay), nome='%s_%03d' % (self.nome, f))
            Q.append(info)
        print(rr.finish())
        self.Q = Q
        return Q

    def compose(self):
        global PAP
        if PAP is None:
            PAP = CT.paper()
        enc = RR.Encoder(os.path.join(self.OUT, self.nome + '_mudo.mp4'))
        os.makedirs(os.path.join(self.OUT, 'q'), exist_ok=True)
        for qd in self.Q:
            bg = Image.open(os.path.join(self.BGD, '%04d.jpg' % qd['f'])).convert('RGB')
            if bg.size != (1080, 1920): bg = bg.resize((1080, 1920), Image.LANCZOS)     # fundo do Blender renderizado menor
            ch = Image.open(qd['png']).convert('RGBA')
            if getattr(self, 'luz', None):                 # luz do cenário nos personagens + sombra projetada (luz.py)
                import luz as _LZ
                bg, ch = _LZ.aplicar(bg, ch, self.luz)
            elif RECORTE:
                ch = recorte(ch)
            bg.paste(ch, (0, 0), ch)
            if self.overlay:
                _b0 = np.asarray(bg, np.int16).copy()
                bg = self.overlay(bg, qd['q'] / FPS, qd['f'] / FPS, self, qd) or bg
                qd['ov'] = qd['ov_txt'] if 'ov_txt' in qd else caixas_texto(_b0, np.asarray(bg, np.int16))
            im = Image.fromarray(np.uint8(np.clip(np.asarray(bg, np.float32) * PAP, 0, 255)))
            qd['jpg'] = os.path.join(self.OUT, 'q', '%04d.jpg' % qd['f']); im.save(qd['jpg'], quality=92)
            enc.write(im)
        enc.close()

    # ---------- medidas ----------
    def checks(self):
        res = dict(nome=self.nome)
        # pé: sola desenhada x chão do mundo, só com o pé PARADO (alvo igual ao desenho anterior)
        worst, prev = 0.0, {}
        base = {}
        for qd in self.Q:
            a_ = np.asarray(Image.open(qd['png']).convert('RGBA'))[..., 3]
            for nm, ai in qd['actors'].items():
                if ai.get('no_foot'): continue                     # pé escondido atrás de móvel (juiz na mesa)
                for k in 'RL':
                    key = (nm, k)
                    ft = tuple(ai['feet'][k])
                    if prev.get(key) != ft:
                        base.pop(key, None)
                    prev[key] = ft
                    sx, sy = self.to_screen(qd['f'], dict(XW=ai['XW'], ZW=ai['ZW'], YW=ai.get('YW', 0.0)), ft)
                    if not (0 <= sx < 1080 and 0 <= sy < 1850):          # pé cortado pela borda de baixo: não dá para medir
                        continue
                    col = a_[:, max(0, int(sx - 6)):int(sx + 6)]
                    ys = np.where(col[:min(1920, int(sy + 60))].max(1) > 128)[0]
                    if not len(ys):
                        continue
                    d = (float(ys.max()) - sy) / ai['z']
                    if key not in base:
                        base[key] = d
                    elif qd['f'] not in self.cuts and qd['f'] > 6:
                        worst = max(worst, abs(d - base[key]))
        res['pe_px'] = worst
        # rosto no terço de cima (ator principal)
        if self.main:
            fr = [self.to_screen(qd['f'], dict(XW=qd['actors'][self.main]['XW'], ZW=qd['actors'][self.main]['ZW'], YW=qd['actors'][self.main].get('YW', 0.0)), qd['actors'][self.main]['head'])[1] / 1920.0
                  for qd in self.Q if self.main in qd['actors'] and qd['f'] / FPS >= self.main_t0 and qd['f'] / FPS < getattr(self, 'main_t1', 1e9)]
            res['terco'] = (min(fr), max(fr)) if fr else None
        # borda preta
        bad = 0
        for qd in self.Q:
            g = np.asarray(Image.open(qd['jpg']).convert('L'))
            if faixa_preta(g):
                bad += 1
        res['borda_preta'] = bad
        # salto de pose: maior deslocamento de junta entre desenhos seguidos (em fração da altura do personagem)
        jump, where = 0.0, None
        for a, b in zip(self.Q[::2], self.Q[2::2]):
            if any(c in self.cuts for c in range(a['f'] + 1, b['f'] + 1)):
                continue
            for nm, ai in b['actors'].items():
                pa = a['actors'].get(nm)
                if not pa or ai['smear'] or pa['smear']:
                    continue
                for k in 'RL':
                    for j in ('sh', 'el', 'hand', 'hp'):
                        dd = math.dist(pa['lim'][k][j], ai['lim'][k][j]) / PPM
                        if dd > jump:
                            jump, where = dd, (b['f'], nm, k, j)
                dd = math.dist(pa['head'], ai['head']) / PPM
                if dd > jump:
                    jump, where = dd, (b['f'], nm, 'head')
        res['salto_m'] = jump; res['salto_onde'] = where
        res['enq'] = self.enquadramento()
        json.dump(res, open(os.path.join(self.OUT, 'checagem.json'), 'w'), default=str)
        print(res)
        return res

    def rostos(self, qd):
        out = {}
        for nm, ai in qd['actors'].items():
            cx, cy = self.to_screen(qd['f'], dict(XW=ai['XW'], ZW=ai['ZW'], YW=ai.get('YW', 0.0)), ai['head'])
            r = ES2.CAST[ai['style']].get('body', {}).get('R', 0.128) * PG.S * ai['z']
            out[nm] = (cx - r, cy - 1.05 * r, cx + r, cy + 0.95 * r)
        return out

    def enquadramento(self):
        """Pedido do diretor: (1) caixa de texto x caixa do rosto = zero; (2) Jack inteiro acima dos 22% de baixo (y <= 1498) e dentro do quadro;
        (4) rosto inteiro com margem de 5% (54 px dos lados, 96 px em cima)."""
        r = dict(texto_rosto=0, jack_baixo=0.0, jack_fora=0.0, rosto_margem=0.0, quadros=[])
        for qd in self.Q:
            t = round(qd['f'] / FPS + self.t0, 2)
            R = self.rostos(qd)
            for nm, b in R.items():
                m = max(54 - b[0], b[2] - 1026, 96 - b[1], 0.0)
                if m > 0 and b[2] > 0 and b[0] < 1080:
                    r['rosto_margem'] = max(r['rosto_margem'], round(m)); r['quadros'].append((qd['f'], nm, 'margem', round(m)))
                for tb in qd.get('ov', []):
                    ov = max(0, min(b[2], tb[2]) - max(b[0], tb[0])) * max(0, min(b[3], tb[3]) - max(b[1], tb[1]))
                    if ov > 0:
                        r['texto_rosto'] = max(r['texto_rosto'], int(ov)); r['quadros'].append((qd['f'], nm, 'texto', int(ov)))
            for nm, pi in qd['pigs'].items():
                b = pi.get('box')
                if not b or nm not in ('jack', 'collie'): continue
                lo = b[3] - 1498; fo = max(-b[0], b[2] - 1080, -b[1], 0.0)
                if lo > 0: r['jack_baixo'] = max(r['jack_baixo'], round(lo)); r['quadros'].append((qd['f'], nm, 'baixo', round(lo)))
                if fo > 0: r['jack_fora'] = max(r['jack_fora'], round(fo)); r['quadros'].append((qd['f'], nm, 'fora', round(fo)))
        r['n_quadros_ruins'] = len(set(q[0] for q in r['quadros']))
        r['quadros'] = r['quadros'][:6]
        return r

    def run(self):
        self.render(); self.compose(); return self.checks()


def braco_vivo(a, tl, e, hz=2.0, zeta=0.62, dobra_min=16.0):
    """BRAÇO VIVO (dono, 16/12: 'duro, parece robô'). Vale pra todo personagem com braço por ângulos:
    1) mola: o braço chega ATRASADO no gesto, passa um pouco do ponto e assenta (arrasto + overshoot);
    2) o corpo puxa o braço: pulo/agachada (squash, head_dy) balançam ombro e cotovelo;
    3) respiração: vai e vem lento, fase diferente em cada braço;
    4) cotovelo nunca travado reto (dobra mínima)."""
    fk = a['fk']; sd = a.get('seed', 0)
    w = 2 * math.pi * hz; dt = 1.0 / (FPS * 2)
    n = int(1.0 / dt)
    t0 = max(0.0, tl - n * dt)
    def alvo(t):
        q = AT.pose(fk, max(0.0, t))
        afk = q.get('arm_fk') or e['arm_fk']
        return {k: list(v) for k, v in afk.items()}, q.get('squash', 1.0), q.get('head_dy', 0.0)
    x, sq0, hd0 = alvo(t0)
    v = {k: [0.0, 0.0] for k in x}
    t = t0
    while t < tl - 1e-9:
        tg, sq, hd = alvo(t + dt)
        dsq = (sq - sq0) / dt; dhd = (hd - hd0) / dt; sq0, hd0 = sq, hd
        for k in x:
            if k not in tg: continue
            sg = 1.0 if k == 'R' else -1.0
            for j in (0, 1):
                acc = w * w * (tg[k][j] - x[k][j]) - 2 * zeta * w * v[k][j]
                if j == 0: acc += sg * (-40.0 * dsq + 1.2 * dhd)      # pulo: o ombro abre e volta
                else: acc += sg * (60.0 * dsq)                        # o cotovelo dobra no impacto
                v[k][j] += acc * dt; x[k][j] += v[k][j] * dt
        t += dt
    out = {}
    tt = tl + a.get('t_off', 0.0)
    for k, (sh, el) in x.items():
        sg = 1.0 if k == 'R' else -1.0
        dr = min(55.0, 0.11 * abs(v[k][0]))                 # arrasto: braço rápido -> o antebraço fica pra trás (cotovelo dobra)
        el += math.copysign(dr, el if abs(el) > 1e-3 else sg)
        ph = sd * 1.7 + (0.0 if k == 'R' else 2.1)
        sh += sg * 2.2 * math.sin(2 * math.pi * tt / 3.3 + ph)
        el += sg * 3.0 * math.sin(2 * math.pi * tt / 2.9 + ph + 1.0)
        if abs(el) < dobra_min:
            el = math.copysign(dobra_min, el if abs(el) > 1e-3 else sg)
        out[k] = (sh, el)
    e['arm_fk'] = out


def vida(e, t, seed):
    """Ninguém fica congelado (pedido do diretor): respira (ciclo de 2,6 s), pisca a cada 2-4 s (às vezes duas vezes),
    troca o peso de leve, a cabeça balança e o ombro sobe com a respiração. Valores pequenos: não mudam a pose, só dão vida."""
    ph = seed * 1.7
    b = math.sin(2 * math.pi * t / 2.6 + ph)
    e['squash'] = e.get('squash', 1.0) * (1.0 + 0.010 * b)
    e['shrug'] = e.get('shrug', 0.0) + 3.0 * max(0.0, b)
    e['lean'] = e.get('lean', 0.0) + 1.2 * math.sin(2 * math.pi * t / 4.1 + ph)
    e['hip_tilt'] = e.get('hip_tilt', 0.0) + 1.5 * math.sin(2 * math.pi * t / 5.3 + ph)
    e['htilt'] = e.get('htilt', 0.0) + 2.0 * math.sin(2 * math.pi * t / 3.3 + ph * 0.7)
    e['head_dy'] = e.get('head_dy', 0.0) + 2.0 * b
    # piscada: instantes pseudo-aleatórios por ator, intervalo 2-4 s; 1 em cada 3 é dupla
    k = 0; tb = 0.7 + (seed * 0.37) % 1.3
    while tb < t + 0.2 and k < 200:
        if 0.0 <= t - tb < 0.09 or (k % 3 == 1 and 0.25 <= t - tb < 0.34):
            if not e.get('blink'): e['blink'] = 1.0
            break
        k += 1; tb += 2.0 + ((seed * 7 + k * 13) % 10) / 5.0
    return e


def smear_arm(lim, P, prevP):
    fs = 1 if P.get('th', 0) >= 0 else -1
    L = []
    for k in P.get('arm_fk', {}):
        if k not in prevP.get('arm_fk', {}): continue
        a0, b0 = prevP['arm_fk'][k]; a1, b1 = P['arm_fk'][k]
        if abs(a1 - a0) < 25: continue
        sh = lim[k]['sh']
        hands = [AT.arm_points(sh, (a0 + (a1 - a0) * u, b0 + (b1 - b0) * u), fs, PG.L_ARM[0], PG.L_ARM[1])[1] for u in [i / 8.0 for i in range(9)]]
        rw = 0.028 * PG.S * 0.9
        left, right = [], []
        for n_, (h0, h1) in enumerate(zip(hands, hands[1:])):
            tx, ty = h1[0] - h0[0], h1[1] - h0[1]; tl = math.hypot(tx, ty) or 1
            w_ = rw * ((n_ + 1) / (len(hands) - 1)) ** 1.5
            left.append((h1[0] - ty / tl * w_, h1[1] + tx / tl * w_)); right.append((h1[0] + ty / tl * w_, h1[1] - tx / tl * w_))
        poly = [hands[0]] + left + right[::-1]
        if ES2.CC.get('sleeve_f', 0.4) > 0.6:
            continue                                         # manga comprida: sem smear (lia como terceiro braço)
        L.append(PG.region(poly, ES2.SKIN, desc='smear_braco'))
        L.append(PG.outline(poly, ES2.LINE, 0.0035 * PG.S, loop=True, desc='smear_contorno'))
        for f in (0.70, 1.18):
            pts = [(sh[0] + (h[0] - sh[0]) * f, sh[1] + (h[1] - sh[1]) * f) for h in hands[2:-1]]
            L.append(PG.outline(pts, ES2.LINE, 0.0035 * PG.S, desc='smear_linha'))
    return L


import re as _re
_PT = _re.compile(r'<point><vector><x>([-\d.]+)</x><y>([-\d.]+)</y>')


def caixas_texto(a0, a1):
    """Caixas do que o overlay desenhou (rótulos, carimbos, relógio): diferença de pixel, agrupada."""
    from scipy import ndimage
    m = np.abs(a1 - a0).max(2) > 30
    if not m.any(): return []
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=12))
    out = []
    for sl in ndimage.find_objects(lab):
        y, x = sl
        if (y.stop - y.start) * (x.stop - x.start) > 2500:
            out.append((x.start, y.start, x.stop, y.stop))
    return out


def faixa_preta(g):
    """Faixa preta = cenário sem cobrir o quadro: as 4 primeiras colunas/linhas da borda TODAS pretas em mais de 15% da borda.
    (Um contorno de tinta cruzando a borda não conta.)"""
    ed = [g[:, :4].max(1), g[:, -4:].max(1), g[:4, :].max(0), g[-4:, :].max(0)]
    return any((e < 12).mean() > 0.15 for e in ed)


# ---------- utilidades de efeitos 2D (PIL) ----------
def stamp_text(im, txt, cx, cy, size, k, color=(196, 40, 40), rot=-6, box=True, bg=None):
    """Carimbo que bate: escala 1,7 -> 1 em 0,12 s, com tinta falhada."""
    if k <= 0:
        return
    sc = 1.0 + 0.7 * max(0.0, 1 - k / 0.12) ** 2
    f = font(size)
    w = int(ImageDraw.Draw(im).textlength(txt, font=f)) + 80
    L = Image.new('RGBA', (w, size + 80), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    if bg:
        dl.rounded_rectangle((8, 8, w - 8, size + 72), 22, fill=bg + (255,))
    if box:
        dl.rounded_rectangle((8, 8, w - 8, size + 72), 22, outline=color + (235,), width=max(6, size // 12))
    dl.text((w / 2, (size + 80) / 2), txt, font=f, fill=color + (235,), anchor='mm')
    L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    # CARIMBO SEMPRE INTEIRO NA TELA (regra geral, 16/12): o carimbo assentado cabe em 980 px de largura
    # (50 px de margem de cada lado) e, durante a batida, nunca passa da largura do quadro.
    W = im.width
    fit = min(1.0, (W - 100) / L.width)
    sc = min(sc * fit, W / L.width)
    L = L.resize((max(1, int(L.width * sc)), max(1, int(L.height * sc))), Image.BICUBIC)
    cx = min(max(cx, L.width / 2), W - L.width / 2)          # centro empurrado pra dentro se precisar
    a = np.asarray(L).copy(); rng = np.random.default_rng(len(txt))
    if not bg:
        a[..., 3] = (a[..., 3] * (rng.random(a.shape[:2]) > 0.08)).astype(np.uint8)
    L = Image.fromarray(a)
    im.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)


def label(im, txt, cx, cy, size, n_letters=None, fill=(40, 30, 25), bg=(250, 244, 226)):
    d = ImageDraw.Draw(im); f = font(size)
    s = txt if n_letters is None else txt[:max(0, n_letters)]
    if not s:
        return
    w = d.textlength(s, font=f)                       # a tarja cresce junto com as letras (nunca fica barra vazia)
    x0, y0 = cx - w / 2, cy - size / 2
    d.rounded_rectangle((x0 - 24, y0 - 16, x0 + w + 24, y0 + size + 20), 14, fill=bg, outline=(40, 30, 25), width=6)
    d.text((x0, y0), s, font=f, fill=fill)


def comic(im, txt, cx, cy, size, k, col=(255, 214, 40)):
    """Onomatopeia de quadrinho (PÁ!): estrela de pontas + texto, com pulo de escala."""
    if k <= 0:
        return
    sc = 1.0 + 0.5 * max(0.0, 1 - k / 0.10)
    r = size * 1.25 * sc
    L = Image.new('RGBA', (int(3 * r), int(3 * r)), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    c = 1.5 * r
    pts = [(c + (r if i % 2 == 0 else r * 0.62) * math.cos(math.pi * i / 9), c + (r if i % 2 == 0 else r * 0.62) * 0.8 * math.sin(math.pi * i / 9)) for i in range(18)]
    dl.polygon(pts, fill=col + (255,), outline=(30, 20, 20, 255)); dl.line(pts + [pts[0]], fill=(30, 20, 20, 255), width=10)
    f = font(int(size * sc))
    dl.text((c, c), txt, font=f, fill=(200, 30, 30, 255), anchor='mm', stroke_width=8, stroke_fill=(30, 20, 20, 255))
    im.paste(L, (int(cx - c), int(cy - c)), L)


def clone_style(src, new, **cast):
    """Novo personagem a partir de outro (mesma roupa/corpo), com mudanças no rosto/cabelo (ex.: soldados)."""
    import copy, estilos as ES
    for mod, name in ((ES, 'STYLE'), (ES2, 'CAST'), (corpo_v3, 'TIPO'), (cabelo_v3, 'SPEC'), (cabeca_antiga, 'GAPS'), (corpo_v5, 'PROP'), (corpo_v5, 'BELT')):
        d = getattr(mod, name)
        if src in d:
            d[new] = copy.deepcopy(d[src])
    hair_from = cast.pop('hair_from', None)
    if hair_from:
        cabelo_v3.SPEC[new] = copy.deepcopy(cabelo_v3.SPEC[hair_from])
    ES2.CAST[new].update(cast)
    if src in corpo_v5.FARDA:
        corpo_v5.FARDA = tuple(corpo_v5.FARDA) + (new,)


clone_style('pickett', 'soldado1', hair_from='cutlar', beard='none', stache_kind='none', hairdo='cap', hair='#2a1a10', skin='#f0b890', skin_sh='#d49870', fringe_flip=False)
clone_style('pickett', 'soldado2', hair_from='griffin', beard='stubble', stache_kind='brush', stache='#7a5030', hairdo='cap', hair='#7a5030', skin='#c88a62', skin_sh='#a86c48', fringe_flip=False)
