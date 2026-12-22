import sys, json; sys.path[:0] = ['.', 'kit']
import b87_planos as C
for k in sys.argv[1:]:
    r = C.SH[k].run(); print(k, json.dumps(r.get('enq', {}), default=str)[:200], flush=True)
