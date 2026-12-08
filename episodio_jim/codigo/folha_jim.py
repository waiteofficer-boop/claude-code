"""Folha de 4 vistas do episódio Station Jim: Jim adulto, Jim filhote, carregador e guarda."""
import sys, os; sys.path[:0] = ['.', 'kit']
import jk_base as B
import plano_gen as PGN
import elenco_jim as EL
import jim, pose_v3, sif, personagem as PG, render_rapido as RR
from PIL import Image, ImageDraw, ImageFont
import plano1 as P1
rr = RR.Renderer('cache_folha_jim', 'synfig_tmp')
VD = [(80.0, 'perfil direito'), (-80.0, 'perfil esquerdo'), (80.0, 'sentado'), (80.0, 'andando')]
VX = [dict(), dict(), dict(pose='sentado'), dict(pose='trote', fase=0.3)]
VH = [(5.0, 'frente'), (40.0, '3/4'), (90.0, 'perfil'), (170.0, 'costas')]
rows = []
for nome, P0, sub in (('JIM ADULTO', dict(pose='em_pe', rabo=0.25, feliz=0.3), 'peito estufado, rabo em foice que nunca para, arreio vermelho + caixinha com fenda'),
                      ('JIM FILHOTE (3 semanas)', dict(pose='em_pe', filhote=1.0, arreio=False, triste=0.6, orelha=0.2), 'magrinho, tremendo, rabo entre as pernas, sem arreio')):
    js = []
    for (th, lab), vx in zip(VD, VX):
        P = dict(P0); P['th'] = th; P.update(vx)
        js.append((lab, rr.render(sif.canvas(jim.draw(P)))))
    rows.append((nome, sub, 'cao', js))
for n, nome, sub in (('carregador', 'CARREGADOR (sem nome nas fontes)', 'bigode de morsa, boné da GWR, colete, mangas arregaçadas, mãos grandes'),
                     ('guarda', 'GUARDA DE PADDINGTON', 'alto e magro, farda azul, quepe, cara fechada (apito entra como acessório)')):
    js = []
    for th, lab in VH:
        P = dict(pose_v3.stand(n, th)); P['expr'] = 'happy' if n == 'carregador' else 'neutral'
        js.append((lab, rr.render(sif.canvas([sif.group(PG.draw(P, 4)[0], dx_px=540.0)]))))
    rows.append((nome, sub, 'gente', js))
rr.finish()
CW, CH, TH_ = 330, 520, 70
W = Image.new('RGB', (CW * 4, (CH + TH_) * len(rows) + 90), (244, 237, 222)); d = ImageDraw.Draw(W)
F1, F2 = ImageFont.truetype(P1.FT, 34), ImageFont.truetype(P1.FT, 20)
d.text((20, 22), 'STATION JIM · folha do elenco (prova 1)', fill=(60, 30, 20), font=F1)
for r, (nome, sub, tipo, js) in enumerate(rows):
    y0 = 90 + r * (CH + TH_)
    d.text((20, y0 + 6), nome, fill=(170, 40, 30), font=F1); d.text((20, y0 + 44), sub, fill=(60, 50, 40), font=F2)
    for i, (lab, j) in enumerate(js):
        im = Image.open(j).convert('RGBA'); t = Image.new('RGBA', im.size, (244, 237, 222, 255)); t.alpha_composite(im)
        if tipo == 'gente':
            cr = t.convert('RGB').crop((190, 380, 890, 1830))
        else:
            x0, yy0, x1, yy1 = im.split()[3].getbbox(); cx = (x0 + x1) / 2; h = max(x1 - x0, (yy1 - yy0) * 1.3) / 2 + 30
            cr = t.convert('RGB').crop((int(cx - h), int(yy1 + 30 - 2 * h * CH / CW), int(cx + h), int(yy1 + 30)))
        cr.thumbnail((CW - 10, CH - 30))
        W.paste(cr, (i * CW + (CW - cr.width) // 2, y0 + TH_ + (CH - 30 - cr.height)))
        d.text((i * CW + 12, y0 + TH_ + CH - 26), lab, fill=(120, 90, 60), font=F2)
W.save(sys.argv[1], quality=92)
print(W.size)
