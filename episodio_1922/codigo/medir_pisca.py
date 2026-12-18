"""Mede PISCA (dono, 17/12/2026): pixel que muda forte e VOLTA no quadro seguinte = pisca/estrobo (movimento de verdade não volta).
uso: python3 medir_pisca.py pasta_de_quadros [N]   -> média e pior quadro; reprova se média > 0.5 %% ou pior > 2 %%"""
import sys, os, numpy as np
from PIL import Image
d = sys.argv[1]; fs = sorted(x for x in os.listdir(d) if x.endswith('.jpg'))
if len(sys.argv) > 2: fs = fs[:int(sys.argv[2])]
a = [np.asarray(Image.open(os.path.join(d, f)).convert('L').resize((189, 336)), dtype=np.float32) for f in fs]
v = []
for i in range(1, len(a) - 1):
    d1 = a[i] - a[i - 1]; d2 = a[i + 1] - a[i]
    v.append((((np.minimum(np.abs(d1), np.abs(d2)) > 30) & (np.abs(a[i + 1] - a[i - 1]) < 10)).mean() * 100))
v = np.array(v) if v else np.zeros(1)
ok = v.mean() <= 0.5 and v.max() <= 2.0
print('%s pisca media %.2f%% pior %.2f%% (quadro %d) %s' % (d, v.mean(), v.max(), v.argmax() + 1, 'OK' if ok else 'PISCANDO'))
