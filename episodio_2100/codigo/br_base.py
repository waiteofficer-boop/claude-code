"""Base do episódio E SE VOCÊ ACORDASSE NO BRASIL DE 2100? (cenários br2100_cen.html, narração vo_2100 com as pausas dos memes)."""
import os, json, wave
import numpy as np
import jm_base as JB                    # boil, gente(), cao(), helpers de desenho
from jm_base import *
import plano_gen as PGN
import plano1 as P1
import elenco_2100 as E21
H = os.path.dirname(os.path.abspath(__file__))
PGN.PAGE = 'br2100_cen.html'
_w = wave.open(os.path.join(H, 'vo_2100', 'narracao_final.wav'))
P1.SR = _w.getframerate()
P1.AUD = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).reshape(-1, _w.getnchannels())[:, 0].astype(np.float32) / 32768
P1.WORDS = json.load(open(os.path.join(H, 'vo_2100', 'palavras_final.json')))
MEMES_T = json.load(open(os.path.join(H, 'vo_2100', 'memes_tempos.json')))
TOTAL = 42.89
