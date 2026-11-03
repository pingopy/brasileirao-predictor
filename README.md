# Brasileirao Predictor

Incremento local da futura v1.0: FastAPI, PostgreSQL, Next.js, coleta automatica de calendarios soccerdata e baseline Poisson coletivo experimental. Nao e uma release final nem um modelo calibrado.

## Iniciar
Requer Docker com Compose. Na raiz:
```bash
docker compose up --build
```
Interface: http://localhost:3000. Documentacao da API: http://localhost:8000/docs. Nao precisa carregar CSV: collector consulta 2026 ao iniciar; busca 2025 se essa temporada estiver ausente no banco. Repete o ciclo a cada seis horas. A API continua independente da coleta. A primeira execucao baixa dependencias e pode levar varios minutos.

## Operacao
O dashboard mostra ciclo em andamento, erro e ultimo ciclo completo. Consulta o banco e status a cada 30 segundos, sem consultar a fonte nesse intervalo. Falhas preservam importacoes anteriores; cada temporada e importada em transacao propria, nao todo o ciclo. Reiniciar o collector antecipa uma nova tentativa, mas nao repetir em caso de bloqueio.
```bash
docker compose logs -f collector
docker compose restart collector
```
O worker usa lock de arquivo compartilhado e timeout de 12 minutos por consulta, encerrando os processos filhos ao finalizar. Nao ha novas tentativas externas imediatas contra a fonte. Chromium e Xvfb estao no container; compatibilidade do navegador com soccerdata no Docker ainda precisa ser testada localmente. Nao contornar CAPTCHA ou bloqueios. Condicoes de uso da fonte continuam aplicaveis.

## Alternativa manual
CSV e opcional, acessivel em detalhes na interface. Use schedule.csv, nao players_summary.csv. Limite 5 MB; league deve ser BRA-Serie A. Confrontos identificados internamente por temporada e clubes; datas e IDs externos podem mudar sem duplicar o registro. Credencial do banco e exclusiva de desenvolvimento local; servicos expostos apenas em loopback. Nao publicar na internet: interface em modo dev e sem autenticacao.

## Testes
```bash
docker compose run --rm --no-deps api python -m pytest tests -q
```
O novo fluxo automatico ainda nao foi executado nem validado neste ambiente. Nao declarar testes de integracao aprovados.

## Modelo e pendencias
Poisson independente com suavizacao fixa, minimo de 20 jogos e somente resultados de datas anteriores ao corte conservador UTC. Sem previsoes retroativas de jogos encerrados. Probabilidades recalculadas na consulta, nao persistidas. Estatisticas individuais ainda nao alimentam o modelo. Backtest, calibracao, migrations Alembic, lockfiles, CI e testes de integracao pendentes. Soccerdata fixado em 2026.43.0, versao testada pelo usuario no Windows; isso nao comprova execucao Linux.

## Documentacao
AGENTS.md e docs/: contexto, tasks, decisoes, contrato proposto e auditoria de fontes.
