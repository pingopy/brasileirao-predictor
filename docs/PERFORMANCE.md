# Desempenho — primeira otimizacao de leitura

## Implementado
GET /matches filtra temporada no SQL (2022-2026), ordena por data, mandante e ID e limita a resposta. limit padrao/maximo 500 preserva calendarios usuais de 380 linhas; offset >= 0. Consulta limit+1 detecta has_more sem COUNT. Campo matches preservado; pagination e predictions_included adicionados. include_predictions=false evita consulta de historico e calculo. Frontend atual continua no modo padrao com probabilidades; nao foi modificado para navegar paginas maiores que 500.

Quando a pagina inclui jogos futuros sem placar, o historico e buscado uma unica vez, com corte estrito antes de hoje UTC e temporadas entre 2022 e a selecionada. No PostgreSQL, as duas leituras compartilham transacao REPEATABLE READ. O corte continua conservador por dia. Duas consultas SELECT no maximo para /matches; uma se nao houver previsoes a calcular. Nao confundir isso com garantia de dois acessos fisicos ou ausencia de varreduras no banco.

PreparedPredictor agrega gols e participacoes por clube uma vez e reutiliza as taxas entre confrontos da requisicao. predict(history, home, away) preservado para backtest e consumidores existentes. Versao do modelo mantida porque a formula nao mudou. Nao existe cache entre requisicoes; novas importacoes sao lidas em cada consulta. Custo restante de cada confronto inclui a matriz Poisson 21x21. A API ainda calcula previsoes no caminho sincrono.

## Evidencia
Assistente comparou preparo reutilizavel e formula anterior em 21 casos sinteticos: historicos de 0, 19, 20, 380 e 1900 jogos, clubes conhecidos/desconhecidos e caso de todos os placares zero. Diferenca maxima de probabilidades observada: 0. Nenhum benchmark de latencia, PostgreSQL ou teste SQL foi executado pelo assistente. Sintaxe do novo servico conferida. Tests/test_read_service.py usa SQLite/SQLAlchemy para filtros, numero de SELECTs, paginacao, cortes e interface do modelo; precisa ser executado localmente. Isso nao substitui integracao PostgreSQL.

## Validar localmente
```powershell
docker compose up --build -d api
docker compose exec -T api python -m pytest tests -q
Invoke-RestMethod 'http://localhost:8000/matches?season=2026&limit=50&offset=0&include_predictions=false'
Invoke-RestMethod 'http://localhost:8000/matches?season=2026&limit=50&offset=0&include_predictions=true'
```
Executar cada etapa somente se a anterior concluir sem erro. Conferir identidades, ordenacao e paginacao e comparar probabilidades com relatorio preservado, considerando o mesmo snapshot e escopo. Se havia dados anteriores a 2022, excluir esse historico e uma mudanca intencional de escopo, nao um efeito da otimizacao numerica.

## Pendencias explicitas
API continua lendo a tabela JSON legada public.matches, NAO predictor_v12. Filtrar no SQL reduz transferencia e trabalho Python, mas sem indice compativel o PostgreSQL ainda pode varrer a tabela. Nao foram aplicados indices, migrations ou alteracoes no banco. Planejar consultas relacionais e indices a partir de EXPLAIN (ANALYZE, BUFFERS) em dados representativos, medir calculo e serializacao separadamente e testar concorrencia, latencias e limites de memoria. Nao garantir ausencia de gargalos. Paginacao por offset pode precisar virar cursor em volumes maiores.

Importacao permanece com session.get/merge por registro e precisa de melhoria separada. Backtest e auditoria ainda leem seus snapshots como antes. Persistencia de previsoes, invalidacao/versionamento entre requisicoes, importacao em lote, schema v1.2, nova coleta individual e integracao de escopo em coletores/interface continuam pendentes. Nenhum percentual de ganho de desempenho foi alegado.
