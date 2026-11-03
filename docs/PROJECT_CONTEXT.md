# Contexto — v1 em desenvolvimento

Revisao: 2026-11-03. Branch feature/v1.0. Main e spike/soccerdata preservadas. Scripts e roteiros experimentais removidos desta branch.

## Implementado em codigo
API de importacao CSV e consulta de partidas; PostgreSQL; aliases explicitos; Next.js; Compose; baseline Poisson coletivo e testes basicos. Novo collector separado consulta calendarios automaticamente ao iniciar e a cada seis horas, importa pela API e publica status interno. Interface exibe nomes dos clubes nas probabilidades e data brasileira. Upload manual e alternativa, nao fluxo principal.

## Evidencias e limites
Usuario coletou calendario 2025 e 2026 no Windows; 2026 tinha 380 confrontos, 330 placares e 50 pendentes. Estatisticas individuais retornaram em quatro partidas, incluindo 02/11/2026. Identidade historica dos atletas e limitacao aceita. PKwon e PKcon ausentes nas amostras nao devem virar zero. Novo collector Chromium/Xvfb no Linux ainda NAO foi executado; dependencias de navegador podem exigir ajuste apos teste real.

## Proximo marco
Construir e executar Compose, acompanhar status e logs; validar banco vazio, coleta, falha sem perda, reinicio e nomes dos clubes. Backtest, dados individuais no modelo, migrations e historico de previsoes ainda pendentes. Nao chamar v1.0 de concluida.
