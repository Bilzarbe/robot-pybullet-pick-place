param([switch]$Rapido, [switch]$Demo, [ValidateSet('apendice','precision')][string]$Escena = 'apendice')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$pythonProyecto = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonProyecto)) { throw 'Falta el entorno. Consulta README.md.' }
if ($Escena -eq 'apendice') {
    if ($Rapido) { $argumentosEscena = @('src\adaptive_exposure.py', '--auto-authorize') }
    else { $argumentosEscena = @('src\interactive_exposure.py') }
    $argumentosEscena += @('--output', 'results\appendix-adaptive\manual.json')
    if ($Demo -and -not $Rapido) { $argumentosEscena += '--auto-authorize' }
    & $pythonProyecto @argumentosEscena
} elseif ($Rapido) {
    & $pythonProyecto src\dvrk_pick_place.py --trials 20 --require-precision --output results\precision-v2\manual-benchmark.json
} else {
    & $pythonProyecto src\dvrk_pick_place.py --gui --realtime --require-precision --hold 5 --output results\precision-v2\manual-gui.json
}
exit $LASTEXITCODE
