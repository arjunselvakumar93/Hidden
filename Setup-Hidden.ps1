param([string]$PythonPath = '')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if ($PythonPath) {
    $PythonPath = (Resolve-Path -LiteralPath $PythonPath).Path
    & $PythonPath -m scripts.presentation_setup --python $PythonPath
} else {
    python -m scripts.presentation_setup
}
if ($LASTEXITCODE -ne 0) { throw 'Presentation setup failed. Review the error above.' }
