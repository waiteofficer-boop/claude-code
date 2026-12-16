"""CÂMERA QUE SEGUE O OLHAR (padrão do canal desde 08/12). Curvas e os 4 movimentos, prontos para os planos (dict pos/look/fov por tl).
Todo movimento rápido começa 3-6 quadros ANTES da palavra que o motiva e termina em creep quase parado."""
import math
FPS = 24
ANTES = 4 / FPS                       # o movimento nasce 4 quadros antes da palavra


def ease_out(k):                      # sai a toda e freia
    k = max(0.0, min(1.0, k)); return 1 - (1 - k) ** 3


def ease_snap(k):                     # snap: chega quase toda nos primeiros 40% e assenta
    k = max(0.0, min(1.0, k)); return 1 - (1 - k) ** 5


def lerp3(a, b, k): return [a[i] + (b[i] - a[i]) * k for i in range(3)]


def gancho_contra_plongee(rosto, t0, dur=4.0, dist=1.1, alt_peito=None):
    """1) câmera na altura do peito, colada no rosto, olhando pra cima; creep FOV 40 -> 37"""
    rx, ry, rz = rosto
    hy = alt_peito if alt_peito is not None else ry - 0.45
    def cam(t):
        k = max(0.0, min(1.0, (t - t0) / dur))
        return dict(pos=[rx + 0.05, hy, rz + dist - 0.08 * k], look=[rx, ry + 0.05, rz], fov=40.0 - 3.0 * k)
    return cam


def viagem_olhar(c0, alvo_pos, alvo_look, t_palavra, viagem=0.5, creep=0.5):
    """2) na palavra, viagem lateral rápida (ease-out) até o que o personagem olha; depois creep"""
    ts = t_palavra - ANTES
    def cam(t):
        if t < ts:
            return c0(t)
        a = c0(ts); k = ease_out((t - ts) / viagem)
        d = dict(pos=lerp3(a['pos'], alvo_pos, k), look=lerp3(a['look'], alvo_look, k), fov=a.get('fov', 40.0) + (38.0 - a.get('fov', 40.0)) * k)
        if t > ts + viagem:                           # assenta: creep de 3 cm pra frente
            kc = min(1.0, (t - ts - viagem) / creep)
            v = [alvo_look[i] - alvo_pos[i] for i in range(3)]; n = math.sqrt(sum(x * x for x in v)) or 1
            d['pos'] = [alvo_pos[i] + v[i] / n * 0.03 * kc for i in range(3)]
        return d
    return cam


def grua(centro, t0, alto=11.0, baixo=3.0, dist=7.0, desce=0.85):
    """3) corte pra geral alto (~11 m) que desce em 0,85 s (ease-out) até ~3 m e fica em creep"""
    cx, cy, cz = centro
    def cam(t):
        k = ease_out((t - t0) / desce)
        y = alto + (baixo - alto) * k
        creep = 0.04 * max(0.0, t - t0 - desce)
        return dict(pos=[cx, y, cz + dist - creep], look=[cx, cy + 0.6 * (1 - k), cz], fov=46.0)
    return cam


def contraplano_ombro(cabeca_centro, olhar_dir, t0, quem_fala=None, t_fala=None, alt=6.0, atras=1.2, snap=0.35):
    """4) câmera alta atrás da cabeça do centro de interesse (a cabeça só emoldura embaixo); na fala, snap 3/4 no rosto de quem fala"""
    hx, hy, hz = cabeca_centro; dx, dz = olhar_dir
    n = math.hypot(dx, dz) or 1.0; dx, dz = dx / n, dz / n
    base = dict(pos=[hx - dx * atras, alt, hz - dz * atras], look=[hx + dx * 4.0, hy + 0.5, hz + dz * 4.0], fov=44.0)
    def cam(t):
        if quem_fala is None or t_fala is None or t < t_fala - ANTES:
            return dict(base)
        fx, fy, fz = quem_fala
        alvo_pos = [fx - dx * 1.4 + dz * 0.9, fy + 0.15, fz - dz * 1.4 - dx * 0.9]    # 3/4, nunca a pino
        k = ease_snap((t - (t_fala - ANTES)) / snap)
        return dict(pos=lerp3(base['pos'], alvo_pos, k), look=lerp3(base['look'], [fx, fy + 0.10, fz], k), fov=44.0 - 6.0 * k)
    return cam
