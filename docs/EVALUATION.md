# Avaliacao temporal

## Escopo
Backtest retrospectivo do modelo Poisson existente, sem alterar parametros nem coletar novos dados. Somente leitura do PostgreSQL. Nao persiste previsoes operacionais e nao usa estatisticas individuais.

## Executar
Com API e banco em funcionamento, na raiz:
```powershell
git switch feature/v1.0
git pull --ff-only origin feature/v1.0
docker compose up --build -d api
docker compose exec -T api python -m pytest tests -q
docker compose exec -T api python -m app.backtest --season 2026 --as-of 2026-11-03 | Set-Content -Encoding utf8 backtest-2026.json
```
Confirmar codigo de saida do processo e JSON valido antes de interpretar. Pode omitir --as-of para usar hoje UTC. Data e exclusiva; jogos desse dia ficam fora. Escolher uma data fixa permite comparar execucoes, desde que o snapshot do banco tambem seja preservado. Arquivo contem dados por partida: manter local e nao publicar a base de terceiros.

## Metodo
Para cada jogo encerrado da temporada alvo, usar somente resultados com data estritamente anterior. Todos os jogos do mesmo dia sao excluidos do historico. Historico expansivo, incluindo temporadas anteriores importadas. Exigir pelo menos 20 partidas no historico global; nao e minimo por clube. Jogos sem historico suficiente sao contados como skipped. So o conjunto comum de jogos avaliados participa das comparacoes.

Referencia probabilistica: frequencias historicas de vitoria da casa, empate e vitoria fora, com uma pseudocontagem por classe. Tambem informar acuracia de sempre escolher a casa. O modelo de referencia nao consulta os resultados dos alvos para calcular suas probabilidades.

## Metricas
Log loss com logaritmo natural e piso numerico 1e-15 na probabilidade observada: menor e melhor. Brier multiclasses: media da SOMA dos tres erros quadraticos, intervalo 0 a 2; nao confundir com variantes divididas pelo numero de classes. Acuracia: maior e melhor, secundaria; empate de probabilidades resolvido na ordem home, draw, away. Calibracao: dez faixas por classe, com contagem, probabilidade media e frequencia observada. Faixas vazias omitidas; ultima faixa inclui 1. Amostras pequenas nao comprovam calibracao.

## Rastreabilidade e limites
JSON inclui quantidade elegivel, avaliada e ignorada, previsoes por partida, data maxima do historico, versao do modelo e hash do snapshot usado. Nao existe percentual de acerto alegado antes de executar. Dados atuais podem conter correcoes publicadas depois dos jogos: sem snapshots historicos de disponibilidade, a simulacao nao e uma reconstrucao point-in-time perfeita nem validacao prospectiva. Se ajustarmos parametros olhando esse periodo, ele deixa de ser um teste intocado; reservar outro periodo ou previsoes futuras para confirmacao.

## Verificacao executada nesta entrega
Seis checks de funcoes puras executados em memoria com preditor simulado: exclusao de mesmo dia, formula Brier, formula log loss, exclusao pelo corte, aquecimento e normalizacao da referencia. Nao equivale a executar pytest do repositorio, o modelo real, Docker ou banco. Esses testes integrados continuam pendentes.
