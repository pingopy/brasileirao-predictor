# Medicao PostgreSQL das leituras

## Estado
Usuario executou a suite anterior: 25 passed, 4 skipped no container. Endpoint respondeu limit=10, offset=0, has_more=true e predictions_included=false. Isso confirma testes e uma consulta de listagem, nao latencia sob carga. Esta entrega adiciona medicao, sem alegar resultado ainda nao executado. Tres checks do resumo estatistico passaram no ambiente do assistente; suite integrada e medicao PostgreSQL desta ferramenta ainda pendentes.

## Escopo e protecoes
app.profile_reads usa DATABASE_URL existente, mas cria sua propria engine REPEATABLE READ com postgresql_readonly=True e confirma SHOW transaction_read_only = on. Apenas servico de leitura e EXPLAIN de SELECTs capturados sao executados. Nao inicia lifespan FastAPI, nao cria tabelas, nao aplica migrations e nao importa partidas. Timeout de 10 segundos por statement. Nao muda o coletor. Usa recursos do banco e EXPLAIN ANALYZE executa os SELECTs: rodar sem coleta/importacao concorrente para uma leitura mais estavel. Pode aquecer buffers. Se o banco nao responder, interrompe sem aprovar desempenho.

## Executar
Na feature/v1.2 atualizada, depois de reconstruir api e executar a suite de testes:
```powershell
docker compose exec -T api python -m app.profile_reads --seasons 2022 2023 2024 2025 2026 --runs 5 --limit 500 --output /tmp/read-profile.json
```
Copiar somente se a ferramenta terminar e confirmar o arquivo; nao confiar em arquivo antigo apos uma falha:
```powershell
docker compose cp api:/tmp/read-profile.json "$HOME\brasileirao-data\v1.2\2026\reports\read-profile.json"
```
A pasta acima ja deve existir pelo inicializador. O arquivo contem todas as temporadas medidas, nao apenas 2026. Conferir generated_at para distinguir execucoes. O JSON nao contem o corpo das partidas nem DATABASE_URL; inclui SQL/parametros gerados e planos. Manter relatorio local.

## Interpretar
Mede cinco amostras sequenciais por temporada/modo, sem HTTP, frontend ou concorrencia. Pool inicializado antes da medicao. service_ms inclui consulta, leitura dos resultados, conversao e preparo/calculo das previsoes. sql_execute_ms_excludes_fetch cronometra cursor.execute, nao todo o custo de transferencia/fetch; nao subtrair esse valor do total para chamar o resto de tempo do modelo. Serializacao JSON padrao e medida separadamente e nao equivale ao serializador FastAPI.

Primeira amostra, mediana e p95 por nearest rank sao exploratorios: cinco amostras nao estimam caudas com confianca. EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) mostra plano real para cada SELECT capturado; dados podem mudar entre casos e planos. Query count esperado: um SELECT para listagem e dois quando a pagina exige historico para previsoes. Exceder esse contrato produz saida de erro, mas respeita-lo NAO comprova rapidez. Uma varredura sequencial pode ser a escolha correta em tabela pequena. Nao criar indices apenas para eliminar Seq Scan.

Warnings indicam temporadas sem dados, pagina parcial ou caminho de previsao nao exercitado. Totais de cinco temporadas nao sao considerados validados se so 2026 estiver importado. status measured_not_performance_approved e intencional: definir metas de latencia, medir volume representativo, testar concorrencia e revisar planos antes de aprovar desempenho.

## Proximas mudancas apos evidencia
Escolher indices compativeis com filtros/ordenacao realmente usados; medir antes/depois com mesmo snapshot. Na tabela JSON legada pode ser necessario indice de expressao ou migrar a leitura para predictor_v12; nao aplicar ambos indiscriminadamente. Importacao em lote, SQL do novo schema, testes PostgreSQL de integridade, persistencia/versionamento de previsoes e coleta individual continuam pendentes. Esta publicacao nao aplica indices nem garante ausencia de gargalos.
