# Contexto do projeto

Última revisão: 2026-11-03.

## Acordado
Brasileirão Série A, previsão das próximas rodadas, custo adicional zero e execução local. Estatísticas individuais não confiáveis ficam de fora. Sem n8n. Documentação não substitui README.

## Criado
Repositório e documentação inicial: README, AGENTS, contexto, tasks, auditoria, dicionário proposto e decisões.

## Evidências anteriores
Uma resposta JSON da CBF enviada pelo usuário foi analisada: 360 partidas, 360 IDs únicos, 20 clubes, rodadas 1 a 36 com dez jogos por rodada. Datas de 28/01/2026 a 25/11/2026; 332 registros com lista de documentos e 28 com documentos nulos. Havia 28 partidas posteriores a 03/11/2026. Nenhuma data inválida no parser usado. Não houve validação cruzada dos placares.

## Prioridade atual
O usuário escolheu testar soccerdata antes de implementar coleta própria. A biblioteca não foi executada no ambiente local do usuário até o último relato. CBF permanece referência de comparação, não integração implementada.

## Não implementado
Aplicação, migrations, importador, banco populado, features, modelos, testes, CI, dashboard e jobs. O script mostrado na conversa ainda não faz parte do repositório.

## Próximo passo
Registrar ambiente e versão do soccerdata; descobrir a liga brasileira; consultar uma temporada e o calendário; auditar os arquivos retornados. Só depois testar estatísticas individuais de uma partida.
