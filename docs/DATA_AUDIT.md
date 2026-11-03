# Auditoria de dados

Revisão: 2026-11-03. Separar evidência documental, amostra analisada e acesso ao servidor validado.

## Soccerdata — prioridade de prova
Documentação: https://soccerdata.readthedocs.io/en/latest/reference/fbref.html
Métodos documentados: available_leagues, read_seasons, read_schedule e read_player_match_stats. Nenhuma execução validada neste projeto. Descobrir identificador da liga e temporadas; não presumir cobertura ou colunas. Testar uma temporada, depois uma partida individual. Registrar versão instalada e arquivos retornados.

## CBF — amostra efetivamente analisada
Endpoint observado: https://www.cbf.com.br/api/cbf/jogos/campeonato/1260611/
Arquivo fornecido pelo usuário, sem revalidação direta do servidor. Raiz: total, grupos e jogos. Foram encontrados 360 registros e IDs únicos, 20 clubes e rodadas 1–36 com dez jogos cada. Datas válidas entre 28/01/2026 e 25/11/2026. Documentos: 332 listas e 28 nulos. Há jogos futuros com gols zero; não interpretar como empates. Não existe status explícito nas chaves dos registros analisados. Rodadas 37 e 38 ausentes; motivo não investigado. Não assumir que o ID da competição é calculável pelo ano. Filtro por rodada relatado pelo usuário ainda não validado.

## Football-Data — triagem documental
https://www.football-data.co.uk/brazil.php
Página de downloads gratuitos localizada; atualização exibida na consulta: 21/09/26. CSV não recuperado no ambiente de consulta. Cobertura, qualidade e condições de reutilização ainda não aprovadas.

## caRtola — candidato individual
https://github.com/henriquepgomide/caRtola
README menciona histórico desde 2014 e título até 2025. Arquivos brutos não auditados. Licença do repositório não comprova direitos irrestritos sobre dados de terceiros.

## FBref — limitação relevante
https://www.sports-reference.com/blog/2026/01/fbref-stathead-data-update/
Comunicado de 20/01/2026 anuncia retirada dos dados avançados. Não prometer xG ou métricas removidas por usar soccerdata. Conferir política de uso: https://www.sports-reference.com/data_use.html

## Outros candidatos
Soccer Wiki: cadastro colaborativo e página de download XML; conteúdo exportado, histórico e condições não aprovados. Não usar ratings sem metodologia e histórico verificáveis.
worldfootballR: repositório arquivado em 18/09/2025; não adotar como nova dependência.

## Checklist de aprovação
- Preservar arquivo bruto localmente com fonte, data de coleta e hash.
- Conferir competição, temporada, contagem, IDs e clubes.
- Medir nulos, duplicatas e conflitos.
- Separar agendamento de resultado confirmado.
- Validar placares em amostra com referência oficial e registrar divergências.
- Não confundir rodada com cronologia efetiva.
- Verificar condições de coleta e reutilização antes de automatizar.
- Indicadores individuais exigem significado, vínculo histórico e disponibilidade temporal verificáveis; excluir se não passarem.

## Status
Nenhuma fonte aprovada integralmente. Soccerdata em avaliação; CBF com auditoria estrutural parcial. Não há comprovação de completude histórica ou atualização operacional.
