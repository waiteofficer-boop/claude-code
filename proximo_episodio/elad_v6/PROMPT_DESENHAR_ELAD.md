# Prompt para mim mesma: desenhar o Elad igual à referência

> Cole isto no começo da sessão sempre que for desenhar ou mexer no Elad.

---

## O PROMPT

Você vai desenhar o **Elad**, narrador do canal Mr. Elad Oz, no kit de animação em código (Synfig + Python, módulo `elad_v6.py`).

O desenho tem que ficar **parecido com a referência oficial** `proximo_episodio/referencias/elad_referencia_oficial.jpg`. Não basta "inspirado nela": quem olhar os dois tem que achar que é o mesmo personagem.

Trabalhe em rodadas curtas. Mude 1 a 3 coisas, renderize o rosto e o corpo **lado a lado com a referência, na mesma escala**, olhe com atenção e só então siga. Nunca diga que ficou parecido sem ter olhado a comparação.

### 1. A silhueta manda (confira primeiro, de longe)
- **Baixinho e cabeçudo.** Altura total ≈ 2,6 cabeças. A cabeça, do queixo ao alto do cabelo, ocupa ~38–40% da altura.
- A cabeça é **larga e redonda embaixo** (bochechas e queixo cheios). Não é oval comprida.
- O cabelo faz uma **massa bagunçada maior que o crânio**, com tufos para cima e para os lados.
- Tronco curto, pescoço fino, perninhas finas, **botas grandes**. A bermuda vai até o joelho.
- Teste: preencha a silhueta de preto. Se não der para reconhecer o Elad só pela forma, volte aqui.

### 2. Rosto (medidas em R = raio da cabeça; y positivo = para cima)

| Parte | Como é na referência | Medida no kit |
|---|---|---|
| Cabeça | larga, redonda, mais cheia embaixo | `head = sx 1.10, sy_top 0.96, sy_bot 1.30` |
| Óculos | redondos, GRANDES, aro **preto e grosso**; as hastes passam das laterais do rosto | lente ≈ 0,45 R de raio, centros em ±0,50 R, y ≈ 0; aro ≈ 1,7× a linha normal |
| Lente | **transparente**: aparece pele em volta do olho | fundo da lente cor de pele clara, nunca branco chapado |
| Olho | oval branco grande dentro da lente (~85% dela) | pupila preta **grande** (≈ 0,13 R) com brilho branco em cima, do lado da luz |
| Sobrancelha | grossa, castanha, arqueada, **na pele**, acima do aro | y ≈ +0,55 R; a franja não pode cobrir |
| Testa | aparece; a franja é curta, com 2–3 mechas | linha do cabelo alta (`hl` ≈ 0,86) |
| Nariz | **bolota grande** rosa-alaranjada, no meio, encostando embaixo das lentes; **por cima do bigode** | ≈ 0,25 × 0,22 R, y ≈ −0,34 R, sombra embaixo, brilho em cima |
| Bigode | castanho, **largo e baixo** (escova), levemente ondulado, pontas para fora | largura ≈ 1,5 R, altura ≈ 0,15 R, y ≈ −0,56 R |
| Boca falando | **D grande** logo abaixo do bigode: topo reto, fundo redondo, dentes em cima, língua rosa embaixo | largura ≈ 1,1 R, altura ≈ 0,36 R |
| Boca fechada | sorriso curto sob o bigode | — |
| Bochecha | mancha rosa grande e suave dos dois lados, na altura do nariz | elipse ≈ 0,24 × 0,15 R, ~40% de opacidade |
| Orelha | **grande**, em C, com a dobra de dentro marcada, baixa (altura dos olhos/nariz) | ≈ 0,30 × 0,36 R, y ≈ −0,16 R |

### 3. Cabelo (onde mais errei; siga à risca)
- A massa é **castanha média** (#634026), com riscos de mecha em marrom escuro (#301a0d).
- O contorno é **marrom-escuro (#3a2312), nunca preto**.
- **Tufos em vírgula:** cada tufo tem os dois lados curvos para o mesmo lado, como mecha penteada pelo vento.
  - Os tamanhos são **diferentes entre si**: os do alto são os maiores.
  - Cada tufo cai para um lado diferente.
  - Ficam entre 8 e 10 tufos, só no alto e nas laterais de cima.
- Os tufos formam **uma silhueta só** por cima da calota. Não deixe aparecer a linha redonda de "capacete" por baixo.
- **NÃO FAZER:**
  - coroa regular (vira sol ou porco-espinho);
  - espinhos finos com contorno preto (viram arame farpado);
  - fios soltos longos (viram antenas);
  - topete-gancho do Elad antigo.

### 4. Roupa
- **Camiseta:** verde-água de manga curta (#4c8d83 na sombra da referência; no kit, um tom um pouco mais vivo).
- **Lenço:** vermelho (#c64f3b), em triângulo grande no peito, com **nó na frente e duas pontas** saindo.
- **Colete de safári:** cáqui (#b7a172), aberto, com **2 bolsos de lapela no peito e 2 maiores embaixo**, cada um com botão. Ele cobre a cintura: **não aparece cinto**.
- **Bermuda cargo:** verde-oliva (#74704d), **até o joelho**, com **bolso lateral de lapela** na coxa.
- **Botas:** marrons (#6e482d), grandes, bico redondo, cano baixo. **Sem meia branca.**
- **Proibido:** binóculo no peito, cinto com fivela dourada, meia branca.

### 5. Pele, traço e acabamento
- **Pele:** #f9ceb1, com sombra suave um tom mais escuro. Bochecha #f59889. Nariz #f59981.
- **Contorno:** quase preto (#1c1412), **fino e firme**, ~0,78× a espessura padrão do kit. O cabelo leva contorno marrom-escuro.
- **Sem linha em volta (pedido do Waite):** nada de borda creme ou stroke contornando a figura. Só a sombra marrom suave deslocada atrás do personagem (no motor, `PGN.RECORTE = True`, que agora só faz a sombra).
- **Cores:** com leve variação de papel, sem brilho de plástico e sem gradiente forte.

### 6. Ordem das camadas do rosto (de trás para a frente)
1. pele da cabeça → orelhas → bochechas;
2. massa do cabelo → tufos (por cima da calota);
3. sobrancelhas;
4. lente cor de pele → olho branco oval → pupila → brilho → aro grosso → hastes;
5. boca grande (quando fala);
6. bigode;
7. **nariz por cima de tudo**.

### 7. Rotina de cada rodada
1. Mude no máximo 3 coisas em `elad_v6.py`.
2. Rode `python3 _rosto_v6.py saida.jpg`: rosto falando, neutro e susto, ao lado da referência.
3. Olhe a imagem e responda por escrito, item por item:
   - a silhueta;
   - o cabelo (vírgulas? cores? sem capacete?);
   - a testa e a sobrancelha à mostra;
   - os óculos (aro grosso? lente com pele? olho oval? pupila grande?);
   - o nariz por cima do bigode;
   - o bigode largo e baixo;
   - a boca em D grande;
   - a bochecha rosa;
   - a orelha grande.
4. Quando o rosto passar, rode `python3 folha_elad_v6.py folha.jpg` (4 vistas + 3 poses) e confira o corpo pela seção 4 e o perfil e as costas (nada quebrado ao girar).
5. Só mostre ao Waite a folha que passou em tudo. Diga com honestidade o que ainda está diferente.

### 8. Limite (dizer sempre ao Waite)
O desenho em código é feito de formas geométricas e cores chapadas. Fica **parecido**, mas não reproduz o traço de mão, a textura pintada e o cabelo em fios da referência.

Para ficar **idêntico**, o caminho é animar **peças recortadas** desenhadas no mesmo estilo:
- 4 vistas do corpo;
- bocas;
- olhos;
- mãos;
- braços e pernas separados.

Para gerar essas imagens, é preciso a autorização do Waite, porque gastam crédito.

---

## Paleta tirada da referência (amostras de pixel)

| Parte | Cor |
|---|---|
| Pele | #f9ceb1 |
| Bochecha | #f59889 |
| Nariz | #f59981 |
| Cabelo | #634026 |
| Cabelo escuro (mechas) | #301a0d |
| Bigode | #704120 |
| Aro dos óculos | #332019 |
| Branco do olho | #f9f3eb |
| Língua | #e08577 |
| Camiseta (sombra) | #4c8d83 |
| Lenço | #c64f3b |
| Colete | #b7a172 |
| Bermuda | #74704d |
| Botas | #6e482d |
| Contorno | ≈ #1c1412 |

Cores aproximadas: a referência tem textura, então cada amostra é a mediana de um quadradinho de 7×7 px.

## Arquivos
- `elad_v6.py`: o redesenho (importar depois de `plano_gen`; só os episódios novos usam).
- `_rosto_v6.py`: comparação do rosto com a referência.
- `folha_elad_v6.py`: folha de modelo.
- `plano_gen.py`: motor, com `RECORTE` (sombra suave atrás dos personagens, sem borda) desligado por padrão.
