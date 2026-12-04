"""J7 (22,80-27,60): "Todo dia, o Jack fazia a ronda inteira com o carteiro. Quase cinco quilômetros."
PRINCÍPIOS: ANDAR (ciclo clássico: contato, descida, passagem, subida; o braço balança contra a perna); ARCOS (a cabeça sobe e desce em arco);
OVERLAP (a bolsa balança depois do corpo; as orelhas e o rabo do Jack também); ENCENAÇÃO (câmera acompanha de lado: os dois lado a lado);
TIMING (o Jack trota no dobro do ritmo do carteiro, pernas curtas); AÇÃO SECUNDÁRIA (o carteiro segura uma carta; o Jack olha para ele)."""
import math
import jk_base as B
import plano_gen as PGN
import atua as AT

T0, T1 = 22.80, 27.60
EX, XW = B.andar('haddock', 90.0, -2.2)
ZH = 0.2
KH = AT.filled([(0.0, B.base(90.0, expr='happy', eye_arc='up', look=(0.0, 0.0))), (1.40, dict(expr='neutral', eye_arc=None, look=(0.3, 0.6), htilt=6.0)),
                (2.20, dict(look=(0.0, 0.0), htilt=0.0, expr='happy', teeth='grin')), (4.80, dict())])


def st(tl):
    return dict(X=XW(tl) + 0.55, Z=ZH + 0.45, th=80.0, pose='trote', fase=tl * 3.0, feliz=0.6, orelha=0.7, olhar=(-0.3, 0.6) if 1.4 < tl < 2.6 else (0.3, 0.0),
                lingua=True, boca=0.5, rabo=tl * 3.0)


def cam(tl):
    x = XW(tl) + 0.22
    return dict(pos=[x, 1.05, ZH + 3.9], look=[x, 0.85, ZH])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if 22.84 <= t < 26.3: PGN.label(im, 'TODO DIA, A RONDA', 540, 1770, 58, int((t - 22.84) / 0.04))
    if t >= 26.36: PGN.stamp_text(im, '~5 KM', 540, 1770, 130, t - 26.36, rot=-5, bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j07', 1, T0, T1, B.fix(cam, 43, -0.1), main='haddock', pigs=[B.jack('jack', st)],
                actors=[dict(name='haddock', style='haddock', XW=XW, ZW=ZH, fk=KH, feet={'R': (500.0, PGN.G), 'L': (585.0, PGN.G)}, seed=7, extra=EX,
                             post=lambda lim, P, tl: B.bolsa(lim, P, tl) + B.carta(lim, P, tl, 'L'))], overlay=over)
if __name__ == '__main__':
    SHOT.run()
