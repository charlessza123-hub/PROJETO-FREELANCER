# Ícaro • demonstração técnica

![Prancha de apresentação](Icaro.jpg)

[Vídeo curto](Estudo.mp4) · [Cena editável](Icaro.blend)

Baixe o arquivo pelo botão Download raw file no GitHub. Abra no Blender 4.3.2. A câmera inicial mostra o retrato. Use a barra de espaço para ver a piscada no quadro 15 e o sorriso no 37. Para ver o corpo inteiro, defina “04 • Giro” como câmera ativa. Os controles estão em Dados do objeto → Shape Keys na malha “01 • Ícaro”. Desative as curvas da ação facial para testar livremente os controles animados. O rig é FK e os materiais são procedurais.

## Limites da demonstração

Adaptação do modelo humano MakeHuman, com roupa de piloto e iluminação próprias. A malha, a morfologia, o esqueleto, os pesos e as poses de origem são do [MakeHuman](https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data), sob CC0. Créditos a Data Collection AB, Joel Palmius, Jonas Hauquier, Manuel Bastioni e equipe MakeHuman. Não apresentar como escultura feita do zero.

Os 52 canais seguem a nomenclatura facial ARKit com deslocamentos aproximados. Ainda é preciso validar isoladamente as expressões e suas combinações com captura real e áudio, corrigir eventuais interseções da roupa, ajustar olhos e boca e testar a transferência para Rigify ou Mixamo. Não há sincronia labial com áudio neste estudo. A semelhança, o cabelo, o figurino e os mapas de textura finais dependem das duas referências do cliente.

## Reprodução opcional

Em Linux, com Python 3, NumPy, SciPy, Blender 4.3.2, FFmpeg e curl, rode dentro desta pasta em uma cópia de trabalho. Os comandos regeneram a cena e as imagens. O download verifica os dados CC0 com SHA-256 antes do uso. Use apenas o model.dat gerado localmente pelo geom.py.

```sh
sh assets.sh && python geom.py && blender -b --python-exit-code 1 -P scene.py
blender -b Icaro.blend --python-exit-code 1 -P check.py
mkdir -p frames
blender -b Icaro.blend --python-exit-code 1 -P movie.py
ffmpeg -framerate 17 -i frames/%03d.png -vf "hqdn3d=7:6:4:4,format=yuv420p" -movflags +faststart -crf 17 Estudo.mp4
```

## Rascunho para Felipe

Felipe, preparei um estudo em Blender com uma base humana do MakeHuman adaptada, 52 controles faciais e um teste de movimento. Posso mostrar o giro e a transição de expressão. Para o seu personagem, usaria a primeira imagem para rosto e cabelo e a segunda apenas do pescoço para baixo. Antes de fechar valor e prazo, você consegue compartilhar as duas referências e dizer qual ferramenta vai transmitir os dados faciais? Assim consigo dimensionar a fidelidade do modelo e o teste de animação no seu fluxo.
