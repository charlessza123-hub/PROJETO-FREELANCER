# Vértice · Retrato v03.2

**Fase 2 em andamento.** Revisão artística da cabeça para aprovação. A v03.1 continua disponível na pasta anterior.

![Duas vistas do retrato em Cycles](Vertice_v03_2.jpg)

[Retrato frontal](Frente.jpg) · [Três quartos](Tres_quartos.jpg) · [Antes e depois](Antes_depois.jpg) · [Cena do Blender](personagem_v03_2.blend) · [Comparador](Comparar_v03_2.html)

## Uma cabeça na mesma cena

![Cabeça e personagem na mesma luz](Encaixe.jpg)

[Render de corpo inteiro](Corpo.jpg) · [Registro de identidade](identidade.json)

As três vistas usam o mesmo objeto **Cabeca** da coleção **04_Cabeca**. No enquadramento de corpo inteiro, a câmera **CAM_Retrato** recua de Y = −1,021 m para Y = −5,31 m e aponta para o centro do personagem. A altura da câmera, a lente, o foco nos olhos, a abertura, a iluminação e o gerenciamento de cor são mantidos. O corpo é o estudo de proporções, com materiais provisórios. A cabeça e o pescoço já formam uma malha contínua, com o mesmo material de pele. A transição de tom no pescoço precisa de avaliação visual.

**Preservação da identidade.** O arquivo identidade.json registra os hashes SHA-256 das coordenadas de repouso, da conectividade das faces, das UVs e do arquivo de cor incorporado. Aprovada a cabeça, este registro será a referência para verificar sua continuidade no corpo. A preparação dos mapas 4K deverá preservar a textura de origem e o desenho do rosto. A comparação binária não substitui a aprovação visual.

## Como conferir

Baixe a cena com **Download raw file**. Use Blender 4.3.2 e pressione **F12** para calcular a luz, os fios e a refração. A vista sólida serve para conferir a geometria. Mantenha o conjunto de recursos **Experimental** do Cycles para usar a subdivisão adaptativa. O controle **CTRL_Cabeca** move as peças em conjunto para inspeção. Ele inclui a base do pescoço e o alvo de foco. Os testes de movimento virão com o rig.

Baixe o HTML e abra no navegador. **Antes e depois** compara a v03.1 ortográfica com a nova perspectiva. **Ampliar o rosto** facilita conferir a linha d’água, as sobrancelhas e os poros. **Carregar Imagem 1** lê o retrato sintético aprovado de 1199 × 1312 px no seu dispositivo. Nenhuma referência original está incorporada ao comparador. Perspectiva, luz e enquadramento mudam entre as versões.

![Comparação entre a v03.1 e a v03.2](Antes_depois.jpg)

## Seis ajustes

| Área | Configuração do retrato |
|---|---|
| Luz e câmera | Cycles, AgX com contraste médio alto, 95 mm, f/4 e foco nos olhos. O HDRI fornece luz ambiente e reflexos. A luz principal mede 110 × 135 cm e a de contorno mede 32 × 87 cm. Um pequeno difusor vinculado às córneas produz o reflexo dos olhos. O fundo em degradê é visível apenas pela câmera. |
| Pele | Random Walk (Skin), raio RGB relativo de 1,00 / 0,39 / 0,21, escala de 1,8 mm, peso de 0,29 a 0,63 conforme a região. Máscaras controlam o rubor, a órbita e o brilho da zona T. |
| Microdetalhe | Atenuação das sombras e brilhos do atlas anterior por estimativa local de luminância. Ruídos em escalas distintas dão variação de cor, poros e linhas finas. Bump e deslocamento de escala 0,068 mm, com subdivisão adaptativa. |
| Olhos | Córneas independentes com IOR 1,376, rugosidade 0,012 e transmissão total. Reflexos das fontes reais da cena, íris com fibras radiais e borda escura, esclera marfim com vasos periféricos, cílios, carúnculas e duas curvas de menisco lacrimal. |
| Fios | 51.811 curvas de cabelo, barba, sobrancelhas e cílios. Principled Hair BSDF com variações de pigmento e rugosidade, fios soltos, densidade maior no queixo e pontas de sobrancelha com transparência gradual. |
| Forma e transição | Pequenas assimetrias nas sobrancelhas, nos sulcos e nos cantos da boca. Quatro anéis novos de quads estendem a base do pescoço aos trapézios sob o tecido. Gola vazada com dobras e acabamento de zíper. |

## Aceite e limites

- ✓ Escala métrica, altura de 1,82 m e 135 malhas verificadas individualmente. A malha da cabeça tem 4.631 quads antes da subdivisão. Sem bordas abertas, normais inconsistentes, volumes negativos, faces degeneradas, vértices soltos ou duplicados na tolerância de 0,1 µm.
- ✓ Na pose neutra, a verificação da base e da malha subdividida não detectou cruzamentos entre faces sem vértices em comum na cabeça, nos olhos ou nas córneas. Não foram encontrados cruzamentos dos olhos ou das córneas com a cabeça. Na malha subdividida, as córneas não cruzam os globos e o pescoço não cruza a gola. As carúnculas são peças próprias, embutidas nos cantos das pálpebras. Elas não cruzam as córneas nem os globos.
- ✓ Cena reaberta com os dois mapas incorporados e sem dependências ausentes. A rotação rígida de teste preservou o alinhamento das 22 peças de malha e curvas do grupo.
- ✗ A semelhança aguarda avaliação. Perfil, profundidade das orelhas e nuca continuam estimados com base na única vista frontal autorizada. A atenuação de luz gravada é aproximada. Restam variações de tom na pele e diferenças no penteado.
- ✗ A camisa provisória ainda intercepta internamente o volume dos trapézios, com 308 pares de faces na malha subdividida. A integração definitiva com o tórax e a roupa, a revisão das UVs e os mapas 4K ficam na Fase 3. A pigmentação atual tem 1536 × 1536 px.
- ✗ Os testes geométricos examinam as malhas antes do microdeslocamento de render. Expressões, peso de ossos e poses extremas ainda não foram testados.

## Fontes

O único insumo visual do rosto é a pigmentação derivada da Imagem 1 sintética aprovada. A Imagem 2 orientou a roupa do pescoço para baixo. O ambiente serve apenas para iluminação.

- [Studio Small 08](https://polyhaven.com/a/studio_small_08) de Sergej Majboroda, [Poly Haven CC0](https://polyhaven.com/license). HDR de 1024 × 512, MD5 de distribuição `de3ba64222895aca876b1d1c2e0cf81a`.
- [MakeHuman hm08](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj), Data Collection AB, Joel Palmius e Jonas Hauquier, e [morfologia base](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/targets/macrodetails/african-male-young.target), Manuel Bastioni e equipe MakeHuman, ambos CC0.
- Pigmento de estudo, materiais, luzes adicionais, fios e geometria de acabamento produzidos localmente. Nenhuma foto de outra pessoa foi utilizada.

## Reprodução técnica

A cena pronta dispensa scripts. Para reproduzir em uma cópia da pasta, mantenha a pasta irmã revisao-01 com a v03.1 e o comparador anterior. O script retrato.py lê o atlas já incorporado, modela a transição, cria materiais e câmera e grava outra cena. O arquivo de destino não é sobrescrito. validar.py testa a cena reaberta. identidade.py confere os dados contra o registro salvo. foto.py renderiza a vista escolhida sem salvar mudanças no Blender.

A cena está configurada com 96 amostras. Os JPEGs de revisão usam 30 amostras na frente, 26 em três quartos e 20 na vista de corpo inteiro. Como a distribuição local do Blender não inclui Open Image Denoise, oidn_render.py executa a redução de ruído por CPU no fim do render, preservando 5% da amostra original. No Blender oficial, habilite a redução de ruído de render para obter um acabamento semelhante. Para reproduzir os JPEGs use ImageMagick 6, Python com NumPy e oidn 0.2.1 em Linux x86-64. prancha.py usa Playwright e Chromium para testar a interface e montar as três pranchas. A variável RETRATO é opcional para testar a seleção local da imagem aprovada.

~~~sh
curl -fLO https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/studio_small_08_1k.hdr
blender -b personagem_v03_2.blend --python-exit-code 1 -P identidade.py
SAIDA=estudo.blend blender -b ../revisao-01/personagem_v03_1.blend --python-exit-code 1 -P retrato.py
blender -b estudo.blend --python-exit-code 1 -P validar.py
NOME=Frente PCT=92 N=30 blender -b estudo.blend --python-exit-code 1 -P foto.py
NOME=Tres_quartos ANG=.72 PCT=84 N=26 blender -b estudo.blend --python-exit-code 1 -P foto.py
CORPO=1 NOME=Corpo PCT=90 N=20 blender -b estudo.blend --python-exit-code 1 -P foto.py
NOME=Corpo python oidn_render.py
NOME=Frente python oidn_render.py
NOME=Tres_quartos python oidn_render.py
python prancha.py
~~~
