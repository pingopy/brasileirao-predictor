# Contexto — v1 em desenvolvimento

Revisao: 2026-11-03. Branch feature/v1.0. Main e spike/soccerdata preservadas. Scripts de coleta experimental removidos. Testes automatizados de software fazem parte da aplicacao e devem ser mantidos.

## Codigo existente
FastAPI, PostgreSQL, importacao CSV, dashboard Next.js, collector automatico de calendarios, baseline Poisson coletivo e testes basicos. Nomes dos clubes nas probabilidades e datas pt-BR. Upload alternativo. Usuario relatou sucesso apos resolver espaco no Docker; isso nao comprova separadamente coleta, testes e todos os requisitos de aceite.

## Nova entrega
Modulo app.backtest: avaliacao retrospectiva por datas, referencia empirica suavizada, log loss, Brier multiclasses, acuracia e faixas de calibracao. Leitura do banco e relatorio JSON local, sem alterar o modelo. Comandos e limitacoes em docs/EVALUATION.md. Seis checks puros executados com preditor simulado; pytest, banco e backtest real ainda pendentes.

## Limites
Dados individuais ainda nao usados no modelo; identidade historica e limitacao aceita. Previsoes operacionais ainda nao persistidas. Nao declarar calibracao, acuracia ou superioridade sem executar e interpretar o relatorio. Avaliacao usa snapshot atual, sem garantir disponibilidade historica original. Backtest nao substitui uma amostra de teste intocada apos ajustes.

## Proximo marco
Executar testes e backtest de 2026, inspecionar cobertura e comparar metricas. Depois persistir previsoes e implementar dados individuais como experimento separado. Migrations, lockfiles, CI e testes de integracao continuam pendentes.
