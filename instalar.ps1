$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:UV_CACHE_DIR = Join-Path $PSScriptRoot '.cache\uv'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $PSScriptRoot '.tools\python'
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    throw 'Se necesita uv (https://docs.astral.sh/uv/) o crear manualmente un entorno Python 3.11. Consulta README.md.'
}
uv python install 3.11
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv venv --python 3.11 .venv
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
exit $LASTEXITCODE
