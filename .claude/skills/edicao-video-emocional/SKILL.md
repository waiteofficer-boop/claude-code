---
name: edicao-video-emocional
description: Regras de EDIÇÃO para vídeos emocionais/institucionais em PT-BR (reforma solidária, entregas, depoimentos, compilados, Natal) em 9:16 - escolha de takes (estabilizados, nítidos, mostrando a cena certa), correção de cor e pele, look cinematográfico, rampas de velocidade, legendas e mixagem. Use SEMPRE antes de escolher ou montar takes de material bruto de cliente.
---

# Edição de vídeo emocional - regras do Waite

Vale para qualquer vídeo montado a partir de material bruto do cliente
(iPhone, Canon, Insta360, drone etc.). Antes de entregar, confira cada item.

## 1. Escolha dos takes (OBRIGATÓRIO antes de colocar qualquer take)

Nunca pegue um take "aleatório" nem um trecho só porque cabe no tempo.
Para CADA take que entra no corte:

1. **Assista/olhe o take inteiro** antes de escolher o trecho. Faça uma
   folha de contato do take (1 quadro a cada 0,5 s) e veja o que acontece
   em cada momento.
2. **Escolha a parte do take que vale**: o trecho que mostra a cena de
   verdade (o ambiente, a pessoa, a reação, o antes/depois). Descarte:
   - câmera apontando pro chão, pro teto ou pra parede sem nada;
   - começo/fim do take com a câmera sendo levantada, abaixada ou virada;
   - chicotes (pan rápido), reenquadramento no meio, mão na frente;
   - foco procurando, exposição mudando.
3. **Nitidez**: só entra take focado. Meça (Laplaciano médio em quadro
   cinza 360x640) e confira um recorte 100% no centro. Desfocado ou com
   motion blur forte → troca por outro take do mesmo momento.
4. **Estabilidade**: analise o movimento do trecho escolhido
   (`vidstabdetect`). Se estiver um pouco tremido, **aplica estabilizador**
   (`vidstabdetect` + `vidstabtransform`, smoothing ~15-30, zoom só o
   necessário pra esconder borda). Se estiver muito tremido nem com
   estabilizador fica bom → escolhe outro trecho/take.
   Estabilize sobre o quadro inteiro da fonte ANTES de recortar pra 9:16.
5. Depois de renderizar, **confira o segmento pronto** (quadro do início,
   meio e fim). Se algum mostrar chão, borrão ou tremida, refaça.

## 2. Cor

- **iPhone HDR (HLG, `arib-std-b67` / `bt2020`)**: SEMPRE converter pra SDR
  com tonemap antes de qualquer grade. Sem isso fica lavado, chapado e
  amarelado. Receita que funcionou:
  `zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
  Confira com `ffprobe -show_entries stream=color_transfer` em toda fonte.
- **Tom de pele natural**: nada de pele amarelada/laranja. Balanço de
  branco automático pelos neutros e, se ainda puxar pro amarelo, tira
  amarelo/verde dos médios. Compare pele entre takes da mesma pessoa.
- **Look cinematográfico** coeso no vídeo todo: contraste em S suave,
  pretos levemente levantados, sombras um pouco frias, altas um pouco
  quentes, amarelos menos saturados, vinheta leve. Não esquentar a imagem
  inteira (deixa a pele amarela).
- Câmeras diferentes (iPhone, Canon, Insta360) têm que parecer o mesmo
  filme.

## 3. Ritmo e velocidade

- Rampa de velocidade (começa rápido, termina devagar) em ALGUNS takes,
  não em todos: abertura, revelações, sorrisos, fim de montagem, entrega.
  Fontes 24 fps precisam de interpolação pra 60 antes da rampa.
- Falas sincronizadas (pessoa falando na câmera) ficam em velocidade normal.
- Compilado = um pouco de CADA entrega/casa. Se o material só tiver poucas
  casas, avisar o Waite e pedir o resto.

## 4. Legendas

- Baixas (MarginV ~250 em 1080x1920), nunca em cima do rosto.
- Estilo padrão: Inter Display SemiBold, branca, frase com inicial
  maiúscula, contorno suave borrado, sem cores de destaque.
- Sem laranja (cores do Avante). Sem textos sobrepostos.

## 5. Áudio e entrega

- Trilha emocional (piano/cordas); Envato via a outra sessão quando der.
- Voz limpa (NR + compressor), trilha abaixando sob a fala.
- Mix em -14 LUFS, true peak -1,5.
- Entregar: versão ALTA + versão leve + zip das faixas (MP3, stems
  separados, mesmo dB da mix, todos começando no 0).
