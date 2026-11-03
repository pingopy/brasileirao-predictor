# Contexto — primeiro incremento da v1

Revisao: 2026-11-03. Branch feature/v1.0. Main e spike/soccerdata preservadas. Scripts e roteiros experimentais removidos desta branch; resultados resumidos permanecem na auditoria.

## Implementado no commit
API de importacao CSV e consulta de partidas; PostgreSQL via SQLAlchemy; normalizacao explicita de aliases; dashboard Next.js; Compose local; baseline Poisson coletivo e testes de unidade propostos. Ainda nao executado via Docker. Nao declarar v1.0 finalizada.

## Evidencia anterior
Calendarios de 2025 e 2026 coletados pelo usuario. Em 2026, arquivo com 380 confrontos, 330 placares e 50 pendentes; individual recente de 02/11/2026 retornou 32 linhas. Isso comprova acesso nas amostras, nao cobertura ou precisao geral. Identificacao historica de jogadores e limitacao aceita; nao unir nomes entre clubes automaticamente.

## Proximo marco
Executar Docker, testes e importacao dos dois calendarios; corrigir problemas reais; adicionar migrations e testes de integracao antes de evoluir o modelo. Dados individuais ainda nao sao importados por esta aplicacao.
