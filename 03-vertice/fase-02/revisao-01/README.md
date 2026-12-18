# Vértice · Fase 2 · Revisão 01

**Em andamento.** Aguardando avaliação artística da cabeça em repouso. A v03 está preservada na pasta anterior.

![Antes e depois na mesma câmera frontal](Antes_depois.jpg)

![Versão revisada em três quartos e de frente](Vertice_v03_1.jpg)

[Baixar a cena no GitHub](personagem_v03_1.blend) · [Comparador local](Comparar_v03_1.html)

## Como conferir

No GitHub, abra o arquivo e clique em **Download raw file**. No Blender 4.3.2, use **F12** para calcular a imagem com iluminação e materiais. Para ver a lateral, orbite a vista com o botão central do mouse. Se precisar deslocar as peças juntas, selecione **CTRL_Cabeca** no Outliner. O grupo inclui pescoço, olhos, cabelo, sobrancelhas e barba. Ele move as dez peças rigidamente. Para voltar ao encaixe original, use Alt+R e recoloque o controle em X = 0, Y = 0, Z = 1,56 m.

Baixe o HTML e abra-o no navegador. **Antes e depois** mostra a v03 à esquerda. **Carregar retrato aprovado** lê a Imagem 1 de 1199 × 1312 px no dispositivo e **Linhas de comparação** realça os marcos faciais. A referência original fica fora do repositório.

## O que mudou

A auditoria anterior verificava se as superfícies estavam fechadas, mas permitia faces que se atravessavam. A revisão reposiciona os globos oculares, ajusta as pálpebras e suaviza os cruzamentos internos dos lábios. Também altera a orientação das orelhas, a projeção da ponta nasal e a transição do cabelo nas têmporas e na nuca. A gola provisória está um pouco mais baixa para deixar a mandíbula visível.

| Pares de faces em interseção na malha subdividida em repouso | v03 | v03.1 |
|---|---:|---:|
| Cabeça, excluindo faces com vértices em comum | 326 | 0 |
| Olho esquerdo com a cabeça | 440 | 0 |
| Olho direito com a cabeça | 390 | 0 |

- ✓ Na v03.1, os mesmos testes também deram zero na geometria base. A rotação de teste do grupo manteve as dez peças alinhadas e a câmera independente.
- ✓ As 96 malhas passaram na verificação individual de fechamento, orientação, volume, quads, vértices soltos e duplicados na tolerância de 0,1 µm. Altura aproximada de 1,82 m. São 4.423 quads na cabeça antes da subdivisão e 46.850 curvas de pelos e cabelo.
- ✓ Textura provisória de pigmentação incorporada, com 1536 × 1536 px. A cena abre sem dependências externas.
- ✗ A semelhança ainda depende de aprovação. A Imagem 1 é frontal. A projeção das orelhas, o perfil e a nuca foram estimados. A abertura dos olhos e a forma dos cachos ainda diferem do retrato.
- ✗ A camisa e a gola de estudo ainda cruzam internamente a base do pescoço. O encaixe do figurino e a pele 4K ficam para a Fase 3. Expressões, poses e deformações dependem das fases de rig.

A única referência da cabeça foi o retrato sintético aprovado. A base hm08 e a morfologia MakeHuman são CC0, com [origens e autoria na documentação da v03](../README.md#escopo-e-procedência). Não foram adicionados ativos externos.

## Reprodução

Em uma cópia de trabalho, mantenha a v03 e Comparar.html na pasta acima. O script revisar.py parte da cena anterior e recusa sobrescrever o destino. O comando abaixo grava uma cópia com outro nome. validar_revisao.py testa a geometria reaberta e a rotação do grupo. render.py gera os dois retratos. prancha.py monta as pranchas e o comparador com o arquivo comparador.tpl, Playwright e Chromium. A variável opcional RETRATO permite testar a seleção da Imagem 1 localmente.

~~~sh
SAIDA=teste.blend blender -b ../personagem_v03.blend --python-exit-code 1 -P revisar.py
blender -b teste.blend --python-exit-code 1 -P validar_revisao.py
blender -b teste.blend --python-exit-code 1 -P render.py
python prancha.py
~~~
