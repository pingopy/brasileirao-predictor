# Integracao da API ao schema v1.2

## Ativacao explicita
DATA_BACKEND=legacy e o padrao: preserva a aplicacao atual e o coletor CSV. DATA_BACKEND=v12 exige migracoes 001 e 002 previamente validadas/aplicadas com backup e aprovacao. O startup apenas verifica versao 2; nao cria tabelas, nao aplica SQL e nao copia dados legados. Valor de configuracao desconhecido faz falhar em vez de escolher base silenciosamente. Compose nao foi alterado e continua em legacy.

## Fluxo integrado normalizado
Em v12, POST /imports/normalized recebe UploadFile JSON de ate 5 MB no contrato de IMPORT_V12.md e chama o importador transacional. Documento invalido retorna 422, conflito retorna 409, erro psycopg de persistencia retorna 503 sem expor SQL. GET /matches consulta predictor_v12 e preserva o formato usado pela interface. GET /players consulta estatisticas por jogador/clube na temporada ativa, com IDs externos, metricas e proveniencia. Ambos paginam ate 500 linhas e rejeitam anos fora da janela. O endpoint de jogadores mostra registros com estatisticas naquela temporada, nao todo o cadastro global.

A tela existente passa a receber jogos do novo schema quando a API esta em v12. O upload JSON e o endpoint de jogadores estao disponiveis pela documentacao /docs; a tela ainda possui formulario CSV legado, nao formulario JSON nem listagem de jogadores.

Previsoes usam somente partidas finished anteriores ao corte UTC, dentro da janela ativa e ate a temporada consultada. Partidas postponed/cancelled nao recebem previsoes. Nao usa estatisticas individuais no modelo e nao inventa horario ausente no schema.

## Limite importante do coletor
Em v12, /imports/schedule recusa CSV legado com 409. O coletor atual ainda envia esse CSV e portanto NAO e compativel com o modo v12: manter desativado nesse modo ate existir adaptador com IDs preservados. Nao ha fallback para gravar no banco errado. A ativacao v12 neste incremento e para o fluxo JSON normalizado, nao para coleta automatica completa.

## Testes
Usuario aprovou 75 testes da versao anterior em PostgreSQL descartavel. Isso nao valida este commit. Foram verificados sintaxe de quatro arquivos Python e cinco testes isolados de logica da API; tres testes do coletor foram pulados no ambiente temporario por ausencia do arquivo. Novos testes test_v12_service.py exercitam importacao e leitura SQL de jogos/jogadores e paginacao usando a fixture PostgreSQL existente; nao foram executados no banco pelo assistente. Adaptador de teste nao valida pool SQLAlchemy nem isolamento HTTP real. Repetir a suite completa em banco descartavel com o comando anterior. O workflow atual lista arquivos explicitamente e ainda nao inclui test_v12_service.py.

## Ainda necessario para encerrar a feature original
Adaptador seguro de calendarios e jogadores para o coletor, IDs estaveis verificaveis nos arquivos individuais, carga em lotes/resumo detalhado, reaproveitamento de historico validado, interface de jogadores e alinhamento de backtest/auditoria. Nenhuma migracao foi executada no banco local. Nao declarar a coleta automatica no novo schema ou a feature inteira como concluida.
