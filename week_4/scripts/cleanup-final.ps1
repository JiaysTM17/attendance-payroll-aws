# Kich ban kiem tra va don dep tai nguyen cuoi ky (Tuan 4 - Chi chay SAU KHI quay xong Video Demo & chup Cost Explorer)
# Nguoi thuc hien: Truong Gia Kiet (24110032)

param(
    [string]$Region = "us-east-1",
    [string]$Week3TestStack = "attendance-payroll-week3-iac",
    [string]$DBInstanceId = "attendance-payroll-db",
    [string]$EBEnvironmentName = "attendance-payroll-env",
    [switch]$TerminateEB
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command aws -ErrorAction SilentlyContinue)) {
    $candidatePaths = @(
        "C:\Program Files\Amazon\AWSCLIV2",
        "$env:LOCALAPPDATA\Programs\Amazon\AWSCLIV2\Amazon\AWSCLIV2"
    )
    $foundPath = $candidatePaths | Where-Object { Test-Path (Join-Path $_ "aws.exe") } | Select-Object -First 1
    if ($foundPath) { $env:Path += ";$foundPath" }
}

Write-Host "=== 1. Xac nhan CloudFormation Stack test ($Week3TestStack) da duoc xoa ==="
$stackStatus = $null
try {
    $stackStatus = aws cloudformation describe-stacks --stack-name $Week3TestStack --region $Region --query "Stacks[0].StackStatus" --output text 2>$null
}
catch {
    $stackStatus = $null
}

if ($stackStatus -and $stackStatus -ne "None") {
    Write-Host "Phat hien stack test con ton tai ($stackStatus). Dang xoa..."
    aws cloudformation delete-stack --stack-name $Week3TestStack --region $Region
    aws cloudformation wait stack-delete-complete --stack-name $Week3TestStack --region $Region
    Write-Host "Da xoa sach stack $Week3TestStack."
}
else {
    Write-Host "OK: Khong con CloudFormation stack test ($Week3TestStack)."
}

Write-Host "`n=== 2. Kiem tra va dung Amazon RDS ($DBInstanceId) ==="
$dbStatus = aws rds describe-db-instances `
    --db-instance-identifier $DBInstanceId `
    --region $Region `
    --query "DBInstances[0].DBInstanceStatus" `
    --output text

Write-Host "Trang thai RDS hien tai: $dbStatus"
if ($dbStatus -eq "available") {
    Write-Host "Dang dung RDS $DBInstanceId de tranh phat sinh cuoc phi cuoi ky..."
    aws rds stop-db-instance --db-instance-identifier $DBInstanceId --region $Region | Out-Null
    Write-Host "Da gui lenh stop-db-instance thanh cong."
}
elseif ($dbStatus -eq "stopped" -or $dbStatus -eq "stopping") {
    Write-Host "OK: RDS da o trang thai $dbStatus."
}

Write-Host "`n=== 3. Kiem tra trang thai Elastic Beanstalk & EC2 ==="
aws elasticbeanstalk describe-environments `
    --environment-names $EBEnvironmentName `
    --region $Region `
    --query "Environments[0].{Name:EnvironmentName,Status:Status,Health:Health,Version:VersionLabel}" `
    --output table

if ($TerminateEB) {
    Write-Host "Dang terminate Elastic Beanstalk environment $EBEnvironmentName theo tuy chon..."
    aws elasticbeanstalk terminate-environment --environment-name $EBEnvironmentName --region $Region | Out-Null
}

Write-Host "`n=== 4. Quet file rac __pycache__ trong thu muc du an ==="
$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$caches = Get-ChildItem -Path $repoRoot -Directory -Recurse -Filter "__pycache__" -ErrorAction SilentlyContinue
if ($caches) {
    $caches | Remove-Item -Recurse -Force
    Write-Host "Da xoa $($caches.Count) thu muc __pycache__."
}
else {
    Write-Host "OK: Khong co thu muc __pycache__."
}
