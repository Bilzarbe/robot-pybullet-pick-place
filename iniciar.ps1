param([switch]$Rapido, [switch]$Demo, [ValidateSet('division','division-v2','bimanual','apendice','precision')][string]$Escena = 'division')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$pythonProyecto = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonProyecto)) { throw 'Falta el entorno. Consulta README.md.' }
if ($Escena -eq 'division') {
    if ($Rapido) { $argumentosEscena = @('scripts\run_robust_division.py', '--auto-authorize', '--authorize-division') }
    else {
        $argumentosEscena = @('src\robust_ui.py')
        if ($Demo) { $argumentosEscena += @('--auto-authorize', '--authorize-division') }
    }
    $argumentosEscena += @('--output', 'results\operative-v3\manual.json')
    & $pythonProyecto @argumentosEscena
} elseif ($Escena -eq 'division-v2') {
    if ($Rapido) { $argumentosEscena = @('src\tracking_division.py', '--auto-authorize', '--authorize-division') }
    else {
        $argumentosEscena = @('src\operative_ui.py')
        if ($Demo) { $argumentosEscena += @('--auto-authorize', '--authorize-division') }
    }
    $argumentosEscena += @('--output', 'results\operative-v2\manual.json')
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
