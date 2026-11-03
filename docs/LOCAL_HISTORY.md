# Teste local de historico FBref

## Escopo
Manter FBref/soccerdata, coletando apenas calendarios com resultados por temporada, nao todas as estatisticas nem bases individuais. Intervalo solicitado: 2020 a 2026. Nao altera worker Docker, modelo ou banco. Codigo preparado, mas nao executado no Windows do usuario nem validado contra a fonte nesta entrega. Nao ha garantia de resolver CAPTCHA. Verificar as condicoes de acesso da fonte; executar localmente nao amplia permissoes de uso.

## Preparacao no Windows
Parar o collector para evitar consultas concorrentes. Usar o Python do venv local, nao docker compose exec. Instalar a mesma dependencia do collector. A versao fixada deve ser compativel com seu Python; se pip falhar, enviar o erro antes de trocar versoes. Chrome local pode ser necessario; --browser permite informar seu executavel. O script verifica se a classe instalada suporta headless=False. Nao modifica tkinter nem instala software de sistema.

Depois de atualizar a feature/v1.0:
```powershell
docker compose stop collector
python -m pip install -r collector/requirements.txt
python collector/download_local.py --start 2025 --end 2025
```
A primeira consulta e um piloto. Nao iniciar o lote se o piloto falhar. O navegador e visivel; se houver uma verificacao humana permitida, interagir normalmente. O wrapper nao adiciona proxies, troca de IP, cookies importados, servicos de CAPTCHA ou ajustes para contornar bloqueios. A biblioteca pode ter comportamento interno de tentativa propria; se o bloqueio persistir, interromper com Ctrl+C, nao insistir automaticamente. Nao presumir que uma sessao aberta manualmente em outro navegador sera compartilhada.

Se o piloto concluir e os arquivos puderem ser inspecionados:
```powershell
python collector/download_local.py --start 2020 --end 2026
```
Arquivos ficam, por padrao, em $HOME/brasileirao-data/fbref, fora do repositorio. Pode selecionar outra pasta com --output. Configuracao da liga isolada nessa pasta. CSV por temporada com BOM UTF-8, cache habilitado e manifesto downloads.json com versao, linhas, hash e falhas. Cada temporada baixada com hash correspondente e reutilizada, inclusive 2026: o script e para um snapshot de teste, nao atualizacao continua. Para obter novo snapshot, escolher outra pasta. Dez segundos entre temporadas nao constituem garantia de conformidade com limites da fonte. Ao falhar, para o lote; nao altera o agendador existente. Ctrl+C pode interromper antes de gravar o manifesto da tentativa atual.

## Aceite antes da importacao
Enviar downloads.json e a saida do piloto; nao publicar os datasets no GitHub. downloaded significa apenas arquivo nao vazio com colunas esperadas, nao cobertura completa. Conferir temporada real, calendario, nomes, datas, placares, duplicatas e quantidade de jogos encerrados antes de importar. Respeitar ausencia de partidas futuras e temporada atual incompleta. A temporada 2020 pode ter partidas em outro ano civil; o normalize atual da API exige day.year == season. Essa regra precisa ser revisada com testes antes de importar historicos: nao mudar datas para forcar aceite.

Apos importacao explicitamente aprovada, refazer auditoria e backtest, preservando a avaliacao anterior. Baixar 2020-2026 nao obriga usar todo esse historico sem ponderacao no modelo. Maior historico nao garante melhores metricas. Os dados retrospectivos nao garantem disponibilidade point-in-time original.
