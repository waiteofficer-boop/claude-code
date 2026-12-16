"""Constantes do esqueleto e pose de repouso (mãos e pés relativos ao x do personagem)."""
import math
S = 1000.0        # altura do personagem em px
G = 1700.0        # linha do chão no desenho
HIP0 = 0.343      # altura do quadril (fração de S)


def idle_targets(th, t):
    """mãos penduradas ao lado da coxa e pés juntos, relativos a x = 0 (respira de leve com t)"""
    c = abs(math.cos(math.radians(th)))
    b = 3.0 * math.sin(2 * math.pi * t / 3.2)
    hands = {'R': (-(0.06 + 0.09 * c) * S, G - 0.40 * S + b), 'L': ((0.06 + 0.09 * c) * S, G - 0.40 * S + b)}
    feet = {'R': (-0.055 * S, G), 'L': (0.045 * S, G)}
    return hands, feet
