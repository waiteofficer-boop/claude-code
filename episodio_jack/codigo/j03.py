"""J3 (6,05-9,30): "Na porta do correio de Woolwich, um cachorrinho machucado."
PRINCÍPIOS: APELO + EMOÇÃO (close baixo, na altura do cachorro: orelha caída, olho triste, tremendo); TIMING (ele levanta a cabeça devagar
e olha para a câmera no "machucado"); AÇÃO SECUNDÁRIA (respira curto e treme); ENCENAÇÃO (a porta do correio ao fundo, desfocada pela distância)."""
import jk_base as B
import plano_gen as PGN
import correio as C

T0, T1 = 6.05, 9.30


def st(tl):
    t = tl + T0
    up = PGN.ease((t - 8.0) / 0.6)
    return dict(X=C.CAO['X'], Z=C.CAO['Z'], th=-80.0, pose='deitado', triste=1.0 - 0.3 * up, orelha=-0.4 + 0.2 * up, olhar=(0.6 * up - 0.2, -0.2 * up),
                resp=tl / 0.9, hy=0.01 * up, rabo=0.0)


def cam(tl):
    k = PGN.ease(tl / 3.2)
    return dict(pos=[C.CAO['X'] - 0.35, 0.55, C.CAO['Z'] + 1.9 - 0.4 * k], look=[C.CAO['X'] - 0.25, 0.35, C.CAO['Z']])


def over(im, tq, tf, shot, qd):
    t = tq + T0
    if t >= 7.20: PGN.label(im, 'CORREIO DE WOOLWICH', 540, 240, 56, int((t - 7.20) / 0.04))
    if t >= 8.56: PGN.stamp_text(im, 'MACHUCADO', 540, 1770, 100, t - 8.56, rot=-4, color=(150, 60, 50), bg=(250, 244, 226))
    return im


SHOT = PGN.Shot('j03', 0, T0, T1, B.fix_close(cam, 0.2, 0.6, -0.15), pigs=[B.jack('jack', st)], overlay=over)
if __name__ == '__main__':
    SHOT.run()
