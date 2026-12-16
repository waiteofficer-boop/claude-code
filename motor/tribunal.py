"""Tribunal: posições e poses-base comuns aos planos A7-A10."""
import ab_base as B
import plano_gen as PGN
G = PGN.G
JUIZ = dict(XW=0.0, ZW=-2.45, YW=0.45); BERN = dict(XW=-0.75, ZW=0.55); ADV = dict(XW=0.85, ZW=0.55)
TEST = dict(XW=-2.2, ZW=-0.45); REU = dict(XW=2.3, ZW=-0.45)
FEET = {'R': (500.0, G), 'L': (580.0, G)}
CROSS = {'R': (12.0, 96.0), 'L': (12.0, 96.0)}            # braços cruzados na frente da barriga


def ator(name, style, pos, fk, seed, **k):
    d = dict(name=name, style=style, XW=pos['XW'], ZW=pos['ZW'], YW=pos.get('YW', 0.0), fk=fk, feet=FEET, seed=seed)
    if style in ('juiz', 'advogado'): d['post'] = B.rabat
    if name == 'juiz': d['no_foot'] = True
    d.update(k); return d


import sif, personagem as PG
MOVEIS = [('mesa', -2.2, 2.2, 1.2, -2.0, '#6a4228', 0), ('testemunha', -3.0, -1.4, 1.07, -0.2, '#7a4e30', 0), ('reu', 1.5, 3.1, 1.07, -0.2, '#7a4e30', 1)]


def moveis(f, tl, shot):
    """frentes da mesa do juiz, do banco das testemunhas e do banco dos réus (com grade), na profundidade certa"""
    out = []
    for nm, x0, x1, h, z, col, grade in MOVEIS:
        P = lambda x, y: shot.proj(f, x, y, z)
        q = [P(x0, 0), P(x1, 0), P(x1, h), P(x0, h)]
        L = [PG.region(q, col), PG.outline(q, '#1c1514', 0.008 * PG.S, loop=True)]
        top = [P(x0 - 0.05, h), P(x1 + 0.05, h), P(x1 + 0.05, h - 0.08), P(x0 - 0.05, h - 0.08)]
        L += [PG.region(top, '#4e3018'), PG.outline(top, '#1c1514', 0.006 * PG.S, loop=True)]
        n = 4 if nm == 'mesa' else 2
        for i in range(n):                                   # almofadas de madeira
            a, b = x0 + (x1 - x0) * (i + 0.12) / n, x0 + (x1 - x0) * (i + 0.88) / n
            r = [P(a, 0.15), P(b, 0.15), P(b, h - 0.25), P(a, h - 0.25)]
            L.append(PG.outline(r, '#4e3018', 0.005 * PG.S, loop=True))
        out.append((z, sif.group(L)))
        if grade:                                            # grade do banco dos réus (por cima, do chão até 1,9 m)
            G_ = []
            for i in range(9):
                x = x0 + (x1 - x0) * i / 8
                G_ += [PG.outline([P(x, h), P(x, 1.95)], '#2a2422', 0.010 * PG.S)]
            G_.append(PG.outline([P(x0, 1.95), P(x1, 1.95)], '#2a2422', 0.012 * PG.S))
            out.append((z + 0.001, sif.group(G_)))
    return out
