# Prova de estatisticas individuais

## Estado
Script preparado, acesso individual ainda nao executado. T04 continua pendente. Calendario de 2025 coletado localmente pelo usuario: 380 registros. Auditoria do arquivo confirmou 380 IDs unicos, 20 clubes, 38 rodadas com dez jogos e 19 mandos/19 visitas por clube. Placares ainda sem conferencia externa. Dois nomes de estadio truncados; nao usar estadio nas primeiras features.

## Partida selecionada
Cruzeiro 2 x 1 Mirassol, 29/03/2025, game_id 384fc731, conforme calendario enviado. Selecionada por ser uma partida concreta do arquivo, nao por garantia de riqueza dos dados. A chamada individual usa summary e uma lista contendo apenas esse ID; o cliente pode consultar metadados/calendario como parte do processamento interno.

## Executar no PowerShell
```powershell
git switch spike/soccerdata
git pull --ff-only origin spike/soccerdata
.\.venv\Scripts\python.exe scripts/test_soccerdata_players.py
```
Reutiliza dependencias e configuracao personalizada ja instaladas. Para outra partida, usar --match-id com ID confirmado no calendario; --league e --season devem corresponder. Nao executar coletas em paralelo. Nao ha timeout global: interromper com Ctrl+C se nao houver progresso ou houver bloqueio; nao tentar contornar protecoes.

## Saidas locais
data/validation/soccerdata_players/<execucao>/players_summary.csv e report.json. CSV preserva os niveis originais das colunas; nao assumir uma unica linha de cabecalho. Dados ignorados pelo Git.

## Aceite posterior
- Conferir se retornaram somente a partida e os dois clubes esperados.
- Identificar linhas individuais versus totais da equipe.
- Conferir IDs, nomes, minutos e gols apenas se existirem na tabela retornada.
- Medir nulos por indicador, sem substituir por zero.
- Nao somar minutos ou gols antes de excluir totais e entender gols contra e demais regras.
- Comparar amostra de jogadores com sumula ou referencia independente; gols de jogadores nao sao obrigatoriamente iguais ao placar devido a gols contra.
- Nao esperar xG ou outras metricas removidas so porque summary foi solicitado.
- Uma partida valida apenas uma amostra; aprovacao historica exige outras partidas e temporadas.

Solicitar ao usuario report.json e players_summary.csv. Erros devem ser revisados para remover credenciais antes de compartilhar. Status downloaded_not_validated significa coleta concluida, nao fonte aprovada. Nenhuma estatistica individual alimenta o modelo antes da auditoria.
