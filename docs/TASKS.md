# Tasks — v1 em desenvolvimento

## Codigo escrito; execucao nao comprovada
- [x] Remover scripts e roteiros experimentais da branch v1.
- [x] Escrever API, persistencia, UI, importacao e baseline coletivo.
- [x] Escrever collector automatico isolado com timeout, lock e status.
- [x] Exibir nomes dos clubes e formatacao pt-BR nas probabilidades.

## Validacao local
- [ ] Executar build e Compose; verificar Chromium/Xvfb e driver.
- [ ] Validar banco vazio e carga automatica 2026/2025 sem upload.
- [ ] Validar atualizacao sem duplicar e preservacao dos dados em falha.
- [ ] Testar indisponibilidade da fonte e status do collector.
- [ ] Executar testes do modelo e adicionar integracao/importacao.
- [ ] Validar UI, estados vazios e leitura dos percentuais.

## Restante da v1
- [ ] Adicionar migrations Alembic, lockfiles e CI.
- [ ] Revisar condicoes de uso antes de operacao recorrente.
- [ ] Importar estatisticas individuais opcionais com identidade conservadora.
- [ ] Comparar features coletivas/individuais em avaliacao temporal.
- [ ] Medir log loss, Brier e calibracao em periodo separado.
- [ ] Persistir previsoes, fontes, corte e versoes sem sobrescrever historico.
- [ ] Validar cobertura atual, adiamentos e horarios.
- [ ] Concluir aceite da v1.0 com evidencias reais.

Definition of Done: requisitos atendidos, testes executados e registrados e documentacao atualizada. Codigo escrito nao equivale a funcionalidade validada.
