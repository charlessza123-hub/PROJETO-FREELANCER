# Pista • simulação semanal

[Baixe Escala.html](Escala.html) pelo botão Download raw file e abra no navegador. Funciona offline e sem cadastro. Para guardar os resultados, baixe o CSV antes de recarregar. Cada cenário mantém as próprias mudanças durante a sessão. Os exemplos CSV usam ponto e vírgula como separador.

![Painel](Painel.png)

## Leitura do modelo

Considerei sete dias de operação, 2 pessoas das 05h às 07h, 3 das 07h às 21h e duas alternativas na hora final. As pausas saem da cobertura. A agenda de cada pessoa foi combinada por programação inteira com turnos pré-definidos, uma folga, até 44 horas semanais e descanso verificado na passagem de uma semana para outra.

| Fechamento | Demanda | Cobertura com 8 pessoas | Falta |
|---|---:|---:|---|
| 3 pessoas | 343 h | 339 h | 1 pessoa no domingo das 18h às 22h |
| 2 pessoas | 336 h | 332 h | 1 pessoa no domingo das 18h às 22h |

Valores em horas-pessoa. O modelo usa sete turnos por dia. Com uma folga por pessoa, há 48 jornadas disponíveis para 49 turnos. Deixei o turno mais curto descoberto no domingo para visualizar o impacto. É uma limitação desta grade. Outra distribuição de turnos ou de dias de funcionamento pode mudar o resultado.

O botão de apoio adiciona uma pessoa externa por 4 h somente como hipótese. Não está incluída na equipe de oito. Não aplicar a escala antes de confirmar a convenção coletiva, regras de trabalho em domingos e feriados, pausas, jornada contratual, descanso semanal e disponibilidade de cada funcionário com o responsável trabalhista.

## Testes

Execute python test.py nesta pasta com Playwright para Python e Chromium em /usr/bin/chromium. O teste carrega o HTML, confere as lacunas, simula o apoio, testa a edição, o alerta de folga, a restauração, a exportação e a largura de celular. week.py reproduz a otimização semanal com SciPy e NumPy. O otimizador é independente do HTML.

## Rascunho para João

João, montei um simulador para conferir a pista hora a hora, descontando os intervalos. Na primeira grade, considerando abertura diária e oito pessoas, encontrei uma lacuna de uma pessoa no domingo das 18h às 22h. O painel mostra quem está em pausa e recalcula a cobertura quando trocamos um turno. Para tentar fechar a escala dentro do limite de oito, preciso confirmar se o posto abre todos os dias, quantos ficam das 21h às 22h, qual é a jornada contratada e qual convenção coletiva se aplica. A versão final deve passar pela validação do responsável trabalhista.
