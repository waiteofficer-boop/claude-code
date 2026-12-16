"""OPERADOR DE CÂMERA (dono, 16/12: 'um produtor de câmera que segue os movimentos').
Embrulha a câmera de um plano e faz o que um operador faz de verdade:
- SEGUE o personagem: mantém a cabeça no terço de cima (headroom) e dá espaço na frente pra onde ele olha (lead room);
- com ATRASO de operador (mola amortecida): o personagem pula, a câmera vai atrás e assenta, sem tranco;
- câmera na mão (opcional): micro-balanço lento, como um operador segurando;
- só começa a seguir a partir de 'desde' (ex.: depois de um voo aéreo) e entra suave.
uso: cam = operador(camk([...]), alvo=lambda tl: (X, Y, Z), olhar=lambda tl: th)"""
import math


def _norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / l for c in v]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def projeta(c, P, aspect=9 / 16):
    """posição na tela (0..1, 0..1) de um ponto do mundo, e a profundidade"""
    f = _norm([l - p for l, p in zip(c['look'], c['pos'])])
    r = _norm(_cross(f, [0, 1, 0])); u = _cross(r, f)
    d = [a - b for a, b in zip(P, c['pos'])]
    z = _dot(d, f)
    if z <= 0.05: return None
    tv = math.tan(math.radians(c.get('fov', 40)) / 2); th = tv * aspect
    return 0.5 + 0.5 * _dot(d, r) / (z * th), 0.5 - 0.5 * _dot(d, u) / (z * tv), z, (f, r, u, tv, th)


def operador(cam, alvo, olhar=None, terco=0.36, lead=0.07, desde=0.0, entra=0.6, hz=1.6, zeta=0.9, mao=1.0, fps=24, max_dist=40.0):
    w = 2 * math.pi * hz
    memo = {}

    def sim(tl):
        """estado da mola de enquadramento no tempo tl (simula do começo: determinístico)"""
        n = int(round(tl * fps))
        if n in memo: return memo[n]
        x = [0.0, 0.0]; v = [0.0, 0.0]; dt = 1.0 / fps
        for i in range(n + 1):
            t = i * dt
            c = cam(t); pr = projeta(c, alvo(t))
            tgt = [0.0, 0.0]
            if pr and pr[2] < max_dist and t >= desde:
                sx, sy, z, (f, r, u, tv, th_) = pr
                lx = 0.0
                if olhar:
                    a = olhar(t) or 0.0
                    lx = -lead * max(-1.0, min(1.0, a / 60.0))      # olha pra direita -> sobra espaço à direita
                ex, ey = sx - (0.5 + lx), sy - terco
                k = min(1.0, (t - desde) / max(entra, 1e-3))
                tgt = [math.atan(ex * 2 * th_) * k, math.atan(ey * 2 * tv) * k]
            for j in (0, 1):
                acc = w * w * (tgt[j] - x[j]) - 2 * zeta * w * v[j]
                v[j] += acc * dt; x[j] += v[j] * dt
            memo[i] = list(x)
        return memo[n]

    def c(tl):
        base = cam(tl)
        ax, ay = sim(tl)
        pos, look = list(base['pos']), list(base['look'])
        f = _norm([l - p for l, p in zip(look, pos)]); r = _norm(_cross(f, [0, 1, 0])); u = _cross(r, f)
        D = math.sqrt(sum((l - p) ** 2 for l, p in zip(look, pos)))
        look = [l + r[i] * D * math.tan(ax) - u[i] * D * math.tan(ay) for i, l in enumerate(look)]
        if mao:                                               # câmera na mão: balanço lento e pequeno
            s = mao * 0.012
            pos = [pos[0] + s * (math.sin(tl * 1.3) + 0.5 * math.sin(tl * 3.1 + 1)), pos[1] + s * 0.7 * math.sin(tl * 1.7 + 2), pos[2]]
            look = [look[0] + s * 1.5 * math.sin(tl * 0.9 + 3), look[1] + s * math.sin(tl * 1.1 + 4), look[2]]
        out = dict(base); out['pos'] = pos; out['look'] = look
        return out
    return c


def trilho(keys, suave_ini=True, suave_fim=True):
    """TRILHO DE CÂMERA FLUIDO (dono, 16/12: 'o movimento de câmera não tá fluido').
    O camk antigo freava e acelerava em CADA ponto-chave (anda-e-para). Aqui a câmera corre numa curva contínua
    (Catmull-Rom) por todos os pontos, com velocidade contínua; só começa e termina macio.
    keys: [(t, pos, look, fov), ...]"""
    T = [k[0] for k in keys]
    def cr(p0, p1, p2, p3, u):
        return [0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3)]
    def at(tt):
        n = len(keys)
        if n == 1: return dict(pos=list(keys[0][1]), look=list(keys[0][2]), fov=keys[0][3])
        tt = max(T[0], min(T[-1], tt))
        i = max(0, min(n - 2, max(j for j in range(n) if T[j] <= tt)))
        u = (tt - T[i]) / ((T[i + 1] - T[i]) or 1)
        g = lambda j: keys[max(0, min(n - 1, j))]
        P = [list(g(j)[1]) + list(g(j)[2]) + [g(j)[3]] for j in (i - 1, i, i + 1, i + 2)]
        v = cr(*P, u)
        return dict(pos=v[0:3], look=v[3:6], fov=v[6])
    T0, T1 = T[0], T[-1]
    def c(tl):
        k = (tl - T0) / ((T1 - T0) or 1); k = max(0.0, min(1.0, k))
        # reparametriza o tempo: só o começo e o fim são macios (sem frear no meio)
        e = k
        if suave_ini and suave_fim: e = k - math.sin(2 * math.pi * k) / (2 * math.pi) * 0.35
        elif suave_ini: e = 1 - (1 - k) ** 1.0 if k > 0.3 else k * k / 0.6
        return at(T0 + e * (T1 - T0))
    return c
