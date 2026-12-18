# Vértice • Fase 2

**Cabeça modelada, aguardando aprovação artística.** A cena abre na câmera de retrato. O corpo da v02 permanece em blockout. As duas vistas de estudo foram renderizadas no Blender com a mesma malha, os mesmos fios e a mesma iluminação.

A cena personagem_v03.blend, a prancha Vertice_v03.jpg e o visualizador Comparar.html compõem o pacote visual separado. Esta revisão inclui os scripts e o relatório.

Baixe o HTML com o botão **Download raw file** e abra no navegador. Ele mostra as duas vistas de início. Em **Carregar retrato aprovado**, escolha a Imagem 1 da conversa, com 1199 × 1312 px. Ela substitui a vista em três quartos à esquerda. **Linhas de comparação** destaca a altura dos olhos, da base nasal, dos lábios e do queixo. A leitura é local e não envia a referência à rede. O pacote visual contém os renders e o material derivado da pele. O retrato original fica fora do Git.

## Conferência

- ✓ A Fase 1 aprovada está preservada na pasta irmã fase-01. O topo do penteado permanece a 1,82 m do chão, com desvio inferior a 0,01 mm nos pontos de controle.
- ✓ A Imagem 1 foi a única referência visual da cabeça. A comparação frontal guiou os olhos, a linha de cabelo, a falha na sobrancelha esquerda, a largura da mandíbula e as proporções do nariz e da boca.
- ✓ A malha da cabeça inclui as orelhas e o pescoço, com 4.423 quads antes da subdivisão. Os dois olhos são malhas separadas com 1.920 quads cada. A cena inclui 35.050 curvas entre cabelo, sobrancelhas, barba e bigode.
- ✓ A auditoria ao reabrir a v03 verificou as 96 malhas individualmente. Não detectou bordas abertas, orientação inconsistente das faces, volume negativo, vértices soltos ou coincidentes na tolerância de 0,1 micrômetro, faces degeneradas ou faces com mais ou menos de quatro lados.
- ✓ Mapa de pigmentação provisório de 1536 × 1536 incorporado ao arquivo. Sem arquivos externos ausentes.
- ✗ A aprovação visual ainda está pendente. A profundidade do nariz, orelhas, nuca e crânio é estimada. Os cachos estão mais fechados, o acabamento das pálpebras e a densidade da barba ainda diferem da referência. A marca da sobrancelha é representada por cor e pela distribuição dos fios.

## Escopo e procedência

A Imagem 1 é o retrato sintético aprovado na Fase 0. Não foram usadas imagens de outras pessoas. A topologia e o ponto de partida anatômico são adaptações de dois ativos CC0 do MakeHuman, com hashes verificados em base.py.

- [Malha hm08](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj) • Data Collection AB, Joel Palmius e Jonas Hauquier.
- [Morfologia base](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/targets/macrodetails/african-male-young.target) • Manuel Bastioni e equipe MakeHuman.

O script ajusta a forma e transfere a pigmentação frontal com um bake de emissão do Blender, sem incluir o arquivo de referência na cena. A pele ainda incorpora parte da iluminação da referência. O cabelo e os pelos foram gerados em curvas no Blender. As luzes são procedurais e não usam HDRI. A íris usa ruído procedural e um reflexo de estúdio simulado.

A malha está em repouso. Nem a junção sob a gola nem a movimentação de olhos, boca ou fios foi validada para animação. Estes testes dependem do rig. O arquivo ARKIT_52.txt da cena lista os canais previstos para a Fase 5. Não há shape keys instaladas nesta fase.

## Scripts

Rode em uma cópia de trabalho. O arquivo pronto não depende dos scripts.

- validar.py confere a geometria, a escala e as dependências. render.py renderiza Frente.jpg e Tres_quartos.jpg na pasta do script, sem gravar alterações na cena.
- prancha.py monta Comparar.html com o modelo comparador.tpl e os dois renders. Usa Playwright e Chromium. Se a variável RETRATO estiver definida, testa também a comparação em memória e imprime a captura em base64 no terminal. Deixe-a desativada para gerar apenas as peças de apresentação.
- base.py lê os dois ativos CC0 no diretório MH. fit.py usa NumPy e SciPy para ajustar o volume por interpolação, fechar a base do pescoço e criar head.npz.
- cabeca.py substitui apenas os volumes provisórios de cabeça e pescoço da v02, cria olhos e fios, prepara o atlas de cor e empacota os recursos. Para reconstruir, use uma pasta de trabalho nova com os scripts. Defina RETRATO como caminho local da Imagem 1 e MH como a pasta dos dois ativos. Se já existir pigmento.png ele será reutilizado. O script recusa sobrescrever a cena de destino.

~~~sh
blender -b personagem_v03.blend --python-exit-code 1 -P validar.py
blender -b personagem_v03.blend --python-exit-code 1 -P render.py
python prancha.py
~~~

Reconstrução opcional em diretório separado com os insumos acima e a Fase 1 disponível na pasta irmã.

~~~sh
python fit.py
EXPORT=prova.blend VIEWS=0 blender -b ../fase-01/personagem_v02.blend --python-exit-code 1 -P cabeca.py
~~~

O próximo passo, após aprovação, é desenvolver o corpo, o figurino e os materiais 4K na v04.
