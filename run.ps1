param([Parameter(ValueFromRemainingArguments=$true)][string[]]$LaunchArgs)
$ErrorActionPreference = "Stop"
$python = if ($env:NST_PYTHON) { $env:NST_PYTHON } else { (Get-Command python -ErrorAction Stop).Source }
& $python "$PSScriptRoot/launch.py" @LaunchArgs
exit $LASTEXITCODE
