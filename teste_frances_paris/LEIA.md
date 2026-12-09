# Teste do canal de francês: gare de Paris (14,4 s, quadro a quadro, só código)

- `TESTE_PARIS_FRANCES_mudo.mp4`: 1080×1920, 24 qps, 346 quadros, 14,4 s, SEM áudio (o áudio em francês entra no PC).
- `folha_olho_boca_4_quadros.jpg`: 4 quadros seguidos de olho e boca (Elad falando, take do Elad, grito do guarda, guarda alisando o bigode).
- `tira_contato.jpg`: 1 quadro a cada 0,8 s.
- `codigo/`: cenário three.js (`paris_cen.html`), tabela de atuação e câmera (`paris.py`), motor (`plano_gen.py`, com o modo "uns": desenho novo a cada quadro).

Como é feito: o cenário 3D sai do three.js com sol direcional e sombras reais. O Elad e o guarda são redesenhados do zero em cada um dos 346 quadros (24 desenhos/s, contorno que treme a cada desenho), pela tabela de atuação em `paris.py`, sem recorte nem boneco de imagem. A sombra dos personagens no chão tem o formato do desenho e vai na direção oposta ao sol.
Boca: segue os tempos de palavra mandados, sílaba a sílaba (visemas do francês).
Pé travado: medido quadro a quadro, nenhum pé parado desliza mais de 2 px.
