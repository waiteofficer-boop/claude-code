import sys; sys.path[:0] = ['.', 'kit']
import bc_base as B
from bc_base import BR
import plano_gen as PGN, atua as AT, luz as LZ
POS = eval(sys.argv[1]); nome = sys.argv[2]
acts = []
for i, (r, l, hs) in enumerate(POS):
    k = AT.filled([(0.0, B.elad_base(th=0.0, hth=0.0, expr='neutral', arm_fk={'R': r, 'L': l}, hand_shape={'R': hs, 'L': hs})), (0.1, dict())])
    acts.append(BR.elad('e%d' % i, -1.6 + i * 0.8, -0.8, k, i))
sh = PGN.Shot(nome, 1, 0.0, 1 / 24, BR.camk([(0.0, [0.0, 1.2, 8.5], [0.0, 1.0, -1], 54.0), (1.0, [0.0, 1.2, 8.5], [0.0, 1.0, -1], 50.0)]), actors=acts)
sh.luz = LZ.INTERIOR
sh.run()
