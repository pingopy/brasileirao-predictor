# Prova local de soccerdata

## Status
Script adicionado na branch spike/soccerdata. Nao executado contra a fonte nem validado neste commit. T02 continua pendente de execucao; T03 e T04 continuam pendentes. O historico em PROJECT_CONTEXT descreve o planejamento anterior; este documento registra a adicao do script. Sem alteracao da main.

## Objetivo
Descobrir ligas e testar calendario de uma temporada. Nao coleta jogadores nesta etapa e nao garante cobertura do Brasileirao. Soccerdata e uma biblioteca cliente, nao uma API independente de dados.

## Ambiente
Usar Python 3.11 ou superior em ambiente virtual. Se o instalador exigir versao superior, respeitar o requisito da versao publicada. As dependencias estao sem pin nesta prova; as versoes efetivamente instaladas ficam no report.json.

Windows PowerShell, na raiz do repositorio:
```powershell
git switch spike/soccerdata
git pull --ff-only origin spike/soccerdata
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-soccerdata.txt
python scripts/test_soccerdata.py --list-leagues
```

Linux/macOS: ativar com `source .venv/bin/activate`; os demais comandos Python sao iguais. Se a ativacao no PowerShell for bloqueada, usar diretamente `.\.venv\Scripts\python.exe` no lugar de `python`, sem mudar a politica do sistema.

Copiar o identificador brasileiro EXATO da lista, confirmar a competicao e executar substituindo o marcador:
```bash
python scripts/test_soccerdata.py --league "IDENTIFICADOR_CONFIRMADO" --season 2025
```
Se o Brasileirao nao aparecer, registrar a limitacao; nao selecionar outra liga como substituta.

## Saidas
Cada execucao cria uma pasta em data/validation/soccerdata. A descoberta salva available_leagues.json e report.json; o teste bem-sucedido tambem salva seasons.csv e schedule.csv. Cache compartilhado em data/cache/soccerdata/FBref. Dados e ambiente ignorados pelo Git.

Codigo de saida 0 significa descoberta ou download concluido, nao base aprovada. Codigo 1 indica falha da prova; argumentos invalidos usam codigo 2. Dependencia ausente tambem gera report.json. Nao ha timeout global neste script: se ficar preso, interromper com Ctrl+C e relatar a etapa. O cliente pode fazer novas tentativas internamente; nao adicionamos retries externos ou proxies.

## Avaliacao
Conferir liga, temporada, linhas, datas, placares, cobertura e duplicatas. Duplicata de indice e apenas sinal diagnostico. Zero nao prova jogo encerrado. Nao aprovar so porque houve download. Comparar resultados com referencia oficial antes de usar em treino. Depois de aprovar calendario, criar task de teste individual limitado a uma partida.

Compartilhar report.json e, se necessario, erro sanitizado do terminal. Nunca publicar cookies, tokens, URLs assinadas ou arquivo bruto. Nao contornar autenticacao, CAPTCHA ou bloqueios. Rever condicoes de uso da fonte antes de automatizar.
