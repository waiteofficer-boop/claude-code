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
