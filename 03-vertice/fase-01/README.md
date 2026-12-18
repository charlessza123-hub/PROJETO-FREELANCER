# Vértice • Fase 1

**Blockout concluído e aguardando aprovação.** A prancha mostra três renderizações ortográficas da mesma cena. A altura inclui as solas das botas e o volume reservado para o cabelo.

![Vistas frontal, lateral e traseira](Vertice_v02.jpg)

[Baixar a cena pelo botão Download raw file](personagem_v02.blend)

## Conferência

- ✓ A versão inicial permanece em ../fase-00/personagem_v01.blend. Esta versão foi feita no Blender 4.3.2 a partir dela.
- ✓ Piso em Z = 0 e topo em Z = 1,820 m. Largura de 78,8 cm entre as extremidades das luvas em A e profundidade total de 35,2 cm.
- ✓ 95 malhas independentes com 14.038 faces quadrangulares antes da subdivisão. Transformações de malha em identidade. Por peça, a auditoria não encontrou vértices soltos ou coincidentes na tolerância de 0,0000001 m, arestas abertas, faces degeneradas ou orientação de superfície inconsistente.
- ✓ Nenhuma dependência de arquivo externo na cena. Todas as formas, luzes e cores de estudo foram criadas por script. Nenhum modelo, HDRI ou textura de terceiros foi importado.
- ✓ As proporções do corpo e os volumes do equipamento foram comparados com a imagem 2 a partir da gola. A faixa, o rádio e o mosquetão ficam à esquerda do personagem. O braço está mais aberto do que na referência lateral para manter a mesma pose nas três vistas.

## Contornos

Sobreposição aproximada das silhuetas, medida pela área da interseção dividida pela área da união. A máscara da referência é estimada pelo contraste do uniforme com o fundo neutro e a máscara do Blender vem da transparência dos renders. A janela de análise cobre as linhas 160 a 985 da prancha original para excluir a cabeça e a sombra do chão. Esta medida não avalia o rosto, o acabamento ou a qualidade do rig.

| Vista | Sobreposição aproximada |
|---|---:|
| Frente | 95,29% |
| Perfil | 94,47% |
| Costas | 93,59% |

## Limites da etapa

A cabeça lisa só marca a escala. A imagem 1 continua sendo a referência exclusiva dos traços faciais e do cabelo. Há sobreposições intencionais entre sólidos de construção, principalmente no quadril, colete, luvas e botas. As peças não estão prontas para deformação. O figurino definitivo, as texturas, os testes de poses extremas e as 52 formas faciais pertencem às fases posteriores.

## Inspeção e reprodução

No Blender, use 1, 3 e Ctrl+1 no teclado numérico. A coleção 02_Blockout contém os volumes editáveis. Use Alt+Z para inspecionar os encaixes. Não salve sobre uma versão aprovada.

- blockout.py constrói as seções transversais, fecha as superfícies em quads, corrige os contornos e grava uma cena nova. Execute em uma cópia sem a v02.
- validar.py audita a cena reaberta e mede as dimensões após a subdivisão.
- render.py renderiza as três câmeras com fundo transparente, a 640 × 1280 px.
- prancha.py organiza os renders em uma prancha com escala em metros. Requer Playwright para Python e Chromium.
- contornos.py requer NumPy, Pillow e a imagem 2 local. As referências da Fase 0 são sintéticas e ficaram fora do Git. O script lê a prancha sem gerar cópias.

~~~sh
blender -b ../fase-00/personagem_v01.blend --python-exit-code 1 -P blockout.py
blender -b personagem_v02.blend --python-exit-code 1 -P validar.py
blender -b personagem_v02.blend --python-exit-code 1 -P render.py
python prancha.py
python contornos.py /caminho/para/imagem2.png
~~~

Próxima etapa após aprovação da pose, silhueta e distribuição do equipamento — cabeça, cabelo e comparação frontal lado a lado com a imagem 1 em uma nova versão.
