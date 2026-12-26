param(
    [string]$SourceFile,
    [ValidateSet('cpython', 'pypy', 'codon')][string]$Runtime,
    [string[]]$ProgramArguments
)
$ErrorActionPreference = 'Stop'
$installation = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'installation.json') -Raw | ConvertFrom-Json
$pythonExecutable = $installation.linuxRoot + '/cpython/bin/python'
$runner = $installation.linuxRoot + '/run.py'
if (-not $Runtime) {
    $selectionPath = Join-Path $env:LOCALAPPDATA 'AtCoderPython\runtime.txt'
    $Runtime = if (Test-Path -LiteralPath $selectionPath) { (Get-Content -LiteralPath $selectionPath -Raw).Trim() } else { 'cpython' }
}
if ($Runtime -notin @('cpython', 'pypy', 'codon')) { throw "Invalid AtCoder Python runtime: $Runtime" }
$resolved = (Resolve-Path -LiteralPath $SourceFile).Path.Replace('\', '/')
if ($MyInvocation.ExpectingInput) {
    $input | & wsl.exe -d $installation.distro --exec $pythonExecutable $runner $Runtime $resolved @ProgramArguments
} else {
    & wsl.exe -d $installation.distro --exec $pythonExecutable $runner $Runtime $resolved @ProgramArguments
}
exit $LASTEXITCODE
