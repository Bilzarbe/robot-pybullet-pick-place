param([switch]$Rapido)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$pythonProyecto = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonProyecto)) { throw 'Falta el entorno. Consulta README.md.' }
if ($Rapido) {
    & $pythonProyecto src\dvrk_pick_place.py --trials 20 --output results\dvrk-benchmark.json
} else {
    & $pythonProyecto src\dvrk_pick_place.py --gui --realtime --hold 5 --output results\dvrk-gui.json
}
exit $LASTEXITCODE
