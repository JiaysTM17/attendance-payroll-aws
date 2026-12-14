# Script tam dung RDS cuoi buoi lam viec de tiet kiem credit AWS Learner Lab
# Luu y: RDS tu dong bat lai sau 7 ngay neu chi Stop, nen can theo doi thuong xuyen.

$Region = "us-east-1"
$DbInstanceId = "attendance-payroll-db"

if (-not (Get-Command aws -ErrorAction SilentlyContinue)) {
    $candidatePaths = @(
        "C:\Program Files\Amazon\AWSCLIV2",
        "$env:LOCALAPPDATA\Programs\Amazon\AWSCLIV2\Amazon\AWSCLIV2"
    )
    $foundPath = $candidatePaths | Where-Object { Test-Path (Join-Path $_ "aws.exe") } | Select-Object -First 1
    if ($foundPath) { $env:Path += ";$foundPath" }
}

Write-Host "Dang gui lenh dung RDS instance: $DbInstanceId ..."
aws rds stop-db-instance --db-instance-identifier $DbInstanceId --region $Region
aws rds describe-db-instances --db-instance-identifier $DbInstanceId --region $Region --query "DBInstances[0].{Identifier:DBInstanceIdentifier,Status:DBInstanceStatus}" --output table
