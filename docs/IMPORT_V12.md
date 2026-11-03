# Importacao normalizada v1.2 — implementacao parcial

## Uso seguro
Nao aplicar migracoes no banco local sem backup e validacao em PostgreSQL 16 descartavel. Executar 001 e depois 002; nenhuma e automatica. 002 libera retencao historica sem anos fixos e adiciona rules_version aos lotes. Nao apaga dados antigos nem modifica public.matches.

No diretorio backend, com dependencias instaladas:
```text
python -m app.import_v12 documento.json
python -m pytest tests/test_import_v12.py -q
```
O primeiro comando somente valida: nao conecta ao banco. A gravacao exige --apply e DATABASE_URL, somente apos a preparacao/aprovacao do banco. O importador nao coleta dados externos nem adapta CSVs soccerdata automaticamente.

## Contrato JSON normalizado
Metadados obrigatorios: competition BRA-Serie A, season inteiro da janela ativa, source, source_url HTTPS, retrieved_at ISO com fuso. Listas obrigatorias, mesmo vazias: teams, players, matches, player_stats. Ao menos uma partida ou estatistica. O teste document() oferece um exemplo inteiramente sintetico, nunca dados reais.

Teams e players: source_id estavel da fonte e name; nao criar IDs pelo nome. A verificacao externa desses IDs e responsabilidade da etapa de normalizacao, ainda nao implementada. Partidas: source_id, date ISO, home_team_id e away_team_id referenciando IDs externos de teams, status explicito; round opcional; home_goals/away_goals somente para finished, ambos inteiros nao negativos. Nao inferir encerramento por placar zero.

Player_stats: player_id e team_id referenciando as listas, metrics como objeto de numeros finitos ou null. Omitir ausencia ou usar null; nunca substituir por zero. Usar nomes de metricas qualificados por categoria para evitar colisao. Disponibilidade historica, unidades e verificacao das metricas nao sao inferidas pelo importador. Totais de temporada nao alimentam automaticamente previsoes individuais.

## Persistencia preparada
Um documento por transacao, lock por fonte/competicao/temporada, hash e versao de regras. Se o ultimo lote dessa combinacao tem o mesmo hash/versao, pula a reimportacao. Atualizacoes usam IDs externos. Uma mudanca de clubes no mesmo ID ou retirada de resultado encerrado aborta o lote. Correcao de placar encerrado e permitida. Conflitos de confronto com outro ID falham para revisao, em vez de duplicar.

Metricas de jogadores sao mescladas por chave; chave enviada substitui a anterior, inclusive null explicito. Proveniencia por chave guarda lote, URL, recuperacao e regras. O resumo informa quantidades recebidas e skipped, nao contagens separadas de inseridos/atualizados. A escrita ainda e por registro; otimizacao em lotes permanece pendente. Homonimos com IDs diferentes ficam separados. Nao ha fusao automatica entre fontes.

## Evidencia e limites
20 testes de validacao passaram em Python temporario com o scope.py publicado e o novo modulo. Sintaxe Python verificada. SQL e caminho de persistencia nao foram executados: transacoes, upsert, concorrencia, rollback e idempotencia no banco exigem testes PostgreSQL. Nao declarar esta feature concluida ou homologada.

## Pendencias para encerrar
Adaptar calendarios/arquivos de jogadores reais ao contrato com IDs preservados; validar migracoes e persistencia em banco descartavel; ligar API, coletor e consultas ao schema predictor_v12 (a aplicacao ainda usa tabelas legadas); consolidar categorias verificadas, contagens operacionais e carga em lotes; reaproveitar historico validado; ajustar interface e ferramentas e executar suite completa. Solicitar amostra local dos arquivos de jogadores com cabecalhos e IDs; nao publicar dados brutos no Git.
