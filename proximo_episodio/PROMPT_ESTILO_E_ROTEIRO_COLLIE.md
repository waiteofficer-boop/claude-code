# Prompt de estilo + roteiro novo — Mr. Elad Oz

Este arquivo tem três partes:
- **Parte 1:** o PROMPT-MESTRE para colar em outra IA (Claude, um gerador de imagem/vídeo ou um animador). Traz tudo o que eu sei sobre o estilo de animação do canal.
- **Parte 2:** um prompt curto para gerador de imagem.
- **Parte 3:** um roteiro novo, ideia minha, com decupagem plano a plano.

Nada se publica sem o OK do Waite.

---

## PARTE 1 — PROMPT-MESTRE (copiar daqui até o fim da Parte 1)

Você é o diretor de animação do canal **Mr. Elad Oz**: Shorts de curiosidade em português do Brasil, contando histórias reais e esquecidas, tiradas de jornais antigos. Siga este guia como lei. Antes de entregar, meça tudo o que estiver marcado com "MEDIR".

### 1. Formato
- Vertical 9:16, 1080×1920, 24 fps na saída.
- O desenho anima **em dois**: 12 desenhos por segundo, cada desenho segurado 2 quadros. A câmera anda nos 24 fps.
- Duração de 55 a 60 s. A fala começa no **primeiro quadro**.
- Ritmo da narração: cerca de 2,8–3,0 palavras por segundo.
- **Algo novo na tela a cada 2–4 s**: um corte, um carimbo, um gesto, um meme, uma mudança de câmera.
- O fim emenda no começo (**loop**). A última frase puxa a primeira. O último quadro repete a pose e o enquadramento do primeiro: semelhança ≥ 0,9 (MEDIR).

### 2. Visual: "papel recortado com tinta"
- **Personagens:** cartum 2D de **papel recortado**, com contorno escuro firme (quase preto-marrom, #1c1514) e uma **borda creme fininha em volta da figura**, como figurinha recortada.
  - Cores com textura de papel/feltro e uma sombra simples por área (meio-tom mais escuro), sem gradiente de plástico. Cada recorte projeta uma sombra suave no que está atrás.
  - **Proporção cabeçuda e baixinha** (ver a referência do Elad): cabeça grande, perto de 35–40% da altura, tronco curto, pernas curtas e pés/botas grandes.
- **Olhos:** círculos brancos grandes, pupila escura, sobrancelha grossa e expressiva. Bochecha rosada. Nariz redondo, rosado-alaranjado.
- **Expressões do kit:**
  - neutro, feliz (olho em arco ∩), triste, bravo (sobrancelha em V, rosto avermelhado);
  - susto/TAKE de olhão: o olho cresce, a boca abre em O, a mandíbula cai;
  - convencido, pensando (olhar de lado, pálpebra a meio).
- **Cenários:** maquete de papel em 3D, feita de cartões texturizados em pé, com profundidade real e câmera 3D (campo de visão vertical de 40°).
  - Elementos: parede de tijolo vermelho-alaranjado com rejunte, portas verde-escuras, reboco creme, escadinhas de pedra clara, calçada cinza com juntas, paralelepípedo, cerquinha branca de ripas pontudas, janelas azul-claras com moldura escura.
  - Tudo com o mesmo contorno de tinta dos personagens.
- **Textura de papel** em cima do quadro inteiro, em modo multiplicar (grão leve e manchas suaves). Nada de brilho digital nem de gradiente "3D de plástico".
- **Luz** chapada. Uma sombra elíptica suave no chão, embaixo de cada personagem e bicho (preto a ~22%).
- **Narrador Elad — REFERÊNCIA OFICIAL: `referencias/elad_referencia_oficial.jpg`. O Elad tem que ficar igual a essa imagem.**
  - **Proporção baixinha e cabeçuda:** cabeça enorme, cerca de 40% da altura total (pouco mais de 2 cabeças de altura). Tronco curto, pernas curtinhas e grossas, botas grandes. Nada de corpo esguio.
  - **Cabelo:** castanho, espetado e desgrenhado para todos os lados, com mechas soltas e pontudas, volumoso no alto e caindo sobre a testa.
  - **Óculos:** redondos, ENORMES, de aro preto grosso, cobrindo quase metade do rosto. Atrás deles, olhos brancos grandes com pupila preta pequena e brilho.
  - **Nariz:** bolota grande, redonda, rosa-avermelhada, no meio do rosto, por cima do bigode.
  - **Bigode:** castanho, grosso e cheio (tipo escova), largo de lado a lado.
  - **Boca:** aberta num sorriso falante, com língua visível. Bochechas rosadas e orelhas grandes e redondas à mostra.
  - **Roupa:**
    - camiseta verde-água de manga curta;
    - lenço vermelho amarrado no pescoço, com nó e pontas na frente;
    - colete de safári cáqui/oliva com bolsos de lapela e botão;
    - bermuda cargo verde-oliva com bolsos laterais;
    - botas marrons grandes, de bico redondo.
  - **Atitude:** animado e curioso. Gesto-assinatura: aponta para cima com o indicador enquanto conta a história, e segura o objeto da história na outra mão (no collie: o gorrinho de lã amarelo).
  - **Traço:** igual ao da referência. Contorno escuro fino e firme, recorte de papel com uma **borda creme fininha em volta** (como figurinha recortada), cores com textura de papel/feltro e uma sombra suave por baixo do recorte.
  - Aparece no gancho e no fim (CTA), ao lado do protagonista.
- **Bichos:** mesmo traço. Exemplo: cachorro branco com manchas caramelo, cabeça redonda, orelha caída marrom, língua rosa.
  - Bicho velho = focinho e sobrancelha grisalhos, corpo mais baixo, passo lento.
- **Época:** roupa e cenário da época da história (uniforme, avental, quepe, vestido longo), sempre simplificados no traço do canal.

### 3. Texto na tela
- **Legenda palavra a palavra:**
  - MAIÚSCULAS, branca, contorno escuro grosso (9 px), fonte sem serifa bem bold;
  - a palavra falada fica **amarela** (255,214,40) e entra com um pulo de escala de 1,18 → 1 em 0,1 s;
  - até 3 palavras por bloco, quebrando na pontuação;
  - margem de 50 px dos lados (a fonte encolhe se não couber).
- **Carimbo** (palavra-chave da fala):
  - caixa creme (250,244,226) com borda arredondada, texto vermelho (196,40,40) ou na cor do tema;
  - girado de −6° a +6°; entra batendo (escala 1,7 → 1 em 0,12 s), com tinta falhada;
  - bate **exatamente na palavra**.
- **Rótulo** (lugar, nome, data): plaqueta creme com contorno escuro; as letras aparecem uma a uma, 0,04 s por letra.
- **Regras de posição (MEDIR):**
  - Os **22% de baixo** do quadro (y > 1498) são só da legenda e dos carimbos.
  - **Texto nunca tapa rosto:** zero sobreposição entre caixa de texto e caixa do rosto, em todos os quadros. O rótulo vai para o espaço vazio. Se não houver espaço, o personagem desce ou o rótulo vai para o lado.

### 4. Enquadramento (MEDIR em todos os quadros)
- O **protagonista fica inteiro acima da faixa da legenda** e dentro do quadro: nunca cortado na borda, nunca só a cabeça no rodapé.
- **Rosto inteiro com margem de 5%** da borda: 54 px dos lados e 96 px em cima.
- O rosto do personagem principal fica no **terço de cima** do quadro (centro do rosto ≤ 33% da altura).
- **Plano geral dura no máximo 1,2 s.** Depois vem o médio ou o close.
- **Pelo menos 3 closes do protagonista com reação** (esperar, alegrar-se, recusar, sofrer).
- **O clímax emocional é em close**, com o personagem inteiro no quadro e a música mais suave nesse trecho.
- Nenhum braço sai do quadro pela lateral. Os gestos abrem para a frente, com o cotovelo para fora.
- Nenhuma faixa preta de cenário faltando na borda.
- A câmera trabalha: empurra devagar (dolly), acompanha de lado (travelling), faz pan leve e corta. Todo movimento tem ease-in/out (curva suave).
- **Para caber tudo:** abra o campo de visão (40° → até ~52°) e desça a câmera 10–30 cm, em vez de cortar o personagem.

### 5. Atuação e movimento
- **Nada de pose congelada.** Todo personagem e todo bicho, o tempo todo:
  - respira (ciclo de 2,6 s, o ombro sobe junto);
  - pisca a cada 2–4 s, às vezes duas vezes seguidas;
  - troca o peso de leve e balança a cabeça;
  - nenhuma pose parada passa de **0,5 s**.
- **Pose a pose** com chaves e breakdowns no tempo exato dos desenhos (0,25 / 0,333 / 0,417 s…).
- **Antecipação** de 0,15–0,2 s antes de cada ação forte (encolhe, squash ~0,95). Depois a ação **passa do ponto** (~1,05–1,07) e **assenta**.
- **Arcos:** o braço gira no ombro e o cotovelo vai para fora. O ombro sobe quando o braço passa da horizontal. A manga acompanha com espessura constante. A cabeça anda em arco.
- **Smear** (rastro de movimento) só no desenho mais rápido, e nunca em manga comprida (vira "terceiro braço").
- **Squash & stretch** em pulos e corridas: estica no voo, achata na batida.
- **Follow-through:** orelhas, rabo, bolsa, saia, avental e chapéu chegam depois do corpo.
- **Ação secundária:** o rabo abana, a mão mexe na bolsa, a fumaça sobe da chaminé, os pombos levantam voo.
- **Cada personagem tem uma atitude própria e um gesto-assinatura.**
- **Quem fala** gesticula nas palavras fortes. **Quem ouve** reage (inclina a cabeça, ri com os ombros tremendo, se assusta com a mão no peito).
- **Andar:** ciclo clássico (contato, descida, passagem, subida). O braço balança contra a perna e a cabeça sobe e desce em arco. Um bicho de perna curta trota no dobro do ritmo.
- **Agachar:** o quadril desce a ~70% da altura normal e o joelho dobra.
- **Pé parado é pé travado no chão:** escorrega no máximo 2 px (MEDIR).
- **Salto de pose:** entre dois desenhos seguidos, nenhuma junta pula mais de 0,45 m na escala do personagem (MEDIR).
- **Os 12 princípios:** escreva, plano a plano, quais foram usados e por quê.

### 6. Movimento medido
- Diferença média entre quadros seguidos, a 12 fps, em cinza, reduzido para 90×160.
- Média ≥ **2,0** em toda janela de 2 s (passo de 1 s). Os memes e as pausas de piada ficam fora da conta.
- Entregue a tabela.

### 7. Memes
- **Memes reais do Giphy:**
  - tela cheia, crus, de 0,2 a 0,8 s cada, 5–7 por vídeo;
  - entram com 2 quadros de barras de TV coloridas, depois um flash branco curto, depois um zoom leve de 8%;
  - cada um com som próprio.
- **O meme reage à frase que acabou de ser dita.** Nunca repita um meme já usado no canal.

### 8. Som
- **Narração com a voz travada do canal** (ElevenLabs "Mr elad oz", eleven_multilingual_v2; stability 0.5, similarity 0.85, style 0.2):
  - sem tags de emoção; a emoção vem da pontuação ("...", "!") e de MAIÚSCULAS;
  - PT-BR coloquial ("cê", "tá", "pra");
  - gerar o gancho 1 vez e o corpo 1 vez, e refazer só a frase com problema;
  - o dono aprova o sotaque antes da edição.
- **Música sintetizada:**
  - caixinha de música e piano em valsa nas histórias de emoção;
  - abaixa sozinha embaixo da voz (ducking);
  - fica mais suave e mais macia no momento triste.
- **Efeitos sintetizados:** batida no carimbo, whoosh no corte, pop, latido, ganido, assobio, passos. Nenhum efeito pago.
- **Mixagem:** −14 LUFS integrado, pico real abaixo de −1 dBTP, em duas passadas de loudnorm + limitador.

### 9. Roteiro (fórmula)
- **Gancho** com ≤ 12–17 palavras. Começa pela palavra mais forte e traz contraste ou número ("por TREZE ANOS", "TRÊS noites").
- Contexto curto: lugar e ano em um rótulo.
- Virada no meio. Detalhe que ninguém espera no fim.
- **CTA SIM/NÃO** em forma de pergunta de opinião.
- Última frase que **emenda no gancho**.
- Só fatos da fonte primária. O que o jornal não diz, o vídeo não inventa.
- **Originalidade:**
  - zero vídeo em português sobre o caso (3 buscas no YouTube, abas Vídeos e Shorts, com prints);
  - nenhum vídeo gringo acima de 50 mil visualizações.

### 10. Entrega
- 1080p para publicar; 720p com menos de 4 MB para prévia.
- Capa 1080×1920 com título curto e grande, longe do rosto.
- Título, 3 títulos alternativos, descrição com fonte, tags e comentário fixado.
- Tira de contato.
- Tabela de memes.
- Tabela de movimento.
- Tabela de checagens: pé, terço, texto×rosto, protagonista×faixa, margem, faixa preta, salto.
- Os 12 princípios por plano.
- Fontes.

---

## PARTE 2 — PROMPT CURTO PARA GERADOR DE IMAGEM

> Vertical 9:16 cartoon frame in a layered paper cut-out style: characters look like cut paper stickers with a thin dark outline and a thin cream paper border, paper/felt textured colors with one simple shade, soft drop shadows behind each cut-out. Short, big-headed characters (head about 35–40% of their height, stubby legs, big shoes), huge white round eyes with small dark pupils, rosy cheeks, big round pinkish noses. Set built like a paper diorama: textured cardboard cut-outs standing in real 3D depth (bricks as individual cut paper pieces in red-orange, dark green doors, cream plaster, light stone steps, grey sidewalk slabs, rolling green paper hills in layers), same outline as the characters. The scene fills the whole frame down to the bottom edge. Whole frame with subtle paper grain texture (multiply). Flat lighting, soft elliptical floor shadows. Playful, warm, storybook-documentary mood. No gradients, no glossy 3D, no photorealism. Keep the bottom 22% of the frame free for captions; main character fully visible above it, face in the top third, 5% margin from the edges.

Descrição fixa do narrador, para usar junto (e mandar `referencias/elad_referencia_oficial.jpg` como imagem de referência sempre que a ferramenta aceitar):

> *"Elad: short, big-headed cartoon man (head about 40% of his height, a bit over 2 heads tall), stubby legs and big round-toed brown boots. Wild spiky messy brown hair with loose pointy strands. ENORMOUS round glasses with thick black rims covering half the face, big white eyes with small black pupils. Big round bulbous pinkish-red nose, thick bushy brown moustache, open talking smile, rosy cheeks, big round ears. Short-sleeved teal t-shirt, red neckerchief knotted at the front, khaki-olive safari vest with buttoned flap pockets, olive-green cargo shorts with side pockets. Cheerful and curious, pointing up with his index finger. Paper cut-out sticker look: thin dark outline, thin cream paper border around the figure, paper/felt texture, soft drop shadow."*

**Para o fundo:** o cenário enche o quadro inteiro, até embaixo. O chão continua por baixo da legenda; não deixar a faixa de baixo como papel em branco. A referência termina num cartão creme vazio, e isso não é para copiar.

---

## PARTE 3 — ROTEIRO NOVO (ideia minha): "O cachorro que desobedeceu"

**A história (real).** Em uma fazenda de ovelhas nos morros da Escócia, um menino de dois anos e meio sumiu enquanto a mãe trabalhava na turfa. Vizinhos e a polícia procuraram por três dias, e foram três noites de geada forte. Na manhã do quarto dia, o collie de um pastor vizinho **não voltou quando foi chamado**. O cachorro voltou ao assobio, mas foi embora de novo para o mesmo lado. O pastor foi atrás e achou o menino dormindo num tufo de junco, fraco mas vivo. Ninguém tinha achado o menino porque ele passou por cima de um muro de pedra de 1,5 m, e ninguém imaginou que uma criança daquele tamanho conseguisse.

**Fonte primária:** Evening Post (Wellington, Nova Zelândia), 12/05/1923, "Dog Finds Lost Child", citando o Manchester Guardian — https://paperspast.natlib.govt.nz/newspapers/EP19230512.2.143.14

O jornal dá os nomes dos lugares: o chalé de Kerrhead, na fazenda de Capelfoot, em Tundergarth, Escócia. A polícia veio de Annan. O pastor era **Robert Nichol**, da fazenda vizinha de Craighouse Steads. O jornal **não** dá o nome do menino nem do cachorro, nem a data exata ("recentemente", em 1923).

**Originalidade:** foi a candidata nº 2 da última rodada (33/40). Três buscas no YouTube, abas Vídeos e Shorts, não acharam nenhum vídeo sobre o caso, nem em português nem gringo (print `c_collie.jpg` na página "Elad Quadro a Quadro").

**Nota:** curiosidade 7, emoção 9, originalidade 9, gancho 8 = 33/40.

### Narração (168 palavras, ~58 s a 2,9 palavras/s)

> Esse menino de dois anos sumiu por TRÊS noites de geada... e quem achou foi um cachorro que DESOBEDECEU.
> Escócia, mil novecentos e vinte e três. Uma fazenda de ovelhas.
> A mãe foi pro campo de turfa com o menino e a irmã.
> O pequeno cansou de brincar, deitou no capim... e dormiu.
> Quando voltaram... ele tinha SUMIDO.
> Vizinhos e polícia procuraram três dias. Nada.
> E de noite, o morro congelava.
> No quarto dia, um pastor vizinho, o seu Robert, foi buscar ovelhas fugidas.
> As ovelhas voltaram. O cachorro... NÃO.
> Ele assobiou. O collie veio... e foi embora DE NOVO. Pro mesmo lado.
> O pastor entendeu. E foi atrás.
> No meio do junco... o menino. Dormindo.
> Fraco, gelado... mas VIVO.
> Sabe por que ninguém achou? Ele escalou um muro de pedra de um metro e meio. Ninguém imaginou... e ninguém olhou do outro lado.
> Só o cachorro olhou.
> Cê acha que cachorro sabe quando alguém tá em perigo? Comenta SIM ou NÃO. Porque esse menino de dois anos...

O vídeo volta para "Esse menino de dois anos sumiu por TRÊS noites..." (loop).

### Personagens (folha de modelo de 4 vistas antes de animar)
- **Elad:** narrador; abre e fecha o vídeo ao lado do collie.
- **O collie:** preto e branco, focinho comprido e fino, peito branco felpudo, orelha semi-caída. Teimoso e decidido, com a cabeça sempre virada para "aquele lado". Gesto-assinatura: olha para trás por cima do ombro, como quem diz "vem".
- **Seu Robert Nichol:** pastor, boina de lã, colete de tweed, cajado, bota de cano. Calmo, de poucas palavras. Gesto-assinatura: dois dedos na boca para assobiar.
- **A mãe:** saia longa, xale, lenço na cabeça, pá de turfa. Atitude: aflita, mão na boca.
- **A irmã (5 anos):** vestido e trança. Puxa a saia da mãe.
- **O menino (2,5 anos):** macacão, gorrinho de lã, bochechas enormes. Dorme encolhido e acorda piscando.
- **Os vizinhos e os policiais de Annan:** capacete alto, lanternas. Aparecem em silhueta na busca.

### Cenários (maquete de papel)
1. Morro escocês com urze roxa, muros de pedra seca (os "dykes") e ovelhas em pompom.
2. O chalé de Kerrhead, de pedra cinza, com fumaça na chaminé.
3. O campo de turfa: blocos escuros empilhados e a pá.
4. Morro à noite: azul-escuro, geada branca brilhando, lanternas ao longe.
5. Manhã de neblina com o tufo de junco atrás do muro.

### Decupagem (tempos aproximados; acertar pela narração gravada)

| # | Tempo | Fala | Plano e câmera | Atuação (princípios) | Texto | Meme / som |
|---|---|---|---|---|---|---|
| 1 | 0,0–4,6 | "Esse menino... DESOBEDECEU." | Médio: Elad e o collie sentado. Câmera já entra empurrando (1,6 s) | Elad já gesticula, mostra um gorrinho de lã; encolhe antes do "TRÊS" (antecipação); o collie vira a cara no "DESOBEDECEU" (exagero) | carimbo "3 NOITES" no "TRÊS" | batida no carimbo; latido curto |
| 2 | 4,6–7,6 | "Escócia, 1923... morros." | Geral do morro com ovelhas (≤1,2 s), depois desce até o chalé | ovelhas pastando (ação secundária), fumaça | rótulo "ESCÓCIA, 1923" no alto | vento, balido |
| 3 | 7,6–10,8 | "A mãe foi pro campo de turfa... a irmã." | Médio no campo de turfa | a mãe corta turfa (arco da pá, peso); a irmã brinca com o menino | — | — |
| 4 | 10,8–14,0 | "O pequeno cansou... e dormiu." | **Close do menino** | boceja (antecipação), deita, encolhe e respira devagar (ação secundária) | — | caixinha de música suave |
| 5 | 14,0–16,2 | "Quando voltaram... SUMIDO." | Médio: a mãe vira e o capim está vazio | TAKE de olhão da mãe, mão na boca; a irmã aponta | carimbo "SUMIU" | **meme 1** (choque) |
| 6 | 16,2–19,6 | "Vizinhos e polícia... Nada." | Montagem: lanternas e policiais em silhueta procurando, câmera em pan | cada um procura de um jeito (atitude própria) | rótulo "3 DIAS" | apitos ao longe |
| 7 | 19,6–21,6 | "E de noite, o morro congelava." | Geral noturno curto e depois close na geada | geada crescendo no capim (timing) | — | música cai, vento frio; **meme 2** (frio/tremendo) |
| 8 | 21,6–26,0 | "No quarto dia, um pastor vizinho... ovelhas fugidas." | Travelling de lado: o seu Robert e o collie andando | ciclo de andar, o cajado em arco, o collie trotando no dobro do ritmo | rótulo "4º DIA" | passos, balido |
| 9 | 26,0–29,0 | "As ovelhas voltaram. O cachorro... NÃO." | Médio: ovelhas passam; **close do collie** parado, olhando para longe | o collie não se mexe, só as orelhas giram (atuação contida) | carimbo "NÃO" | **meme 3** (recusa/teimosia) |
| 10 | 29,0–33,4 | "Ele assobiou... Pro mesmo lado." | Médio do seu Robert assobiando; o collie volta correndo e dá meia-volta | dois dedos na boca (gesto-assinatura); squash na virada do collie; olha por cima do ombro | — | assobio, latido |
| 11 | 33,4–35,6 | "O pastor entendeu. E foi atrás." | Travelling acompanhando os dois correndo morro acima | corrida com squash & stretch; boina voa (follow-through) | — | música sobe |
| 12 | 35,6–40,6 | "No meio do junco... o menino. Dormindo. Fraco, gelado... mas VIVO." | **CLÍMAX EM CLOSE:** o junco abre e mostra o menino inteiro no quadro, encolhido, com geada no gorro | o menino abre os olhos piscando e boceja; o collie lambe a bochecha dele; a mão do seu Robert entra e cobre o menino com o colete | carimbo "VIVO" | música bem suave (piano); **meme 4** (choro bom) |
| 13 | 40,6–47,6 | "Sabe por que... do outro lado." | Médio do muro de pedra com régua "1,5 m"; o menino ao lado, pequenininho (escala) | os vizinhos, de lanterna, passam do lado de cá sem olhar por cima (encenação) | rótulo "MURO: 1,5 m"; carimbo "NINGUÉM OLHOU" | **meme 5** (confusão) |
| 14 | 47,6–49,0 | "Só o cachorro olhou." | **Close do collie** em cima do muro, olhando para a câmera | pausa de 0,5 s com respiração e depois pisca (timing) | — | silêncio curto |
| 15 | 49,0–57,5 | "Cê acha... Porque esse menino de dois anos..." | Elad e o collie no mesmo lugar do gancho; no fim, a câmera volta para o enquadramento do quadro 1 | Elad pergunta e aponta o collie; mão no queixo; o collie inclina a cabeça | carimbos "SIM" e "NÃO"; "3 NOITES..." | **meme 6** (pensativo) |

### Ideias de memes (conferir a lista de usados antes; nada repetido)
1. Choque no "SUMIDO".
2. Tremendo de frio no "congelava".
3. Teimosia ou cruzar os braços no "O cachorro... NÃO".
4. Choro emocionado no "VIVO".
5. Confusão/cálculo no "ninguém olhou do outro lado".
6. Pensativo no CTA.

### SEO sugerido
- **Título:** Ele sumiu por 3 NOITES... e um cachorro DESOBEDECEU 🐶 #shorts
- **Alternativos:**
  - O cachorro que não voltou quando o dono chamou 🐶
  - Ninguém olhou atrás do muro... só ele 😳
  - 3 noites de geada e um collie teimoso 🐶❤️
- **Comentário fixado:** Cachorro sabe quando alguém tá em perigo? SIM ou NÃO? 👇🐶

### Antes de produzir
1. Waite aprova o roteiro (mudar o texto depois custa crédito).
2. Gerar a narração com a voz travada: gancho 1 vez e corpo 1 vez. O Waite ouve e aprova o sotaque.
3. Folha de modelo do collie, do seu Robert, da mãe, da irmã e do menino.
4. Animar e medir tudo do item "MEDIR" e entregar como sempre.

**Nada é publicado sem o OK do Waite.**
