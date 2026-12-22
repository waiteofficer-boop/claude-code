"""Relevo do sertão de 1887 (Monte Santo, BA), usado pelo cenário (Blender) E pelos planos (altura dos pés do Elad).
Coordenadas do MOTOR: x leste, y pra cima, z norte (+z = rumo à estação do trem).
- riacho Bendegó seco serpenteando ao longo de X perto de z = 0 (leito ~2,4 m abaixo da margem, 10 m de largura);
- o morro onde a pedra foi achada ao sul, topo em (0, -175), ~14 m acima da planície (a 'descida' de 1785 vai dele até o riacho);
- fora do retalho (|x|, |z| > 250) o chão é plano em y = 0."""
import math

PATCH = 250.0           # meia-largura do retalho de relevo detalhado
TOPO = (0.0, -175.0)    # onde o menino achou a pedra (1784)
PEDRA_RIACHO = (0.0, 0.0)


def meandro(x):
    return 4.0 * math.sin(x / 40.0) + 1.5 * math.sin(x / 17.0 + 1.0)


def _suave(a, b, v):
    k = max(0.0, min(1.0, (v - a) / (b - a)))
    return k * k * (3 - 2 * k)


def H(x, z):
    if abs(x) > PATCH or abs(z) > PATCH:
        return 0.0
    borda = 1.0 - _suave(PATCH - 40.0, PATCH, max(abs(x), abs(z)))     # o retalho termina rente ao chão plano
    morro = 14.0 * math.exp(-((x / 90.0) ** 2 + ((z - TOPO[1]) / 80.0) ** 2))
    ond = 0.35 * math.sin(x / 23.0) * math.sin(z / 31.0) + 0.2 * math.sin(x / 9.0 + z / 13.0)
    d = abs(z - meandro(x))
    leito = -2.4 * (1.0 - _suave(4.5, 9.0, d))                          # fundo chato com barranco
    return (morro + ond) * borda + leito * borda


def estrada_x(z):
    """a estrada (e os trilhos) da expedição, do riacho rumo ao norte até a estação"""
    return 40.0 * math.sin(z / 400.0)


ESTACAO = (estrada_x(1900.0), 1900.0)     # estação de Jacuricy (os trilhos do trem correm ao longo de x)
PACO = (6000.0, 6000.0)                   # Paço de São Cristóvão / Museu Nacional (longe, isolado)
SALAO = (12000.0, 12000.0)                # salão do museu (interior fechado)
E_ACORDA = (40.0, 34.0)                   # onde o Elad acorda
E_PEDRA = (6.0, 12.0)                     # na margem norte, olhando a pedra no leito
E_LEITO = (2.9, None)                     # dentro do leito, do lado da pedra (z = meandro)
CARRO87_Z = 60.0                          # onde o carretão está na estrada (1887)
E_CTA = (estrada_x(54.0) + 3.6, 54.0)     # do lado do carretão
LIVRES = [(E_ACORDA[0], E_ACORDA[1], 7.0), (E_PEDRA[0], E_PEDRA[1], 6.0), (E_CTA[0], E_CTA[1], 6.0)]
