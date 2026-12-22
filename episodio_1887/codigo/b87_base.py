"""Base do episódio E SE VOCÊ ACORDASSE NO BRASIL DE 1887? (o meteorito do Bendegó) (cenários br1960_cen.html, narração vo_1887 com as pausas dos memes)."""
import os, json, wave
import numpy as np
import br_planos as BR                  # helpers de plano (camk, stamp, lab, elad) do episódio 2100
from jm_base import *
import plano_gen as PGN
import plano1 as P1
H = os.path.dirname(os.path.abspath(__file__))
PGN.PAGE = 'sertao1887.py'
_w = wave.open(os.path.join(H, 'vo_1887', 'narracao_final.wav'))
P1.SR = _w.getframerate()
P1.AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
P1.WORDS = json.load(open(os.path.join(H, 'vo_1887', 'palavras_final.json')))
MEMES_T = json.load(open(os.path.join(H, 'vo_1887', 'memes_tempos.json')))
TOTAL = 62.2
