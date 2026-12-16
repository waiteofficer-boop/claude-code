# roteiro do episódio com a coluna dos princípios (cada um motivado por um momento da história)
R = [
 ('1', '0,0–3,5', 'Close do Elad', '"Duas potências quase entraram em GUERRA... por causa de um PORCO"',
  [('Antecipação', '1,58', 'antes do "GUERRA" o braço desce e vai para trás, o corpo encolhe'),
   ('Arcos', '1,92', 'o braço sobe da cintura em arco até o dedo apontado (smear só nesse desenho)'),
   ('Exagero + squash/stretch', '3,08', 'olhão no "PORCO": é a revelação absurda do episódio')], 'feito'),
 ('2', '3,5–9,5', 'Elad no mirante · mapa', '"ilha de San Juan, 1859. Os Estados Unidos e a Inglaterra diziam: essa ilha é MINHA"',
  [('Encenação', '4,00', 'aponta a ilha com o braço do lado da água: silhueta limpa no céu'),
   ('Follow-through/overlap', '4,42', 'no "1859" o olho vai primeiro, a cabeça chega depois e o topete passa do ponto'),
   ('Ação secundária', '6,36 · 7,22', 'as bandeiras pulam no mapa enquanto a fala continua')], 'feito'),
 ('3', '9,5–13,8', 'Horta do Cutlar · porco', '"Até que um porco entrou na horta... e começou a comer as batatas dele"',
  [('Squash/stretch', '9,90', 'o porco corre e pula a cerca: estica no ar, achata ao cair'),
   ('Straight-ahead', '12,30', 'a terra voa enquanto o porco fuça, desenhada em sequência'),
   ('Ação secundária', '12,66', 'a orelha do porco balança enquanto ele mastiga a batata')], 'próximo lote'),
 ('4', '13,8–15,9', 'Cutlar e a espingarda', '"O Cutlar pegou a espingarda e... PÁ!"',
  [('Antecipação', '14,30–15,40', 'ergue a espingarda, fecha um olho e prende o ar antes do tiro'),
   ('Timing', '15,52', 'segura 8 quadros parado; o "pá" acontece fora do quadro'),
   ('Exagero', '15,60', 'o porco gira tonto com estrelinhas')], 'próximo lote'),
 ('5', '15,9–21,6', 'Griffin furioso', '"Só que o porco era do Charles Griffin... e ele ficou furioso"',
  [('Follow-through/overlap', '20,64', 'bate o pé e para; a barriga e as costeletas continuam e assentam'),
   ('Exagero', '20,70', 'fica vermelho e solta vapor pelas orelhas')], 'próximo lote'),
 ('6', '21,6–32,7', 'Praia, soldados e navios', '"Aí a briga cresceu... 461 soldados e 14 canhões... 5 navios de guerra..."',
  [('Pose a pose', '23,60', 'os soldados marcham em poses-chave e param juntos'),
   ('Ease in/out', '27,60', 'os navios chegam devagar, freiam e balançam'),
   ('Arcos', '29,60', 'os canhões giram em arco até mirar a praia')], 'próximo lote'),
 ('7', '32,7–38,2', 'Pickett × Hornby suando', '"E sabe quantos tiros foram disparados? NENHUM! A única vítima foi o porco"',
  [('Antecipação', '33,54', 'um soldado vai atirar: dedo no gatilho, olho fechado... e não atira'),
   ('Timing', '35,20', 'segura 8 quadros em silêncio antes do "NENHUM!"'),
   ('Exagero', '35,44', 'gotas de suor enormes voam dos dois')], 'próximo lote'),
 ('8', '38,2–47,3', 'Ilha dividida · calendário · o juiz', '"Dividiram a ilha por mais de 10 anos... chamaram um juiz, o imperador alemão"',
  [('Ease in/out', '40,40', 'as folhas do calendário passam devagar-rápido-devagar'),
   ('Encenação', '45,20', 'o juiz entra no centro, contra o fundo vazio')], 'próximo lote'),
 ('9', '47,3–50,0', 'Kaiser decide', '"E ele decidiu: a ilha é dos Estados Unidos"',
  [('Follow-through', '48,70', 'para de andar; a capa e o bigode continuam e assentam'),
   ('Desenho sólido', '47,50', 'gira em 3/4: o volume do capacete e do corpo aparece')], 'próximo lote'),
 ('10', '50,0–57,0', 'A estátua do porco', '"Hoje tem uma estátua do porco com uma batata na boca... Ham é presunto em inglês"',
  [('Apelo', '51,82', 'a estátua: design simpático, pose clara'),
   ('Squash/stretch', '53,14', 'a batata quica na boca do porco'),
   ('Ação secundária', '55,20', 'o Elad pisca para a câmera na piada do "Ham"')], 'próximo lote'),
 ('11', '57,0–61,6', 'Elad pergunta · loop', '"E você, daria a ilha pra quem? Comenta EUA ou Inglaterra"',
  [('Apelo + encenação', '58,90', 'aponta para a câmera em close'),
   ('Arcos', '59,20', 'o dedo vai de um lado para o outro em arco no "EUA ou Inglaterra"')], 'próximo lote'),
]
rows = []
for n, t, img, fala, ps, st in R:
    pr = '<br>'.join('<b>%s</b> · %s s: %s' % p for p in ps)
    rows.append('<tr><td>%s</td><td>%s s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (n, t, img, fala, pr, st))
html = ('<div class="tw"><table><thead><tr><th>plano</th><th>tempo</th><th>imagem</th><th>fala</th><th>princípio (segundo e motivo)</th><th>status</th></tr></thead><tbody>\n'
        + '\n'.join(rows) + '\n</tbody></table></div>')
open('pagina/_roteiro_tab.html', 'w').write(html)
md = ['| plano | tempo | imagem | fala | princípio (segundo e motivo) | status |', '|---|---|---|---|---|---|']
for n, t, img, fala, ps, st in R:
    md.append('| %s | %s s | %s | %s | %s | %s |' % (n, t, img, fala, '<br>'.join('**%s** · %s s: %s' % p for p in ps), st))
open('roteiro_principios.md', 'w').write('# A GUERRA DO PORCO: roteiro com os 12 princípios\n\n' + '\n'.join(md) + '\n')
allp = set()
for *_, ps, _ in R:
    for p, *_ in ps:
        allp.update(x.strip().lower() for x in p.replace('/', '+').split('+'))
print(sorted(allp))
