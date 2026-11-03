# Brasileirao Predictor

Primeiro incremento executavel da futura v1.0: importacao de calendario soccerdata, PostgreSQL, FastAPI, dashboard Next.js e baseline Poisson coletivo experimental. Nao e uma release v1.0 concluida.

## Executar localmente
Requer Docker com Compose. Na raiz:
```bash
docker compose up --build
```
Abra http://localhost:3000. API e documentacao: http://localhost:8000/docs. Servicos publicados somente em loopback; credencial do banco e exclusiva do ambiente local de desenvolvimento.

Importe no dashboard o schedule.csv ja coletado. Pode importar 2025 e 2026; escolha a temporada para visualizar. Nenhum dado real vem no repositorio. Importacao repetida atualiza o confronto sem duplicar; a chave interna usa temporada, mandante e visitante, independentemente da data e do game_id. Esse criterio e exclusivo deste MVP de liga.

## Testes
```bash
docker compose run --rm --no-deps api python -m pytest tests -q
```
Testes incluidos do nucleo probabilistico; execucao Docker e testes de integracao ainda precisam ser realizados. A interface usa servidor de desenvolvimento; nao publicar na internet. Sem autenticacao nesta etapa.

## Modelo
Poisson independente com medias e suavizacao fixa de cinco jogos equivalentes; minimo de 20 jogos no historico. Nao calibrado nem avaliado temporalmente ainda. Usa somente resultados de datas anteriores ao menor valor entre hoje UTC e a data do confronto. Nao usa jogos do mesmo dia; nao calcula retroativamente previsoes de jogos encerrados. Probabilidades sao recalculadas na consulta e NAO sao historico persistido. Nao transformar publico, arbitro ou estatisticas da propria partida em features pre-jogo.

## Limites deste incremento
Dados individuais, treinamento comparativo, backtest, versionamento persistido de previsoes, migrations Alembic, coleta automatizada soccerdata, lockfiles, CI e testes de integracao ainda pendentes. O banco inicia com create_all, nao com migrations. A importacao exige CSV com colunas league, season, date, week, home_team, away_team e score; campos opcionais time e game_id. Limite 5 MB. Ajustes de dados importados sobrescrevem o confronto; resultado preenchido nao e apagado por CSV sem placar. Revisao de permissoes antes de automatizar coleta.

## Documentacao
AGENTS.md; docs/PROJECT_CONTEXT.md; docs/TASKS.md; docs/DATA_DICTIONARY.md; docs/DATA_AUDIT.md; docs/DECISIONS.md.
