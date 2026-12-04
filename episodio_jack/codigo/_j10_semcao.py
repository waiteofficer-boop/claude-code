import sys; sys.path[:0]=['.','kit']
import j10, plano_gen as PGN
S=j10.SHOT
T=PGN.Shot('j10semcao', 0, S.t0 if hasattr(S,'t0') else j10.T0, S.t1 if hasattr(S,'t1') else j10.T1, j10.cam, main='c2', pigs=[], actors=S.actors, overlay=None)
r=T.run(); print({k:r[k] for k in ('pe_px','borda_preta','salto_m')}, r.get('topo', r.get('rosto')))
