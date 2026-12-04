# Brasileirão Predictor

MVP local de previsão probabilística das próximas partidas do Campeonato Brasileiro Série A, estruturado sem dependências de serviços pagos.

> **Status:** Em desenvolvimento — fase de arquitetura, contrato de dados e validação de fontes. A implementação da aplicação, banco de dados, modelo e dashboard será iniciada após a validação da fonte de dados.

## Objetivo

Estimar as probabilidades de **vitória do mandante**, **empate** e **vitória do visitante** para as próximas rodadas do Brasileirão Série A, priorizando execução local, reprodutibilidade e rigor na qualidade dos dados.

Dados individuais de atletas são opcionais e entram apenas após validação de qualidade e disponibilidade temporal.

## Arquitetura e stack planejada

Projeto desenhado como **monólito modular**, orientado por **Clean Code** e **KISS**:

- **Backend & API:** Python, FastAPI, Alembic
- **Dados & Coleta:** `soccerdata` (em avaliação)
- **Banco de dados:** PostgreSQL
- **Frontend:** Next.js / React
- **Qualidade & Infra:** `pytest`, `Ruff`, Docker Compose

## Documentação técnica

Todo o planejamento, auditoria de fontes e decisões arquiteturais estão versionados em `docs/`:

- [Contexto do projeto](docs/PROJECT_CONTEXT.md) — visão geral, progresso e pendências
- [Backlog e critérios de aceite](docs/TASKS.md) — etapas planejadas para o MVP
- [Auditoria de dados](docs/DATA_AUDIT.md) — fontes avaliadas e evidências
- [Dicionário de dados](docs/DATA_DICTIONARY.md) — contrato de dados proposto
- [Decisões técnicas](docs/DECISIONS.md) — registro de escolhas arquiteturais

## Próximos passos

1. Validar a biblioteca `soccerdata` com uma temporada completa do Brasileirão Série A.
2. Comparar os resultados obtidos com a amostra oficial da CBF antes de decidir por coleta própria.
3. Iniciar a implementação do schema em PostgreSQL, pipeline de ingestão, modelo probabilístico e dashboard.

## Fora do escopo do MVP

- Transferências, probabilidades de título ou rebaixamento
- Previsões em tempo real (ao vivo)
- Múltiplos esportes ou ligas
