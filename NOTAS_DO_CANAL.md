# ⚠️ REGRA Nº 1 DO DONO (16/12/2026): AJUSTE É NO MODO GERAL
Quando o Waite pede um ajuste (braço, olho, câmera, meme, cenário...), o ajuste vai no MOTOR, valendo pra TODOS os personagens,
todos os episódios e os próximos vídeos, e não só no vídeo da vez. Depois de ajustar: anotar aqui.

# Notas do canal Mr. Elad Oz

Regras de produção dos Shorts, juntadas a partir dos pedidos do diretor. Nada se publica sem o OK do Waite.

## Enquadramento (diretor, depois do episódio do Jack; valem a partir do próximo episódio)

1. **Texto nunca tapa rosto.** Rótulos, contadores, relógios e carimbos vão para o espaço vazio. Se não houver espaço, o personagem desce ou o rótulo vai para o lado. Medida: zero sobreposição entre caixa de texto e caixa de rosto, em todos os quadros.
2. **O protagonista fica inteiro acima da legenda.** Os 22% de baixo do quadro (y > 1498 em 1080×1920) são só da legenda e dos carimbos. O protagonista nunca fica cortado na borda. Pelo menos 3 closes dele com reação.
3. **O clímax emocional é em close.** O personagem do aperto no coração fica inteiro no quadro, com a música mais suave nesse trecho.
4. **Rosto com margem de 5% da borda** (54 px dos lados e 96 px em cima, em 1080×1920).

Ferramentas (código em `episodio_jack/codigo/`):
- `_dry.py`: mede as quatro regras a seco, sem render.
- `_fit.py`: acha o ajuste de câmera que cumpre as regras.
- `_caixas.py`: desenha as caixas medidas num quadro, para conferir.
- O motor (`plano_gen.py`) grava essas medidas em `checagem.json` → `enq`.

## Animação (item A do diretor)

- Ninguém fica congelado: respiração em ciclo de 2–3 s, piscar a cada 2–4 s, ação secundária; nenhuma pose parada por mais de 0,5 s.
- Cada personagem tem a sua atitude.
- Plano geral com no máximo 1,2 s; depois, plano médio ou close.
- Quem fala gesticula nas palavras fortes; quem ouve reage.
- Braços nunca saem do quadro pela lateral.
- Movimento medido: média ≥ 2,0 em toda janela de 2 s (12 fps, cinza, 90×160), fora as pausas de piada.
- O gancho já entra com movimento desde o primeiro quadro.

## Originalidade

- Zero vídeos em português no YouTube sobre o caso (3 buscas, abas Vídeos e Shorts, com prints).
- Nenhum vídeo gringo com mais de 50 mil visualizações.
- Fontes primárias.
- 5 candidatas com nota de 0 a 10 em curiosidade, emoção, originalidade e gancho.

## Câmera que segue o olhar (padrão aprovado pelo Waite em 08/12, repassado pela sessão diretora)
Vale para todos os episódios a partir do Station Jim: na abertura e nas viradas. Roda a 24 fps.
1. **Gancho em contra-plongée.** Câmera na altura do peito, colada no rosto do principal, olhando para cima. Creep lento: FOV de 40° a 37° em ~4 s. Mostra QUEM.
2. **Viagem seguindo o olhar.** Na palavra-chave, a câmera viaja de lado até o que o personagem olha: 0,5 s com ease-out, depois assenta com 0,5 s de creep. Mostra ONDE e O QUÊ.
3. **Grua descendo.** Corte para um plano geral alto (~11 m) que desce em 0,85 s com ease-out até ~3 m e fica quase parado. Os personagens entram pela borda. Mostra ONDE e QUEM.
4. **Contraplano por cima do ombro + snap.** Câmera a ~6 m de altura e 1,2 m atrás da cabeça do centro de interesse; a cabeça só emoldura a parte de baixo. Grupo em meia-lua olhando para cima. Na fala, snap-in de 0,35 s no rosto de quem fala, em 3/4. Nunca a pino.

Regras:
- Todo movimento rápido tem motivo (olhar, fala ou palavra amarela) e começa 3 a 6 quadros antes da palavra.
- Depois de cada movimento rápido, a câmera assenta em creep quase parado.
- Os personagens ficam em meia-lua, em profundidades diferentes. Conferir na projeção que ninguém tapa placa, rosto ou outro personagem.
- No snap, deixar folga acima da cabeça e ninguém entre a câmera e quem fala.
- Ninguém muda de lugar entre cortes: quem aparece depois entra andando pela borda.

Luz do mesmo teste:
- Sombra de sol de borda macia (PCFShadowMap, radius 2,5).
- Sombra azulada pela HemisphereLight (céu #9fc0ff, chão #e8c79a).
- Sol quente #ffdcab, baixo, para sombras compridas.
- Mancha de contato justa sob os pés.
- Sombra com o formato do desenho.
  - No three.js: uma cópia invisível do cartão, virada para o sol, com alphaTest 0.5, colorWrite false e castShadow.
  - No nosso motor, os personagens 2D são compostos POR CIMA do fundo 3D, então essa sombra precisa ser feita na composição: a silhueta do desenho projetada e achatada na direção do sol, escurecendo o chão.
- Código das curvas e dos 4 movimentos: `episodio_jim/codigo/cam_olhar.py`.

## Apontar: o CORPO INTEIRO vira pro alvo (correção do Waite no teste de francês da Gare de Paris, 09/12; vale pra todos os episódios)
Quando o personagem aponta pra um lugar, não é só o braço: o corpo inteiro vira pra esse lado, nesta ordem (cada etapa começa um pouco depois da anterior, nunca tudo junto):
1. **Antecipação**: encolhe e puxa o braço pro lado contrário (2-4 desenhos).
2. **Olhos e cabeça** viram pro alvo primeiro (`look`, depois `hth`).
3. **Tronco e quadril** acompanham (`twist` e depois `th`), virando o corpo de frente pro alvo.
4. **Ajuste do pé**: um passinho ou pivô pra o pé acompanhar o quadril. O pé de apoio fica travado (≤ 2 px) e o outro se reposiciona, nada de pé deslizando na virada.
5. **Braço** estica até o alvo por último, com overshoot (passa do ponto e volta).

- Nunca apontar pra trás ou pra um canto com o corpo de frente ou de costas pro alvo.
- Depois de apontar, o corpo volta pro interlocutor (cabeça, tronco, quadril, pé, nessa ordem), com overshoot e assentando.
- No teste de Paris o guarda apontou "tout droit" e "à gauche" só girando o tronco (`twist`) com o quadril parado, para o pé não deslizar. Pela regra nova isso está errado: o quadril (`th`) tem que virar junto e o pé tem que dar o passinho de ajuste.

## Olho do Elad: normal no dia a dia, OLHÃO só no susto (dono, 16/12/2026)
- O olho redondo arregalado (contorno grande dentro do aro) NÃO é característica do personagem. Aparece só em susto/surpresa
  (`expr='shock'` ou `arregala=1`). No resto: pálpebra relaxada cobrindo ~30% de cima e pupila menor.
- O OLHO QUE PULA PRA FORA (`pop`) está DESLIGADO no motor (`plano_gen.actor_pose`). Só volta se o dono pedir (`pop_ok=True`).
  Implementado em `motor/elad_style.py` (variável `arregalado`).

## Braços: poses que funcionam (arm_fk = (ombro, cotovelo); 0 = braço pra baixo; R negativo abre pro lado/sobe; L é o espelho)
- Relaxado: R (-10, 25) / L (10, -25), mão 'relax'. Nunca a pose com a mão virada pra fora.
- Surpresa (mãos abertas do lado da cabeça): R (-100, -70) / L (100, 70). Comemorar (punhos pra cima): R (-160, 20) / L (160, -20).
- Dar de ombros: R (-25, -65) / L (25, 65). Mão no queixo: R (15, 150) punho. Braços cruzados: R (25, 110) / L (-25, -110).
- Apontar pro lado: R (-90, 5). Apontar pra cima: R (-140, 10). Mão no rosto (derrota): R (-120, -130).
- "Mãos na cabeça" NÃO funciona (o braço é desenhado na frente da cabeça e tapa o rosto): usar a surpresa.
- Antes de animar um gesto novo: testar numa folha (`_teste_braco.py`) e olhar.

## Cenário GRANDE (dono, 16/12/2026)
- Os vídeos que viralizam mostram estruturas enormes. Todo episódio tem pelo menos 1 plano que começa LÁ DE CIMA (vista aérea da
  cidade/estrutura inteira) e mergulha até o personagem, e de preferência um que sobe no fim. Ex.: 1950 = Maracanã no meio do Rio,
  com o Cristo no Corcovado e o Pão de Açúcar ao fundo.

## Braço VIVO, nunca duro (dono, 16/12/2026: "duro, parece robô")
- No motor (`plano_gen.braco_vivo`, vale pra todo personagem): o braço chega atrasado no gesto e passa um pouco do ponto (mola com
  overshoot); o antebraço fica pra trás quando o braço se move rápido (cotovelo dobra); pulo e agachada balançam os braços;
  respiração lenta diferente em cada braço; cotovelo nunca travado reto (dobra mínima de 16°).
- Gesto parado e reto como palito = erro.

## Operador de câmera (dono, 16/12/2026)
- `operador.py` + `Shot.operar('elad')`: a câmera SEGUE o personagem com atraso de operador (mola), mantém a cabeça no terço de cima,
  deixa espaço na frente pra onde ele olha e tem câmera na mão leve. Usar em todo plano com personagem (depois de voos aéreos: `desde=`).

## Editor de corte do meme (dono, 16/12/2026: "a corte pra colocar o meme no momento certo")
- O narrador do TTS emenda a próxima palavra quase sem pausa: cortar "0,1 s depois da palavra" comia o começo da palavra seguinte
  antes do meme (erro dos episódios até o 1950 v2).
- `corte_meme.py`: o corte vai no VALE de energia do áudio entre a palavra-gatilho e a próxima; o meme entra no quadro seguinte
  (contado na linha do tempo final) e a pausa tem duração inteira em quadros.

## Carimbo sempre inteiro na tela (regra geral, 16/12/2026, episódio 1960)
- `plano_gen.stamp_text`: o carimbo assentado cabe em 980 px de largura (margem de 50 px) e, na batida, nunca passa da largura
  do quadro; o centro é empurrado pra dentro se precisar. Antes, "COMENTA: MORARIA" e "DEZENAS DE MILHARES" saíam cortados.

## Meme parado também se mexe (regra geral, 16/12/2026)
- `meme_card.py`: zoom de 20% ao longo do meme + balanço de 1,6°. Meme de imagem quase parada (Jackie Chan, livro de poeira)
  derrubava a janela de movimento pra 0,6-0,75; agora todas as janelas ficam >= 2,0.

## Capa
- Texto da capa nunca encosta na cabeça do personagem; com prédio icônico atrás, o texto vai embaixo (sobre o chão).

## ÁUDIO SEM RUÍDO (dono, 17/12/2026: "áudio sem ruído") — regra geral
- Medido no 1960: entre as falas a mixagem ficava em -19 dBFS de "shhh", por causa de efeitos feitos de RUÍDO BRANCO contínuo
  (vento, multidão, chocalho da trilha) e da cadeia da voz levantando o chiado/respiração do TTS.
- `motor/audio_limpo.py` (usar em TODO `sons_X.py`):
  - `voz_limpa(vo, sr, palavras)`: highpass + denoise (afftdn) + EQ + compressor + PORTÃO (abre nas palavras e onde a voz
    está forte; nunca corta fala; fecha nas pausas com rampa de 25 ms). Reações dos memes: afftdn + agate.
  - `ambiente(d, sr, 'vento'|'multidao')`: ambiente TONAL, sem ruído branco, volume baixo (0,06-0,08).
  - `checar(voz, mix, sr, palavras)`: sai LIMPO ou RUÍDO no fim do `sons_X.py`.
- PROIBIDO: cama contínua de `np.random` com mais de 0,6 s (ruído só em transiente curto: whoosh, boom, martelo).
  Chocalho da trilha = toque de madeira (tom), não ruído.
- Montagem: `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,aresample=48000` (sem pico estourado, 48 kHz).

## Plano final e efeitos desenhados (17/12/2026, episódio 1922)
- Efeito desenhado por cima (rabiscos de chiado, ondas, notas) segue a mesma regra do texto: nunca passa no rosto. Fica do lado da cabeça, e o `ov_txt` marca a área para o checador de enquadramento.
- Câmera que se afasta no final (emenda do loop): primeiro sobe mantendo o protagonista no centro e só depois abre para o cenário grande. Assim ele nunca escorrega pela borda.
- Multidão (`multidao=True`) não entra em plano fechado de protagonista, porque os figurantes podem nascer no mesmo lugar dele. Use só em planos abertos ou aéreos.

## CENÁRIO NÃO PISCA (dono, 17/12/2026)
- `v2d/bl_render.py`: a câmera vira animação de verdade (uma chave por quadro) e o Eevee liga o motion blur (obturador 0,5). Sem isso, padrão repetido (janelas, pedras, telhas, árvores) estroboscopava quando a câmera andava.
- Near da câmera 0,3 m, maior em câmera alta (até 4 m). O 0,05 fazia superfícies coladas brigarem (janela e parede, chão e cais) e partes do cenário sumiam e voltavam.
- Eevee com 24 amostras (antes 16).
- `medir_pisca.py pasta_de_quadros`: conta o pixel que muda e volta no quadro seguinte. Reprova a cena com média acima de 0,5% ou pior quadro acima de 2%. Rodar em todo `bg/` antes de montar.

## Lições do episódio 1887 (23/12/2026, valem pra todo cenário no Blender)
- Juntar peças (`juntar`) sempre aplica a transformação. Sem isso, o modelo herda o giro e a escala da 1ª peça: o boi saía deitado e sem perna, e os arbustos saíam tortos e flutuando.
- Vegetação espalhada some de perto da câmera de cada plano (14 m) e da linha entre a câmera e o que ela olha. O cenário lê `SHOT['cams']`. Planta na frente da lente estragou dois planos.
- O operador de câmera (`op`) não serve com o personagem abaixo do chão (leito de riacho, `YW < 0`): ele mira alto e o personagem sai por baixo da tela. Nesses planos, câmera por chaves.
- Prévia (2 quadros por plano) sem motion blur (`blur=False`). Com blur ela vira um borrão, porque a câmera pula de um quadro pro outro.
- A máquina de render reinicia sozinha. O `bl_render` retoma do quadro onde parou (marca `_inicio`). Depois de mudar o cenário, apague o `bg/` do plano pra não reaproveitar quadro velho.

## Estilo "Nessa cidade..." (bonecos de blocos), 30/12/2026
- Skill instalada: Roblox Reels (playlikemen/roblox-reels-skill, MIT), em `.claude/skills/roblox-reels` e `captions`. Ela renderiza three.js dentro do Remotion. É MUITO mais rápido que o Blender: 1.100 quadros em ~25 min.
- No canal, continua a voz travada do Mr. Elad Oz (ElevenLabs), e não o Kokoro da skill. Também não usamos a trilha nem os whooshes da skill (direito de uso incerto): som sintetizado.
- O herói é o Elad de blocos: rosto com óculos e bigode desenhados (`oculos`, `bigode` no Look), camisa verde-água.
- Renderizar em blocos de 100 quadros (`render_chunks.sh`), pra retomar se a máquina reiniciar. O Remotion nomeia os quadros sem zero à esquerda: renomear pra `q%04d` antes de juntar.
- Ordem na montagem: quadros, depois legenda, depois o meme POR CIMA (senão a legenda aparece em cima do meme).
- Não usar "Roblox" no título nem nas tags: é só o estilo visual.
- Visual v2 (01/01/2027, pedido do dono: "textura, luz, iluminação"), agora é o padrão desse estilo:
  - bonecos de "plástico" (MeshStandard, rugosidade 0,5, contorno 45% mais fino);
  - texturas de foto CC0 (paralelepípedo, reboco, telha e madeira) carregadas antes do 1º quadro (`tex.ts`, `delayRender`);
  - luz de ambiente (RoomEnvironment 0,32) + sol de fim de tarde quente com sombra macia 4096 + contraluz frio;
  - tone mapping Neutral 0,92 (ACES desbotava as cores);
  - nuvens no céu.
- Adesivo com texto longo ("TEMPESTADE") era cortado no cartão: agora o `makeSticker` mede o texto e diminui a fonte pra caber (corrigido no motor dos dois episódios).
- Chuva sem ruído: no som, a chuva é feita de pingos tonais espalhados, nunca de ruído branco.
- ERRO GRAVE (corrigido em 01/01/2027): os scripts de som copiados de um episódio pro outro (`sons_moeda.py`, `sons_chuva.py`) ainda liam `vo_1887/narracao_final.wav`, e a Moeda e a Chuva saíram com a narração do 1887. Regra: todo caminho de voz sai de UMA variável `VO = 'vo_<episódio>'` no topo do script, e depois de montar, conferir que o áudio final bate com a narração do episódio (correlação do envelope nos 6 primeiros segundos). Se o checador de ruído disser "RUÍDO" numa pausa, investigar antes de entregar.
