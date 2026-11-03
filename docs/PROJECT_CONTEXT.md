# Contexto — fundacao da v1.2

Atualizado em 2026-11-03. Branch feature/v1.2 criada da feature/v1.0 no commit 02727aa. Escopo acordado: jogos e jogadores de 2022 ATE 2026, inclusive. Nao apenas 2022. Main, feature/v1.0 e spike/soccerdata preservadas.

## Evidencias anteriores
Usuario executou 11 testes com sucesso na v1.0. Backtest de 2026: 310 avaliados, 20 ignorados, log loss Poisson 1.0275673270724694 versus referencia 1.0550721119291226. Auditoria passou com aviso de ausencia de temporadas anteriores; sem comprovacao de significancia ou desempenho prospectivo. Organizacao local dos dois relatorios de 2026 concluida pelo usuario, com manifest e hashes; ambientes e banco preservados.

## Fundacao v1.2
app.scope define 2022-2026 e caminhos raw/processed/reports. tools/initialize_workspace.py planeja por padrao e cria somente pastas externas com --apply. backend/migrations/001_v12_initial.sql define schema PostgreSQL isolado predictor_v12, versao inicial, clubes, jogadores, lotes de importacao, partidas e estatisticas individuais por clube/temporada. SQL foi preparado, NAO executado. Nao e uma instalacao Alembic nem uma migracao automatica do legado.

## Verificacao desta entrega
Sete verificacoes de funcoes de escopo e pastas passaram em ambiente Python temporario: intervalo, entradas invalidas, simulacao sem escrita, quinze pastas, idempotencia, conflito de manifesto e recusa de pasta interna ao repositorio. Nao foi executada a suite pytest do checkout, Docker ou PostgreSQL. SQLAlchemy nao esta instalado no ambiente de verificacao do assistente. Testes de workspace no container backend sao pulados porque tools nao integra seu contexto de build; executar tambem no checkout.

## Dados e limites
Calendarios locais 2022-2026 apresentaram 380 linhas e intervalos de datas coerentes, nao auditoria completa de placares. Consulta rotulada 2020 apontou URL de 2021; ambos fora do novo escopo. Coleta individual foi interrompida por homonimos. IDs estaveis da fonte sao obrigatorios no novo cadastro; nome ou nascimento nao bastam para fundir pessoas. Arquivos brutos e indisponibilidade devem ser preservados; ausencia nao vira zero. Totais de temporada nao servem para prever partidas anteriores dessa mesma temporada.

## Ainda pendente
Validar SQL em PostgreSQL descartavel com rollback e testes de restricoes; aprovar e aplicar no banco local com backup; implementar importadores idempotentes e resolucao de identidade; consolidar as cinco categorias de jogadores sem duplicar metricas e com proveniencia por campo; organizar originais sem apagar downloads; adaptar API, interface, coletores e avaliacao ao escopo compartilhado. O codigo antigo ainda opera em suas tabelas e configuracoes anteriores: a restricao de escopo nao esta integrada de ponta a ponta. Nao executar antigos lotes 2020-2026 para popular o novo schema.
