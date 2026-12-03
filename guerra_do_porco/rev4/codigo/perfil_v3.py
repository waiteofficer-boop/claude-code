"""Perfil de verdade: o rosto gira com a cabeça (yaw real). De perfil: 1 olho, nariz fora da silhueta, orelha no meio."""
import math
import personagem as PG


def face_yaw(hth):
    h = math.atan2(math.sin(hth), math.cos(hth))
    return h


PG.face_yaw = face_yaw

import elad_style as ES2
ES2.EYE_BACK = 0.55
ES2.CHOP_BACK = 0.10
import cabelo_v3 as CB


def hairline(sp, phi, _h=CB.hairline):
    # perfil de verdade: na frente da orelha só uma costeleta curta; a massa fica ATRÁS da orelha e desce para a nuca
    v = _h(sp, phi)
    a = abs(math.atan2(math.sin(phi), math.cos(phi)))
    w = math.exp(-((a - 1.38) / 0.30) ** 2)              # em volta da orelha: o cabelo sobe e deixa a orelha à mostra
    if 0.9 < a < 1.38:                                   # rev4: na frente da orelha nada desce (a faixa fina lia como haste de óculos)
        w = 1.0
        return v + w * max(0.0, 0.24 - v)
    return v + w * max(0.0, 0.14 - v)


CB.hairline = hairline
