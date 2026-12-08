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
