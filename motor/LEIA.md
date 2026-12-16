# Motor de desenho do canal (Elad quadro a quadro + cenários 3D de papel)

Tudo o que é preciso para renderizar os episódios, salvo aqui para não depender da pasta temporária da sessão.

## Montar numa máquina nova
```bash
apt-get install -y synfig ffmpeg rar
pip install numpy scipy pillow
cd motor/v2d && npm install            # three.js 0.160 (cenários)
mkdir -p ../../trabalho && cp -r ../* ../../trabalho/   # ou trabalhar direto numa cópia fora do repo
```
O Playwright com Chromium já vem no ambiente da nuvem.

## Peças
- `kit/personagem.py`: esqueleto e desenho base dos personagens; `kit/sif.py`: camadas Synfig; `kit/render_rapido.py`: render em paralelo com cache;
  `kit/animacao.py`: constantes (S, G, HIP0) e pose de repouso; `kit/estilos.py`: registro de estilos, chapéus de época e ganchos.
- `elad_style.py`, `corpo_v3.py`, `corpo_v5.py`, `cabelo_v3.py`, `cabeca_*.py`, `perfil_v3.py`: o traço do Elad e do elenco.
- `comp_teste.py`: pose composta (`take_pose`) e papel por cima; `plano_gen.py`: motor de planos (câmera, atores, bichos, luz, checagens).
- `v2d/rec_shot.js` + `v2d/*_cen.html`: grava o fundo 3D de cada plano (servidor local + Playwright).
- Episódios: `*_base.py` + `*_planos.py` + `montar_*.py` + `mix_*.py`/`sons_*.py`.

`sif.py`, `render_rapido.py`, `animacao.py`, `estilos.py`, `comp_teste.py`, `porco.py` e `rec_shot.js` foram REESCRITOS em 16/12/2026
(as versões originais estavam só na pasta temporária e se perderam na troca de máquina). Teste: `python3 _teste_elad.py` desenha 3 poses do Elad.

A chave do ElevenLabs NÃO fica no repositório: é cadastrada nas configurações do ambiente (segredo de rede do host api.elevenlabs.io, cabeçalho xi-api-key).
