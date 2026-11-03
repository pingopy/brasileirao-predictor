# Brasileirão Predictor

MVP de previsão probabilística das próximas partidas do Campeonato Brasileiro Série A.

## Escopo
Estimar vitória do mandante, empate e vitória do visitante. Execução local, sem serviços pagos e sem n8n. Dados individuais são opcionais: entram somente após validação de qualidade e disponibilidade temporal.

## Stack planejada
Python, soccerdata em avaliação, FastAPI, PostgreSQL, Next.js/React, Alembic, pytest, Ruff e Docker Compose. Monólito modular; Clean Code e KISS.

## Estado
Repositório e documentação inicial. Aplicação, banco, importador, modelo e dashboard ainda não implementados. O teste local do soccerdata foi proposto, mas não executado. Não há fonte aprovada para produção.

## Documentação
- AGENTS.md: orientações de trabalho e prompt do projeto.
- docs/PROJECT_CONTEXT.md: contexto, progresso e pendências.
- docs/TASKS.md: backlog e critérios de aceite.
- docs/DATA_AUDIT.md: fontes e evidências.
- docs/DATA_DICTIONARY.md: contrato de dados proposto.
- docs/DECISIONS.md: decisões técnicas.

## Próxima etapa
Validar soccerdata com uma temporada do Brasileirão antes de implementar coleta própria. Comparar os resultados com a amostra da CBF. Não há comandos de instalação da aplicação ou testes implementados neste momento.

## Fora do MVP
Transferências, títulos, rebaixamento, previsões ao vivo e múltiplos esportes.
