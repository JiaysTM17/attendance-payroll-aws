$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BuildDir = Join-Path $ScriptDir "package"
$ZipPath = Join-Path $ScriptDir "payslip_lambda.zip"

if (Test-Path $BuildDir) { Remove-Item -Recurse -Force $BuildDir }
if (Test-Path $ZipPath) { Remove-Item -Force $ZipPath }

New-Item -ItemType Directory -Path $BuildDir | Out-Null

# Cai dat thu vien pure-Python fpdf vao thu muc package de chay duoc tren AWS Lambda
python -m pip install -r (Join-Path $ScriptDir "requirements.txt") -t $BuildDir --upgrade

Copy-Item (Join-Path $ScriptDir "lambda_function.py") -Destination $BuildDir -Force

Compress-Archive -Path "$BuildDir\*" -DestinationPath $ZipPath -Force
Write-Host "Da dong goi xong: $ZipPath"
