"""A1 (0,00-5,80) GANCHO: "Em mil oitocentos e setenta e cinco, um homem foi condenado por xingar alguém... NUMA ABÓBORA!"
PRINCÍPIOS: ANTECIPAÇÃO (encolhe antes do "condenado"); ARCO (o braço sobe girando no ombro e bate o martelo imaginário);
SQUASH & STRETCH (a abóbora cai do céu nos braços dele e achata); TIMING (segura 3 desenhos olhando a abóbora);
EXAGERO (olho salta no "ABÓBORA", sem deixar dois pares); APELO (pose aberta, cotovelos para fora)."""
import ab_base as B
import plano_gen as PGN
import atua as AT

G = PGN.G
T0, T1 = 0.0, 5.80
XE, ZE = 0.0, 1.8
FEET = {'R': (540.0 - 74.0, G), 'L': (540.0 + 44.0, G)}
HOLD = {'R': (38.0, 62.0), 'L': (38.0, 62.0)}
KEYS = AT.filled([
    (0.00, B.elad_base(arm_fk={'R': (-20.0, 105.0), 'L': (4.0, 14.0)}, hand_shape={'R': 'open', 'L': 'lado'}, lean=5.0, htilt=-3.0)),
    (1.30, dict(arm_fk={'R': (-17.0, 100.0), 'L': (4.0, 15.0)}, lean=4.0)),
    (1.90, dict(squash=0.95, head_dy=14.0, arm_fk={'R': (-40.0, 30.0), 'L': (2.0, 18.0)}, hand_shape={'R': 'fist', 'L': 'lado'})),       # antecipa
    (2.08, dict(squash=1.04, head_dy=-4.0, arm_fk={'R': (-150.0, 40.0), 'L': (2.0, 18.0)}, expr='angry', brow_up=-0.2)),                 # "condenado": martelo no ar
    (2.38, dict(squash=0.97, arm_fk={'R': (-60.0, 70.0), 'L': (2.0, 18.0)})),                                                          # bate
    (2.55, dict(squash=1.0, arm_fk={'R': (-70.0, 72.0), 'L': (2.0, 18.0)})),
    (3.10, dict(arm_fk={'R': (-90.0, 40.0), 'L': (2.0, 18.0)}, expr='angry', teeth='grit')),                                           # "xingar": punho chacoalhando
    (3.25, dict(arm_fk={'R': (-100.0, 50.0), 'L': (2.0, 18.0)})),
    (3.40, dict(arm_fk={'R': (-90.0, 40.0), 'L': (2.0, 18.0)})),
    (3.55, dict(arm_fk={'R': (-30.0, 55.0), 'L': (20.0, 40.0)})),
    (3.70, dict(expr='neutral', teeth=None, arm_fk=dict(HOLD), hand_shape={'R': 'open', 'L': 'open'}, look=(0.0, -0.8), brow_up=0.3)),   # olha para cima: vem coisa
    (4.10, dict(look=(0.0, 0.4))),
    (4.22, dict(squash=0.88, head_dy=18.0, arm_fk={'R': (30.0, 70.0), 'L': (30.0, 70.0)})),                                              # PLOFT: recebe a abóbora
    (4.36, dict(squash=1.02, head_dy=0.0, arm_fk=dict(HOLD))),
    (4.48, dict(squash=1.12, head_dy=-26.0, expr='shock', mouth='BIG', look=(0.0, 0.5))),                                             # "ABÓBORA": take
    (4.70, dict(squash=1.05, head_dy=-12.0)),
    (5.80, dict(squash=1.03)),
])


def extra(tl, e):
    i = int(round(tl * 12)); d = {}
    if i in (24, 25): d['smear_k'] = True
    if i in (54, 55): d.update(pop=1.0, pop_st=0.55, spike=0.8)
    elif i in (56, 57): d.update(pop=0.6, pop_st=0.75, spike=0.6)
    elif i >= 58: d.update(eye_sq=0.2, spike=0.4)
    return d


def abo_state(tl):
    t = tl + T0
    if t < 3.95:
        return dict(X=XE, Z=ZE + 0.35, Y=8.0, cresce=1.0, txt=1.0, estica=0.6)
    if t < 4.22:
        return dict(X=XE, Z=ZE + 0.35, Y=0.95 + (4.22 - t) * 20.0, cresce=1.0, txt=1.0, estica=0.6, sq=-0.25)
    sq = 0.45 if t < 4.34 else (-0.1 if t < 4.46 else 0.0)
    return dict(X=XE + 0.05, Z=ZE + 0.35, Y=0.92 + (0.0 if t < 4.48 else 0.12), cresce=1.0, txt=1.0, estica=0.6, sq=sq)


def cam(tl):
    return dict(pos=[0.0, 1.36, ZE + 2.3], look=[0.05, 1.10, ZE])           # mesmo enquadramento do último quadro (loop)


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if 0.05 <= t < 3.9: PGN.stamp_text(im, '1875', 540, 1250, 120, t - 0.05, rot=-5, bg=(250, 244, 226))
    if 2.38 <= t < 2.9: PGN.comic(im, 'TOC!', 240, 420, 86, t - 2.38)
    if 4.22 <= t < 4.8: PGN.comic(im, 'PLOFT!', 820, 420, 90, t - 4.22)
    return im


SHOT = PGN.Shot('a01', 0, T0, T1, cam, main='elad', pigs=[B.abo('abobora', abo_state)],
                actors=[dict(name='elad', style='elad', XW=XE, ZW=ZE, fk=KEYS, feet=FEET, seed=1, talk=True, extra=extra)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
