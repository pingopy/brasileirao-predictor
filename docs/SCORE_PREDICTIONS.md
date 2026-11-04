# Previsao de placares — entrega consolidada

## Escopo e acesso
Branch feature/previsao-placares baseada diretamente em homologacao 87f8b00. Nao incorpora a feature/importacao-unificada-2022-2026. Usa public.matches e o escopo fixo 2022-2026 dessa base; nao usa predictor_v12 nem a janela movel da outra branch. Nova tela /placares, acessivel pela navegacao. Dashboard e importacao existentes preservados.

## Dois modos
Automatico: GET /predictions/scores, temporada e round_start/round_end inclusivos (1 a 38). Recalcula na consulta; a tela atualiza ao abrir, mudar filtros e a cada 30s. Nao dispara coleta nem persiste previsoes. Somente jogos sem placar, com data posterior a hoje UTC; sem horario confiavel, jogos de hoje nao entram. Status explicito postponed/cancelled nao entra.
Manual: POST /simulations/scores, JSON com season, round_start, round_end, as_of opcional e match_id opcional. Executa apenas no botao; resultados manuais nao sao atualizados pelo timer. Aceita jogos passados e futuros cadastrados, sem criar confrontos. match_id precisa pertencer a temporada e intervalo selecionados. Nunca escreve no banco ou usa placares simulados como historico.

## Corte e saida
Cada jogo usa somente resultados anteriores a min(data do jogo, corte solicitado); corte nunca posterior a hoje UTC. Rodada filtra alvos, nao ordena cronologia. Jogos do mesmo dia ficam fora do historico. Minimo de 20 resultados; insuficiencia retorna prediction=null, nao placar zero. Fonte sem status explicito herda a convencao legada de resultado preenchido; isso nao comprova status oficial nem publicacao historica.
Saida: tres placares mais provaveis com probabilidades individuais, gols esperados, corte, quantidade e hash do historico. Poisson independente, taxas do modelo existente, grade 0-20 e massa residual explicita. Top 3 nao e renormalizado para somar 100%. Probabilidades experimentais, sem garantia ou calibracao comprovada.
Placar real so e exibido/avaliado quando anterior ao corte solicitado. Metricas manuais: acerto exato, top 3 e erro absoluto medio de gols por equipe, somente jogos com previsao e resultado elegivel. Simulacao retrospectiva usa snapshot atual, nao comprovacao de informacao disponivel naquela epoca; nao e teste prospectivo.

## Execucao
Docker usa app.scores_app:app, que registra as novas rotas na API original. Para uvicorn fora do Docker usar esse mesmo entrypoint. /predictions/options informa temporadas e limites dessa base.
Com Docker Desktop aberto, na raiz e na branch atualizada:
```powershell
docker compose build api web
docker compose run --rm --no-deps -e DATABASE_URL=sqlite:// api python -m pytest tests -q -rs
```
Build nao inicia o coletor nem aplica migracoes. Testes HTTP usam SQLite descartavel. Testes de workspace podem ser pulados na imagem por tools estar fora do contexto; executar suite no checkout tambem se necessario. Depois de validado, iniciar a aplicacao pelo fluxo Docker habitual e acessar /placares.

## Evidencias reais
17 testes do nucleo passaram em Python temporario. Foram comparadas 50 bases sinteticas: probabilidades 1X2 identicas a formula anterior. Sintaxe Python dos novos modulos verificada. Os 10 casos HTTP/SQLite foram escritos, mas nao executados pelo assistente por falta das dependencias locais. Build Next.js, suite completa e PostgreSQL nao foram executados. Os 78 testes da outra branch nao validam esta entrega. Validacao local e revisao permanecem necessarias antes de homologar.
