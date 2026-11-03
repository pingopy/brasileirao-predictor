# Janela movel de temporadas

## Regra
Quatro temporadas anteriores mais a atual, calculadas em America/Sao_Paulo. Substitui o escopo fixo da fundacao descrito em PROJECT_CONTEXT.md. Usar get_seasons() por operacao; SEASONS continua apenas como snapshot de compatibilidade.

## Implementado
Escopo, validacao, caminhos e avanço seguro do workspace sem apagar arquivos antigos. GET /scope informa a janela. GET /matches adota o ano atual quando season e omitido e rejeita temporadas fora da janela com 422. O historico das previsoes usa o limite dinamico, mantendo o corte temporal UTC.

O worker consulta /scope em cada ciclo e coleta da temporada atual para a mais antiga. Todas as cinco temporadas sao atualizadas sem cache: presenca de registros nao comprova fechamento nem validacao. Isso aumenta as consultas; a otimizacao por lote historico validado permanece pendente. O intervalo e os limites de tentativas existentes foram mantidos. Nao repetir consultas em caso de bloqueio nem contornar controles da fonte.

O CSV anterior do worker e preservado se a coleta ou importacao falhar. Em sucesso, o novo arquivo substitui o anterior: nao e um arquivo de versoes brutas. A importacao continua no endpoint legado e nas tabelas legadas; nao migra para predictor_v12. API e collector devem ser atualizados juntos.

## Testes
Etapa anterior: 21 testes de escopo/workspace em ambiente temporario. Esta etapa: 8 testes unitarios de logica isolada passaram em ambiente temporario, extraindo funcoes reais via AST com dependencias simuladas. Sintaxe Python dos quatro arquivos verificada. Nao houve teste HTTP real, SQLAlchemy, PostgreSQL, navegador, Docker ou suite completa. Testes do collector exigem checkout, nao apenas imagem backend. Verificar tzdata no ambiente de execucao.

## Ainda pendente
Importador unificado no schema novo, validacao da migracao em PostgreSQL descartavel, identidade verificavel de jogadores, lotes e proveniencia, reaproveitamento de historico comprovadamente validado, interface e ferramentas de backtest/auditoria alinhadas a janela. Downloader manual continua separado. Validar atualizacao de placares e ausencia de duplicatas no banco real antes de declarar a feature pronta. Nenhum banco foi alterado ou coletor executado por esta entrega.
