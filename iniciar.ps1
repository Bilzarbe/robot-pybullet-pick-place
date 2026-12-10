param([switch]$Rapido, [switch]$Demo, [ValidateSet('division','bimanual','apendice','precision')][string]$Escena = 'division')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$pythonProyecto = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonProyecto)) { throw 'Falta el entorno. Consulta README.md.' }
if ($Escena -eq 'division') {
    if ($Rapido) { $argumentosEscena = @('src\synthetic_division.py', '--auto-authorize', '--authorize-division') }
    else {
        $argumentosEscena = @('src\interactive_division.py')
        if ($Demo) { $argumentosEscena += @('--auto-authorize', '--authorize-division') }
    }
    $argumentosEscena += @('--output', 'results\division\manual.json')
    & $pythonProyecto @argumentosEscena
} elseif ($Escena -eq 'bimanual') {
    if ($Rapido) { $argumentosEscena = @('src\bimanual_exposure.py', '--auto-authorize') }
    else { $argumentosEscena = @('src\interactive_bimanual.py') }
    $argumentosEscena += @('--output', 'results\bimanual\manual.json')
    if ($Demo -and -not $Rapido) { $argumentosEscena += '--auto-authorize' }
    & $pythonProyecto @argumentosEscena
} elseif ($Escena -eq 'apendice') {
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
