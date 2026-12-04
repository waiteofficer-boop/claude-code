"""Posições na frente do correio de Woolwich (cena 0) e poses comuns."""
import jk_base as B
import plano_gen as PGN
G = PGN.G
CAO = dict(X=1.42, Z=-2.02)                  # o cantinho do Jack, à direita da porta
HAD = dict(XW=0.78, ZW=-2.30)                # o carteiro chega da porta e se abaixa para o cachorro
FEET = {'R': (500.0, G), 'L': (585.0, G)}
BAIXA = {'R': (55.0, 70.0), 'L': (45.0, 80.0)}   # braços para frente e para baixo (mãos no cachorro), cotovelos para fora


def cam_padrao(tl, dur, x=1.02, z0=4.4, dz=0.4):
    k = PGN.ease(tl / dur)
    return dict(pos=[x, 1.18, -2.35 + z0 - dz * k], look=[x, 0.86, -2.35])


def had(fk, seed=2, **k):
    d = dict(name='haddock', style='haddock', XW=HAD['XW'], ZW=HAD['ZW'], fk=fk, feet=FEET, seed=seed, post=B.bolsa)
    d.update(k); return d
