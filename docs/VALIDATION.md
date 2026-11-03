# Aceite da avaliacao retrospectiva

## Estado
Backtest real enviado pelo usuario: 310 avaliados, 20 ignorados, corte exclusivo 2026-11-03. Poisson: log loss 1.0275673270724694, Brier soma multiclasses 0.6176315179850772, acuracia 0.5064516129032258. Referencia: 1.0550721119291226, 0.6357543960365729, 0.4870967741935484. Isso nao demonstra significancia estatistica, retorno financeiro nem validade prospectiva. A saida da suite atualizada ainda nao foi fornecida.

## Comandos PowerShell
Executar cada etapa somente se a anterior concluir sem erro. Se houver alteracoes locais conflitantes, parar; nao usar reset hard.
```powershell
git fetch origin refs/heads/feature/v1.0:refs/remotes/origin/feature/v1.0
git merge --ff-only refs/remotes/origin/feature/v1.0
docker compose up --build -d api
docker compose exec -T api python -m pytest tests -q
```
Apenas depois dos testes passarem:
```powershell
docker compose exec -T api python -m app.validate --season 2026 --as-of 2026-11-03 --output /tmp/validation-2026.json
$validationExit = $LASTEXITCODE
docker compose cp api:/tmp/validation-2026.json ./validation-2026.json
Write-Host "Validation exit code: $validationExit"
```
A copia e binaria e nao transporta nomes pela decodificacao de stdout do PowerShell. JSON e gravado UTF-8 com escapes ASCII pelo proprio Python. Se o comando falhar antes de gravar, nao confiar em arquivo antigo. Relatorio contem partidas de terceiros: manter local, nao commitar o dataset.

## Interpretacao
- failed: erros de consistencia; nao aceitar a validacao tecnica.
- passed_with_warnings: verificacoes implementadas passaram, mas ha ressalvas a revisar.
- passed: verificacoes implementadas passaram; nao significa modelo estatisticamente comprovado.

A auditoria reconcilia alvos e contagens, IDs unicos, datas e tamanho do historico, placares, probabilidades normalizadas, referencia e tres metricas agregadas recalculadas. O backtest usa o modelo real. Os testes adicionais verificam invariancia a resultados do proprio alvo e de partidas do mesmo dia. Fixtures sinteticas nao representam um calendario real.

## Codificacao e cobertura
Consultar audit.database_team_names e audit.suspicious_database_names. Lista suspeita vazia e nomes corretos no novo JSON sugerem corrupcao no transporte do relatorio anterior, sem provar a origem exata. Se o banco ja devolver nomes corrompidos, investigar coleta e importacao antes de reparar. A heuristica pode ter falsos positivos ou negativos; nao valida identidade entre aliases.

Consultar completed_history_by_season e prior_season_rows. Ausencia de temporadas anteriores nao invalida automaticamente o experimento: registrar como inicio sem historico anterior, sem alegar cobertura plurianual. Nao importar novas temporadas sem verificar fonte, esquema e autorizacao de uso.

## Fechamento
Para finalizar o aceite tecnico, anexar a saida do pytest e o novo JSON, revisar errors e warnings e confirmar a integridade dos nomes. Esses passos no PostgreSQL do usuario ainda estao pendentes no momento da publicacao deste codigo. Nenhuma mudanca no modelo ou reparo de banco foi feito. Desempenho generalizavel e calibracao exigem avaliacao separada; preservar resultados atuais e nao chamar este periodo de teste intocado apos ajustes.
