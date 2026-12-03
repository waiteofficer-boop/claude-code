"""Resolve as proporções do corpo v5: altura em cabeças, quadril na metade, mão no meio da coxa (braço esticado)."""
import sys, json, math
sys.path.insert(0, '.'); sys.path.insert(0, 'kit')
import elad_style as ES2, corpo_v3, cabelo_v3, perfil_v3, cabeca_v4
import personagem as PG, animacao as A, pose_v3, comp_teste as CT
S = PG.S; G = CT.G
ALVO = {'elad': 4.3, 'cutlar': 5.2, 'griffin': 4.0, 'pickett': 4.8, 'hornby': 4.4, 'kaiser': 4.1}
ALT = {'elad': 0.96, 'cutlar': 1.10, 'griffin': 0.90, 'pickett': 1.02, 'hornby': 0.98, 'kaiser': 0.94}     # altura total (em S)
def medir(st, b):
    ES2.CAST[st]['body'] = dict(b)
    pose_v3._HIP.pop(st, None)
    P = pose_v3.stand(st, 90.0)
    P = dict(P, x=540.0, G=G, style=st)
    P['feet'] = {k: (v[0] + 540.0, v[1]) for k, v in P['feet'].items()}
    P['hands'] = {k: (540.0 + 10, G + 900.0) for k in 'RL'}
    _, lim = PG.draw(P, 1)
    HD = ES2.HEAD; R = PG.R
    top = lim['head'][1] - HD['sy_top'] * R; chin = lim['head'][1] + HD['sy_bot'] * R
    Ht = G - top; hh = chin - top
    hip = (lim['R']['hp'][1] + lim['L']['hp'][1]) / 2; kn = (lim['R']['kn'][1] + lim['L']['kn'][1]) / 2
    hand = (lim['R']['hand'][1] + lim['L']['hand'][1]) / 2
    return dict(H=Ht / S, heads=Ht / hh, hip=(hip - top) / Ht, hand=(hand - hip) / max(1, kn - hip))
out = {}
for st, alvo in ALVO.items():
    b0 = dict(R=0.128, TH=0.27, LA=0.135, LL=0.17, AW=0.024, LW=0.029); b0.update(ES2.CAST[st].get('body', {}))
    b = dict(b0)
    for it in range(40):
        m = medir(st, b)
        b['R'] *= (m['heads'] / alvo) ** 0.6                     # cabeça menor -> mais cabeças
        b['LL'] *= (1 + 0.8 * (m['hip'] - 0.5))                  # quadril abaixo da metade -> perna mais curta
        b['TH'] *= (ALT[st] / m['H']) ** 0.5
        b['LL'] *= (ALT[st] / m['H']) ** 0.5
        b['LA'] *= (1 + 0.5 * (0.5 - m['hand']))                 # mão acima do meio da coxa -> braço mais comprido
    m = medir(st, b)
    sc = b['R'] / b0['R']
    b['AW'] = b0['AW'] * max(1.0, 1.15 * sc ** 0.3); b['LW'] = b0['LW'] * 1.25
    out[st] = dict(body={k: round(v, 4) for k, v in b.items()}, med={k: round(v, 3) for k, v in m.items()})
    print(st, out[st])
json.dump(out, open('prop_v5.json', 'w'), indent=1)
