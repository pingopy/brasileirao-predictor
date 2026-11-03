<#
Simulacao: .\tools\organize_workspace.ps1
Aplicar:   .\tools\organize_workspace.ps1 -Apply
Move apenas os dois relatorios locais de 2026, com hashes e diario.
Nao remove ambientes, data, downloads, locks ou volumes. Nao altera temporadas.
#>
[CmdletBinding()]
param([switch]$Apply)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fffffff'
$archive = Join-Path (Split-Path $root -Parent) "brasileirao-arquivo\$stamp"
$plan = @()

foreach ($name in @('backtest-2026.json', 'validation-2026.json')) {
    $source = Join-Path $root $name
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { continue }
    $tracked = @(git -C $root ls-files -- $name)
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao verificar arquivos versionados.' }
    if ($tracked.Count -gt 0) { throw "Arquivo versionado; nao mover automaticamente: $name" }
    $plan += [pscustomobject]@{
        Source = $source
        Destination = (Join-Path $archive $name)
        SHA256 = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
        Status = 'planned'
    }
}

if ($plan.Count -eq 0) {
    Write-Host 'Nenhum relatorio alvo encontrado. Nada alterado.'
    return
}
$plan | Format-Table Source, Destination -AutoSize
if (-not $Apply) {
    Write-Host 'SIMULACAO: nada alterado. Execute com -Apply para arquivar.'
    return
}

New-Item -ItemType Directory -Path $archive -ErrorAction Stop | Out-Null
$journal = Join-Path $archive 'manifest.json'
$plan | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $journal -Encoding utf8
foreach ($item in $plan) {
    if ((Get-FileHash -LiteralPath $item.Source -Algorithm SHA256).Hash -ne $item.SHA256) {
        throw "Arquivo mudou apos o planejamento: $($item.Source)"
    }
    if (Test-Path -LiteralPath $item.Destination) { throw 'Destino ja existe; operacao interrompida.' }
    $item.Status = 'moving'
    $plan | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $journal -Encoding utf8
    Move-Item -LiteralPath $item.Source -Destination $item.Destination -ErrorAction Stop
    if ((Get-FileHash -LiteralPath $item.Destination -Algorithm SHA256).Hash -ne $item.SHA256) {
        throw "Hash divergente no arquivo arquivado: $($item.Destination)"
    }
    $item.Status = 'archived'
    $plan | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $journal -Encoding utf8
}
Write-Host "Relatorios arquivados em: $archive"
Write-Host 'Para restaurar, use Source e Destination do manifest.json; nao sobrescreva arquivos existentes.'
Write-Host 'Ambientes, dados, locks e banco preservados. Restricao a 2022 ainda nao implementada.'
