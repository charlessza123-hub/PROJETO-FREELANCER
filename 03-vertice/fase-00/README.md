# Vértice • Fase 0

**Preparação concluída. Aguardando aprovação artística.** Estudo autoral de um operador tático de resgate em montanha. A cena inicial é um arquivo de preparação, sem malha, rig ou texturas. O estudo Ícaro permanece independente.

## Referências e procedência

- ✓ Imagem 1, retrato frontal sintético de 1199 × 1312 px. Olhos e orelhas visíveis, cabelo completo, pele com textura e cicatriz na sobrancelha esquerda do personagem. Usar exclusivamente para cabeça, cabelo e pele. O perfil facial não foi documentado.
- ✓ Imagem 2, prancha sintética de 1536 × 1024 px. Usar somente abaixo do pescoço. Vistas frontal, lateral e traseira com botas inteiras. O perfil registra os braços mais próximos do corpo. Para a pose em A, prevalecem a frente e as costas. A prancha permite definir volumes, mas não resolve a trama dos tecidos em 4K.
- As duas imagens foram criadas no ChatGPT para este projeto fictício e estão na conversa. O retrato sintético orientou a segunda geração. Não foram usadas fotos de pessoas reais, modelos, texturas ou HDRIs externos. Nenhuma imagem integra o repositório ou o arquivo Blender. Não foram criadas cópias adicionais de trabalho.
- As referências não são renders da cena. Originais mantidos para aprovação. A limpeza de cópias de trabalho deve ser conferida novamente na entrega final.

## Decisões propostas

Nome provisório Vértice. Altura total de 1,82 m com botas, do piso ao topo do cabelo. Frente em −Y, vertical em Z. Colete grafite com dois bolsos, rádio no ombro esquerdo, faixa laranja no braço esquerdo, mosquetão no quadril esquerdo, calça oliva e botas escuras. Confirmar materiais e acabamento antes da Fase 3. Na Fase 2, validar o perfil estimado antes do detalhamento.

## Arquivos desta pasta

- ✓ personagem_v01.blend com 1 unidade por metro, coleções 00 a 09, guias de piso e altura e câmeras ortográficas de frente, perfil e costas. Sem caminhos externos.
- ✓ arkit_52.txt registra os identificadores do briefing para a Fase 5. Não há controles instalados.
- ✓ preparar.py cria a cena inicial e recusa sobrescrever a v01. Execute somente em pasta nova com arkit_52.txt e Blender 4.3.2 em modo de lote.
- ✓ validar.py verifica a cena salva e compara a lista interna com o anexo. Execute pelo terminal na pasta desta fase.

~~~sh
blender -b personagem_v01.blend --python-exit-code 1 -P validar.py
~~~

Topologia, fidelidade da malha, deformações, materiais e expressões serão avaliados nas fases correspondentes. Após o aceite, salvar separadamente a v02 para estudar a silhueta em três vistas.
