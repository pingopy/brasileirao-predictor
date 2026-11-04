#requires -Version 5.1
[CmdletBinding()]
param([switch]$Build)

$ErrorActionPreference = 'Stop'

function Invoke-Docker {
    param([string[]]$Arguments)
    & docker @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw ('Falha no Docker: ' + ($Arguments -join ' '))
    }
}

Get-Command docker -ErrorAction Stop | Out-Null
$repository = Split-Path -Parent $PSScriptRoot
$buildArguments = @()
if ($Build) { $buildArguments = @('--build') }

Push-Location $repository
try {
    Invoke-Docker -Arguments (@('compose', 'up', '-d') + $buildArguments + @('db', 'api'))

    $collectorId = & docker compose ps --status running --quiet collector
    if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel consultar o coletor' }
    $collecting = $false
    if ($collectorId) {
        $state = & docker compose exec -T collector python -c "import json; from pathlib import Path; p=Path('/collector/status.json'); print(json.loads(p.read_text()).get('status', 'unknown') if p.exists() else 'waiting')"
        if ($LASTEXITCODE -ne 0) {
            throw 'Nao foi possivel ler o estado do coletor. Confira docker compose logs collector antes de repetir.'
        }
        $collecting = (($state -join '').Trim() -eq 'running')
    }

    if ($collecting) {
        Write-Host 'Coleta ja em andamento; ela nao sera interrompida.'
    } else {
        Invoke-Docker -Arguments (@('compose', 'up', '-d', '--no-deps', '--force-recreate') + $buildArguments + @('collector'))
        Write-Host 'Coletor iniciado para uma nova tentativa de atualizacao.'
    }

    Invoke-Docker -Arguments (@('compose', 'up', '-d', '--no-deps') + $buildArguments + @('web'))
    Invoke-Docker -Arguments @('compose', 'ps')
    Write-Host 'Aplicacao: http://localhost:3000'
    Write-Host 'A coleta continua em segundo plano. Aguarde o status de sucesso no painel.'
    Write-Host 'Se houver falha ou bloqueio, nao repita em sequencia; consulte docker compose logs --tail=100 collector.'
} finally {
    Pop-Location
}
