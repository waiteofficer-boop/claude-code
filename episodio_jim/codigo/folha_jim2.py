"""Folha do elenco Station Jim — PROVA 2."""
import sys, os; sys.path[:0] = ['.', 'kit']
import jk_base as B
import plano_gen as PGN
import elenco_jim as EL
import jim2, pose_v3, sif, personagem as PG, render_rapido as RR
from PIL import Image, ImageDraw, ImageFont
import plano1 as P1
rr = RR.Renderer('cache_folha_jim2', 'synfig_tmp')
BG = (244, 237, 222)
F1, F2, F3 = ImageFont.truetype(P1.FT, 40), ImageFont.truetype(P1.FT, 22), ImageFont.truetype(P1.FT, 19)


def cao(P):
    return rr.render(sif.canvas(jim2.draw(P)))


def gente(n, th, expr=None):
    P = dict(pose_v3.stand(n, th)); P['style'] = n
    P['expr'] = expr or {'guarda': 'angry', 'carregador': 'happy'}.get(n, 'neutral')
    lay, lim = PG.draw(dict(P), 4)
    pr = EL.PROPS.get(n, {})
    if pr.get('post'): lay = lay + pr['post'](lim, P, 0.0)
    if pr.get('pre'): lay = pr['pre'](lim, P, 0.0) + lay
    return rr.render(sif.canvas([sif.group(lay, dx_px=540.0)]))


ROWS = []
A = dict(rabo=0.25, feliz=0.2)
ROWS.append(('JIM ADULTO · 4 vistas', 'peito grande e estufado, pescoço, cintura fina, quadril menor · corpo branco, sela marrom, mancha no olho direito · orelha esq. em pé, dir. caída',
             'cao', [('frente', dict(A, th=5)), ('3/4', dict(A, th=40)), ('perfil', dict(A, th=90)), ('costas', dict(A, th=172))]))
ROWS.append(('JIM · poses', 'sentado de frente e 3/4 (cenas 1, 16, 17), pedindo (cena 6/8), deitado (cena 15)',
             'cao', [('sentado frente', dict(th=4, pose='sentado')), ('sentado 3/4', dict(th=38, pose='sentado')), ('pedindo', dict(th=60, pose='pedindo', boca=0.4, lingua=True, feliz=0.6, sem_coracao=True)), ('deitado', dict(th=70, pose='deitado', blink=1.0))]))
F = dict(filhote=1, triste=0.6)
ROWS.append(('JIM FILHOTE (3 semanas) · outro desenho', 'cabeça grande, patas grossas e curtas, barriguinha, costelas, orelhonas caídas, rabo ENTRE as pernas · tremor = 2 desenhos alternados',
             'cao', [('frente', dict(F, th=5)), ('3/4', dict(F, th=40, pose='sentado')), ('tremor · desenho 1', dict(F, th=90, tremor=1)), ('tremor · desenho 2', dict(F, th=90, tremor=2))]))
ROWS.append(('JIM · olho e boca, 4 desenhos seguidos (prova de quadro a quadro)', 'olha → pisca e abre a boca → late "AU!" de olho fechado → abre o olhão de língua de fora',
             'close', [('1', dict(th=60, pose='sentado')), ('2', dict(th=60, pose='sentado', blink=0.6, boca=0.3)), ('3', dict(th=60, pose='sentado', blink=1.0, boca=1.0, sq=0.3)), ('4', dict(th=60, pose='sentado', olhao=0.5, boca=0.6, lingua=True, feliz=0.6, sem_coracao=True))]))
ROWS.append(('CARREGADOR (sem nome nas fontes)', 'mais velho e largo, rosto quadrado, olhos pequenos, bigodão de morsa nas 4 vistas, boné de pala mole, colete, mangas arregaçadas, mãos grandes',
             'gente', [('frente', ('carregador', 5)), ('3/4', ('carregador', 40)), ('perfil', ('carregador', 90)), ('costas', ('carregador', 170))]))
ROWS.append(('GUARDA DE PADDINGTON', 'alto e magro, rosto comprido, sobrancelha baixa e franzida, boca reta, quepe alto e duro com distintivo, apito na corrente',
             'gente', [('frente', ('guarda', 5)), ('3/4', ('guarda', 40)), ('perfil', ('guarda', 90)), ('costas', ('guarda', 170))]))
ROWS.append(('FIGURANTES (fundo)', 'dama de chapéu de plumas · meninos de suspensório e boné de jornaleiro · cavalheiro de cartola · senhora de touca',
             'gente5', [('dama', ('dama', 30)), ('menino 1', ('menino1', 30)), ('menino 2', ('menino2', -30)), ('cartola', ('cartola', 30)), ('touca', ('touca', -30))]))
REFS = ['REFERÊNCIAS indicadas pelo diretor (base de construção; os links ainda não foram abertos nesta sessão):',
        '· Pluto, model sheet de "The Pointer" (1939) — vegalleries.com/node/27570: peito, cotovelo, pulso, jarrete',
        '· Butch the Bulldog, "Bone Trouble" (1940) — vegalleries.com/node/27574: massas do tronco e pescoço',
        '· model sheet de cachorro da MGM, anos 1940 — vegalleries.com/node/20774: vistas de frente e de costas',
        '· Preston Blair, "Cartoon Animation", cap. de animais e quadrúpedes: construção por massas sólidas',
        '· uniformes da Great Western Railway nos anos 1890: boné de pala do carregador, quepe do guarda']
rend = []
for nome, sub, tipo, items in ROWS:
    js = []
    for lab, x in items:
        js.append((lab, cao(x) if tipo in ('cao', 'close') else gente(*x)))
    rend.append((nome, sub, tipo, js))
rr.finish()
CW, CH, TH_ = 360, 470, 80
H = 110 + len(rend) * (CH + TH_) + 40 * len(REFS) + 40
W = Image.new('RGB', (CW * 5, H), BG); d = ImageDraw.Draw(W)
d.text((24, 26), 'STATION JIM · folha do elenco · PROVA 2', fill=(60, 30, 20), font=F1)
y0 = 110
for nome, sub, tipo, js in rend:
    d.text((24, y0), nome, fill=(170, 40, 30), font=F2); d.text((24, y0 + 32), sub, fill=(70, 55, 40), font=F3)
    n = len(js); cw = CW * 5 // n
    for i, (lab, j) in enumerate(js):
        im = Image.open(j).convert('RGBA'); t = Image.new('RGBA', im.size, BG + (255,)); t.alpha_composite(im)
        if tipo.startswith('gente'):
            cr = t.convert('RGB').crop((190, 300, 890, 1700))
        else:
            x0, yy0, x1, yy1 = im.split()[3].getbbox()
            if tipo == 'close':                         # só a cabeça (fica no alto, à direita)
                wd = (x1 - x0) * 0.62
                cr = t.convert('RGB').crop((int(x1 - wd), int(yy0 - 12), int(x1 + 12), int(yy0 - 12 + wd * 1.05)))
            else:
                cr = t.convert('RGB').crop((x0 - 20, yy0 - 20, x1 + 20, yy1 + 20))
        k_ = min((cw - 16) / cr.width, (CH - 34) / cr.height)
        cr = cr.resize((int(cr.width * k_), int(cr.height * k_)))
        W.paste(cr, (i * cw + (cw - cr.width) // 2, y0 + TH_ + (CH - 34 - cr.height)))
        d.text((i * cw + 14, y0 + TH_ + CH - 28), lab, fill=(120, 90, 60), font=F3)
    y0 += CH + TH_
for i, r in enumerate(REFS):
    d.text((24, y0 + i * 38), r, fill=(60, 50, 40) if i else (170, 40, 30), font=F3 if i else F2)
W.save(sys.argv[1], quality=92)
print(W.size)
