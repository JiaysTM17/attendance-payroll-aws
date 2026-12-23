# Kich ban quan ly phien lam viec (Start / Stop RDS & Kiem tra trang thai EB/CloudWatch)
# Nguoi thuc hien: Truong Gia Kiet (24110032)

param(
    [ValidateSet("start", "stop", "status")]
    [string]$Action = "status",
    [string]$Region = "us-east-1",
    [string]$DbInstanceId = "attendance-payroll-db",
    [string]$EbEnvName = "attendance-payroll-env"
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

function Show-Status {
    Write-Host "`n=== Trang thai Amazon RDS ($DbInstanceId) ==="
    aws rds describe-db-instances `
        --db-instance-identifier $DbInstanceId `
        --region $Region `
        --query "DBInstances[0].{Identifier:DBInstanceIdentifier,Status:DBInstanceStatus,Class:DBInstanceClass,AZ:AvailabilityZone}" `
        --output table

    Write-Host "`n=== Trang thai Elastic Beanstalk ($EbEnvName) ==="
    aws elasticbeanstalk describe-environments `
        --environment-names $EbEnvName `
        --region $Region `
        --query "Environments[0].{Name:EnvironmentName,Status:Status,Health:Health,Version:VersionLabel,URL:CNAME}" `
        --output table

    Write-Host "`n=== Trang thai CloudWatch Alarms ==="
    aws cloudwatch describe-alarms `
        --alarm-name-prefix "AttendancePayroll-" `
        --region $Region `
        --query "MetricAlarms[].{AlarmName:AlarmName,State:StateValue,ActionsEnabled:ActionsEnabled}" `
        --output table
}

$currentStatus = aws rds describe-db-instances --db-instance-identifier $DbInstanceId --region $Region --query "DBInstances[0].DBInstanceStatus" --output text
Write-Host "Trang thai RDS hien tai: $currentStatus"

if ($Action -eq "start") {
    if ($currentStatus -eq "stopped") {
        Write-Host "Dang khoi dong RDS $DbInstanceId..."
        aws rds start-db-instance --db-instance-identifier $DbInstanceId --region $Region | Out-Null
        Write-Host "Dang cho RDS chuyen sang trang thai available..."
        aws rds wait db-instance-available --db-instance-identifier $DbInstanceId --region $Region
    }
    elseif ($currentStatus -ne "available") {
        Write-Host "RDS dang o trang thai '$currentStatus', vui long doi on dinh roi thu lai."
    }
    Show-Status
}
elseif ($Action -eq "stop") {
    if ($currentStatus -eq "available") {
        Write-Host "Dang tam dung RDS $DbInstanceId de tiet kiem ngan sach Learner Lab..."
        aws rds stop-db-instance --db-instance-identifier $DbInstanceId --region $Region | Out-Null
    }
    else {
        Write-Host "RDS da o trang thai '$currentStatus', khong can stop them."
    }
    Show-Status
}
else {
    Show-Status
}
