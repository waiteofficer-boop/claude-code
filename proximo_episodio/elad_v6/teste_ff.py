"""TESTE QUADRO A QUADRO do Elad (antigo): 5,6 s = 68 desenhos (12/s), CADA DESENHO ESCRITO À MÃO numa tabela.
Nada de interpolação: cada desenho tem a sua pose, a sua deformação (cabeça estica/amassa, corpo achata), o traço treme
(boil) e os desenhos rápidos ganham rastro (smear). Fala o gancho já gravado; aponta, encolhe, TAKE com olho saltando, ri."""
import jk_base as B
import plano_gen as PGN
import atua as AT

G = PGN.G
T0, T1 = 0.0, 5.6
XE, ZE = 0.25, 1.4
FEET = {'R': (540.0 - 60.0, G), 'L': (540.0 + 50.0, G)}
BASE = B.elad_base(th=20.0, hth=16.0, arm_fk={'R': (20.0, 40.0), 'L': (6.0, 14.0)}, hand_shape={'R': 'relax', 'L': 'relax'}, expr='happy', htilt=-3.0)
KEYS = AT.filled([(0.0, dict(BASE)), (T1, dict())])

# ----------------------------------------------------------------- a tabela: 1 linha = 1 desenho (1/12 s)
# R/L = braço (ombro, cotovelo); sq = corpo; hx = cabeça (sx, sy_top, sy_bot); dy = cabeça desce(+)/sobe(-); tl = inclina; ex = expressão
D = {}
def d(i, **k):
    D[i] = k

#            braço direito        braço esquerdo        corpo   cabeça (sx, topo, base)   extras
d(0,  R=(20, 40),    L=(6, 14),    sq=1.00, hx=(1.00, 1.00, 1.00), dy=0,   tl=-3, lean=2)
d(1,  R=(-5, 50),    L=(10, 22),   sq=0.98, hx=(1.03, 0.97, 1.00), dy=3,   tl=-5, lean=4)       # pega impulso
d(2,  R=(-50, 55),   L=(16, 34),   sq=1.03, hx=(0.97, 1.05, 1.00), dy=-2,  tl=-6, lean=6)
d(3,  R=(-95, 45),   L=(22, 50),   sq=1.05, hx=(0.95, 1.08, 1.02), dy=-4,  tl=-7, lean=6, smear=True)   # braço voando: rastro
d(4,  R=(-150, 18),  L=(28, 64),   sq=1.04, hx=(0.97, 1.06, 1.00), dy=-3,  tl=-9, lean=5, point=True)
d(5,  R=(-168, 6),   L=(30, 70),   sq=1.06, hx=(0.95, 1.09, 1.02), dy=-5,  tl=-10, lean=5, point=True)  # passa do ponto
d(6,  R=(-150, 24),  L=(30, 70),   sq=1.01, hx=(1.01, 1.01, 1.00), dy=-1,  tl=-8, lean=4, point=True)   # volta
d(7,  R=(-144, 28),  L=(30, 72),   sq=1.00, hx=(1.00, 1.00, 1.00), dy=0,   tl=-8, lean=4, point=True)   # assenta
for j, i in enumerate(range(8, 14)):                       # "pagou": o dedo bate o ritmo, a cabeça acompanha (cada desenho diferente)
    up = j % 2 == 0
    d(i, R=(-144 + (6 if up else -4), 28 - (8 if up else -4)), L=(30, 72), sq=1.01 if up else 0.99,
      hx=(0.99, 1.02, 1.0) if up else (1.02, 0.98, 1.0), dy=-2 if up else 2, tl=-8 + (2 if up else -1), lean=4, point=True, look=(0.5, 0.6))
for j, i in enumerate(range(14, 22)):                      # "curativo...": baixa o braço em arco, olha pra câmera
    k = (j + 1) / 8
    k = k * k * (3 - 2 * k)
    d(i, R=(-144 + 104 * k, 28 + 52 * k), L=(30 - 10 * k, 72 - 12 * k), sq=1.0, hx=(1.0, 1.0, 1.0), dy=0, tl=-8 + 14 * k, lean=4 - 3 * k,
      point=j < 4, look=(0.5 * (1 - k), 0.6 * (1 - k)))
d(22, R=(-20, 85),   L=(20, 85),   sq=0.95, hx=(1.06, 0.94, 0.98), dy=8,   tl=4, lean=0, fist=True)       # antecipação: encolhe
d(23, R=(-30, 95),   L=(30, 95),   sq=0.92, hx=(1.10, 0.89, 0.96), dy=13,  tl=3, lean=0, fist=True)
d(24, R=(-32, 98),   L=(32, 98),   sq=0.91, hx=(1.11, 0.88, 0.96), dy=14,  tl=3, lean=0, fist=True, ex='suspicious')   # segura o encolhido
d(25, R=(-50, 20),   L=(50, 20),   sq=1.12, hx=(0.84, 1.26, 1.06), dy=-10, tl=0, lean=0, smear=True, ex='shock')        # ESTICA (rastro)
d(26, R=(-56, -34),  L=(56, 34),   sq=1.13, hx=(0.86, 1.30, 1.10), dy=-12, tl=0, lean=0, open_=True, ex='shock', pop=0.75, spike=1.0)   # TAKE
d(27, R=(-58, -38),  L=(58, 38),   sq=1.15, hx=(0.85, 1.32, 1.10), dy=-13, tl=0, lean=0, open_=True, ex='shock', pop=0.95, spike=1.0)   # passa do ponto
d(28, R=(-54, -30),  L=(54, 30),   sq=0.96, hx=(1.08, 0.93, 0.98), dy=4,   tl=0, lean=0, open_=True, ex='shock', pop=0.55, spike=0.8)   # amassa na volta
d(29, R=(-55, -32),  L=(55, 32),   sq=1.04, hx=(0.97, 1.06, 1.02), dy=-3,  tl=0, lean=0, open_=True, ex='shock', pop=0.25, spike=0.6)
d(30, R=(-54, -30),  L=(54, 30),   sq=1.00, hx=(1.0, 1.0, 1.0),    dy=0,   tl=0, lean=0, open_=True, ex='shock', spike=0.5)
for j, i in enumerate(range(31, 41)):                      # "TREZE ANOS": tremendo de espanto, cada desenho um tremido diferente
    tr = (3, -2, 2, -3, 1, -2, 3, -1, 2, -2)[j]
    d(i, R=(-54 + tr, -30 + tr), L=(54 - tr, 30 - tr), sq=1.0 + 0.01 * tr, hx=(1.0 - 0.01 * tr, 1.0 + 0.012 * tr, 1.0), dy=0, tl=tr,
      lean=0, open_=True, ex='shock', spike=0.5 - 0.04 * j)
for j, i in enumerate(range(41, 47)):                      # relaxa: abaixa os braços até o peito, vira sorriso
    k = (j + 1) / 6
    d(i, R=(-54 + 84 * k, -30 + 130 * k), L=(54 - 24 * k, 30 + 70 * k), sq=1.0, hx=(1.0, 1.0, 1.0), dy=0, tl=6 * k, lean=0, fist=k > 0.5, ex='happy')
for j, i in enumerate(range(47, 62)):                      # RI: cada desenho um tranco diferente (cabeça, ombros e corpo)
    ph = j % 3
    a = (1.0, -0.6, 0.3)[ph] * (1 - j / 20)
    d(i, R=(30 + 6 * a, 100 - 8 * a), L=(30 - 6 * a, 100 + 8 * a), sq=1.0 + 0.04 * a, hx=(1.0 - 0.05 * a, 1.0 + 0.06 * a, 1.0 - 0.02 * a),
      dy=-6 * a, tl=8 * a, lean=0, fist=True, ex='happy', laugh=True, shrug=14 if a > 0 else 0)
for j, i in enumerate(range(62, 68)):                      # para de rir, pisca e olha pra câmera
    d(i, R=(30, 100), L=(30, 100), sq=1.0, hx=(1.0, 1.0, 1.0), dy=0, tl=(4, 3, 2, 2, 1, 0)[j], lean=0, fist=True, ex='happy',
      blink=1.0 if j in (2, 3) else 0.0, look=(0.0, 0.0))


def extra(tl, e):
    i = min(67, max(0, int(round(tl * 12))))
    k = D[i]
    hs = {'R': 'point' if k.get('point') else ('fist' if k.get('fist') else ('open' if k.get('open_') else 'relax')),
          'L': 'fist' if k.get('fist') else ('open' if k.get('open_') else 'relax')}
    o = dict(arm_fk={'R': tuple(map(float, k['R'])), 'L': tuple(map(float, k['L']))}, hand_shape=hs, squash=k['sq'],
             xf=dict(sx=k['hx'][0], sy_top=k['hx'][1], sy_bot=k['hx'][2]), head_dy=float(k['dy']), htilt=float(k['tl']),
             lean=float(k.get('lean', 0)), expr=k.get('ex', 'happy'), boil=3.2, look=k.get('look', (0.0, 0.0)),
             spike=k.get('spike', 0.0), pop=k.get('pop', 0.0), blink=k.get('blink', 0.0), shrug=float(k.get('shrug', 0)))
    if k.get('laugh'):
        o.update(eye_arc='up', teeth='grin')
    if k.get('smear'):
        o['smear_k'] = True
    return o


def cam(tl):
    k = PGN.ease(min(1.0, tl / 2.0))
    k2 = PGN.ease(max(0.0, (tl - 2.0) / 3.6))
    return dict(pos=[0.30 + 0.10 * (1 - k) - 0.06 * k2, 1.00, ZE + 3.5 + 0.8 * (1 - k) - 0.45 * k2], look=[0.30 - 0.04 * k2, 0.82, ZE])


def over(im, tq, tf, shot, qd):
    if tq >= 2.12: PGN.stamp_text(im, '13 ANOS', 540, 1770, 130, tq - 2.12, rot=-5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('teste_ff', 0, T0, T1, B.fix(cam, 49, -0.10), main='elad',
                actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=KEYS, feet=FEET, seed=1, talk=True, extra=extra)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
