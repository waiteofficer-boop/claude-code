"""FOLHA v3: por personagem, PERFIL e COSTAS grandes com a construção em lápis azul por baixo e as referências."""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, 'kit'))
import elad_style as ES2
import corpo_v3 as C, cabelo_v3
import sif, personagem as PG, animacao as A, render_rapido as RR
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
rr = RR.Renderer(os.path.join(H, 'cache_v3'), os.path.join(H, 'synfig_tmp'))
OUT = os.path.join(H, 'folha_v3'); os.makedirs(OUT, exist_ok=True)
CH = sys.argv[1].split(',') if len(sys.argv) > 1 else ['elad', 'cutlar', 'griffin', 'pickett', 'hornby', 'kaiser']
NOME = dict(elad='ELAD', cutlar='LYMAN CUTLAR (fazendeiro)', griffin='CHARLES GRIFFIN (inglês)', pickett='CAPITÃO PICKETT (EUA)', hornby='ALMIRANTE HORNBY (Inglaterra)', kaiser='KAISER GUILHERME I')
CORPO = dict(elad='magro, quadril estreito, glúteo médio; lombar leve',
             cutlar='magro e comprido, mas com quadril (hipw 1.12); coxa fina',
             griffin='bunda e barriga redondas (glúteo 1.45); coxa grossa; o casaco cai por cima',
             pickett='peito estufado, lombar arqueada (0.45): a bunda sai para trás pela curva das costas',
             hornby='largo e quadrado; coxa grossa (1.2); casaco curto termina acima do quadril',
             kaiser='barriga caída (0.35), bunda chata e baixa de velho')
BLUE = (70, 130, 220)
REF_P = ['Preston Blair, Cartoon Animation, cap. 4 "Basic Character Movement": corpo em pera, quadril ENTRE as linhas das pernas',
         'Animation Resources, Drawing 100K curso 04 "2-legged characters": esqueleto -> massas -> detalhe (construção azul)',
         'Clip Studio, dobras e caimento: calça larga em cima, afina até o joelho, vinco no joelho']
REF_C = ['Clip Studio, dobras e caimento: de costas as dobras nascem embaixo do assento e sobem para o quadril',
         'Easy Drawing Guides, How to Draw Pants: cós curvo, costura central subindo da virilha, bolsos de trás',
         'Dummies, How to Draw Pants: costura do meio, vinco do joelho, barra caindo sobre a bota']


def pose(st, th):
    h, f = A.idle_targets(th, 0.0)
    P = dict(th=th, hth=th, G=A.G, hip=A.HIP0, hands=h, feet=f, x=0.0, style=st, expr='neutral', boil=1.5)
    lay, lim = PG.draw(dict(P), 11)
    geo = dict(lim=lim, torso=dict(C.TORSO), R=ES2.R_())
    png = rr.render(sif.canvas([sif.group(lay, dx_px=540.0)]), nome='f_%s_%d' % (st, th))
    return png, geo


def construcao(d, geo, th, k, ox, oy, alpha=255, w=3):
    """Lápis azul: linha de ação, cabeça, caixa torácica, pélvis (feijão), pernas (quadril-joelho-tornozelo), glúteo."""
    c = BLUE + (alpha,)
    T = lambda p: (ox + (p[0] + 540) * k, oy + p[1] * k)
    L = geo['lim']; hc = L['head']; R = geo['R']
    hx, hy = T(hc); d.ellipse((hx - R * k, hy - R * k, hx + R * k, hy + R * k), outline=c, width=w)
    y0, y1, cx = geo['torso']['b']; x0, x1 = geo['torso']['x']
    rib = (T((x0, y0))[0], T((x0, y0))[1], T((x1, y0))[0], T((x0, y0 + 0.62 * (y1 - y0)))[1])
    d.ellipse(rib, outline=c, width=w)                                         # caixa torácica
    hpR, hpL = L['R']['hp'], L['L']['hp']
    pc = ((hpR[0] + hpL[0]) / 2, (hpR[1] + hpL[1]) / 2)
    pw = max(abs(hpR[0] - hpL[0]) / 2 + 45, 55)
    pcx, pcy = T(pc)
    d.ellipse((pcx - pw * k, pcy - 45 * k, pcx + pw * k, pcy + 80 * k), outline=c, width=w)   # pélvis
    d.line([T((cx, y0 - 30)), T((cx, (y0 + y1) / 2)), T(pc)], fill=c, width=w)                 # coluna / linha de ação
    for s in 'RL':
        j = L[s]
        d.line([T(j['hp']), T(j['kn']), T(j['ankle'])], fill=c, width=w)
        for q in ('hp', 'kn', 'ankle'):
            x, y = T(j[q]); d.ellipse((x - 7, y - 7, x + 7, y + 7), outline=c, width=w)
        d.line([T(j['sh']), T(j['el']), T(j['hand'])], fill=c, width=max(1, w - 1))
    return T, pc, pw


GEO = {}


def painel(st, th, W_, H_):
    png, geo = GEO[(st, th)]
    im = Image.open(png).convert('RGBA'); bb = im.getbbox()
    k = min((W_ - 40) / (bb[2] - bb[0]), (H_ - 40) / (bb[3] - bb[1]))
    can = Image.new('RGBA', (W_, H_), (250, 247, 240, 255))
    ox = (W_ - (bb[2] - bb[0]) * k) / 2 - bb[0] * k; oy = H_ - 20 - bb[3] * k
    ov = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    T, pc, pw = construcao(d, geo, th, k, ox, oy, 255, 4)
    can.alpha_composite(ov)                                                        # azul POR BAIXO (vaza pelas bordas)
    ch = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    can.alpha_composite(ch, (int(ox), int(oy)))
    ov2 = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d2 = ImageDraw.Draw(ov2)
    construcao(d2, geo, th, k, ox, oy, 125, 3)                                      # e um fantasma por cima pra ler a estrutura
    can.alpha_composite(ov2)
    d = ImageDraw.Draw(can); f = ImageFont.truetype(FR, 22)
    lab = []
    if th == 90:
        lab = [('lombar entra', -1, -0.02), ('glúteo = curva da pélvis', -1, 0.05), ('coxa larga -> afina no joelho', 1, 0.14), ('panturrilha engrossa atrás', -1, 0.30)]
    else:
        lab = [('costura central', 1, -0.01), ('vinco sob cada glúteo', 1, 0.07), ('dobras em V para o quadril', -1, 0.12), ('joelho / barra na bota', 1, 0.30)]
    px, py = T(pc)
    for i, (t, sd, dy) in enumerate(lab):
        y = min(H_ - 70 - 40 * (len(lab) - 1 - i), py + dy * 1000 * k)
        x = px + sd * (pw * k + 30)
        tw = d.textlength(t, font=f)
        tx = x + 10 if sd > 0 else x - 10 - tw
        tx = max(6, min(W_ - tw - 6, tx))
        d.line((px + sd * pw * k * 0.6, y, x, y), fill=BLUE, width=2)
        d.rectangle((tx - 4, y - 14, tx + tw + 4, y + 14), fill=(250, 247, 240, 230))
        d.text((tx, y - 12), t, fill=BLUE, font=f)
    return can


def pagina(st):
    W_, H_ = 760, 1100
    pg = Image.new('RGB', (2 * W_ + 60, H_ + 365), (243, 238, 228))
    d = ImageDraw.Draw(pg)
    d.text((30, 18), 'FOLHA v3 - %s' % NOME[st], fill=(30, 25, 25), font=ImageFont.truetype(FB, 40))
    d.text((30, 70), 'corpo: ' + CORPO[st], fill=(70, 60, 55), font=ImageFont.truetype(FR, 24))
    for i, (th, nm) in enumerate(((90, 'PERFIL'), (180, 'COSTAS'))):
        p = painel(st, th, W_, H_)
        pg.paste(p.convert('RGB'), (20 + i * (W_ + 20), 110))
        d.text((30 + i * (W_ + 20), 120), nm, fill=BLUE, font=ImageFont.truetype(FB, 32))
    f = ImageFont.truetype(FR, 19); y = H_ + 125
    d.text((30, y), 'REFERÊNCIAS USADAS (estudadas, nada copiado):', fill=(30, 25, 25), font=ImageFont.truetype(FB, 22)); y += 32
    for r in REF_P:
        d.text((30, y), 'PERFIL - ' + r, fill=(60, 50, 50), font=f); y += 26
    for r in REF_C:
        d.text((30, y), 'COSTAS - ' + r, fill=(60, 50, 50), font=f); y += 26
    d.text((30, y + 4), 'Construção em azul por baixo (vaza nas bordas) + um fantasma azul leve por cima pra mostrar a estrutura.', fill=BLUE, font=f)
    out = os.path.join(OUT, 'folha_v3_%s.jpg' % st)
    pg.save(out, quality=88)
    return out


if __name__ == '__main__':
    for st in CH:
        for th in (90, 180):
            GEO[(st, th)] = pose(st, th)
    rr.finish()
    for st in CH:
        print(pagina(st))
