# Backlog do MVP

Revisão: 2026-11-03. Tasks registradas em Markdown, não criadas como GitHub Issues.

| ID | Task | Dependência | Aceite | Status |
|---|---|---|---|---|
| T01 | Consolidar documentação | — | README, orientações, contexto, auditoria, dicionário e decisões publicados | Concluída com este commit |
| T02 | Validar soccerdata | T01 | Versões, liga, temporada e calendário recebidos; falhas registradas | Pendente |
| T03 | Auditar resultados recebidos | T02 | Contagens, nulos, duplicatas, status e placares conferidos; temporadas elegíveis definidas | Pendente |
| T04 | Auditar dados individuais | T02 | Uma partida testada; cobertura, significado e vínculo temporal verificados ou exclusão justificada | Pendente; não bloqueante |
| T05 | Validar atualização corrente | T03 | Agenda, resultados recentes, atrasos e condições de acesso documentados | Pendente |
| T06 | Fixar contrato e recorte histórico | T03 | Schema, temporadas, política de disponibilidade e condições de uso definidos | Pendente |
| T07 | Criar scaffold local | T06 | Backend, frontend e PostgreSQL sobem com instruções reproduzíveis | Pendente |
| T08 | Criar schema e migrations | T07 | Partidas, clubes, proveniência e versões persistidos com migration testada | Pendente |
| T09 | Implementar importação | T08 | Idempotência, validação, quarentena e testes de conflitos | Pendente |
| T10 | Criar features coletivas | T09 | Cutoff, adiamentos, promovidos e início de temporada testados | Pendente |
| T11 | Criar baseline | T10 | Referência simples treinada e avaliada cronologicamente | Pendente |
| T12 | Treinar primeiro modelo | T11 | Pipeline reproduzível e métricas em janela posterior intocada | Pendente |
| T13 | Avaliar jogadores aprovados | T04, T12 | Comparação no mesmo período; exclusão documentada se não aprovados | Condicional |
| T14 | Persistir previsões | T12 | Probabilidades válidas e versões anteriores preservadas | Pendente |
| T15 | Implementar API | T14 | Partidas, previsões e saúde com validação e testes | Pendente |
| T16 | Implementar dashboard | T15 | Rodadas, previsões, horários, resultados e limitações visíveis | Pendente |
| T17 | Automatizar rotinas Python | T05, T14 | Comandos com logs, execução repetível e tratamento de falhas | Pendente |
| T18 | Configurar qualidade e CI | T07 | Lint e testes sem segredos; execução local mantida | Pendente |
| T19 | Validar ponta a ponta | T16, T17, T18 | Importar, prever, consultar e avaliar; README atualizado com comandos reais | Pendente |

## Definition of Done
Critérios atendidos, testes pertinentes executados e registrados, documentação atualizada e nenhuma alteração fora do escopo. Não marcar fontes ou modelos como aprovados sem evidência. Não incluir dependências especulativas.
