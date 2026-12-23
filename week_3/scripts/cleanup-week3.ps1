# Kich ban don dep CloudFormation Stack test Tuan 3 & xac nhan RDS da Stop
# Nguoi thuc hien: Truong Gia Kiet (24110032)

param(
    [string]$Region = "us-east-1",
    [string]$Week3Stack = "attendance-payroll-week3-iac",
    [string]$FoundationStack = "attendance-payroll-week1-foundation",
    [string]$LambdaS3Key = "iac/payslip_lambda.zip",
    [switch]$RemoveS3Artifact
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

Write-Host "=== 1. Xoa CloudFormation Stack test ($Week3Stack) ==="
$stackExists = $true
try {
    aws cloudformation describe-stacks --stack-name $Week3Stack --region $Region | Out-Null
}
catch {
    $stackExists = $false
}

if ($stackExists) {
    aws cloudformation delete-stack --stack-name $Week3Stack --region $Region
    if ($LASTEXITCODE -ne 0) { throw "delete-stack that bai." }
    Write-Host "Dang cho xoa xong stack $Week3Stack..."
    aws cloudformation wait stack-delete-complete --stack-name $Week3Stack --region $Region
    Write-Host "Da xoa thanh cong stack $Week3Stack."
}
else {
    Write-Host "Stack $Week3Stack khong ton tai hoac da duoc xoa truoc do."
}

if ($RemoveS3Artifact) {
    $BucketName = aws cloudformation describe-stacks --stack-name $FoundationStack --region $Region --query "Stacks[0].Outputs[?OutputKey=='PaySlipBucketName'].OutputValue" --output text
    if ($BucketName -and $BucketName -ne "None") {
        Write-Host "Dang xoa goi tam s3://$BucketName/$LambdaS3Key..."
        aws s3 rm "s3://$BucketName/$LambdaS3Key" --region $Region
    }
}

Write-Host "`n=== 2. Kiem tra trang thai RDS Tuan 2 (attendance-payroll-db) ==="
aws rds describe-db-instances `
    --db-instance-identifier "attendance-payroll-db" `
    --region $Region `
    --query "DBInstances[0].{Identifier:DBInstanceIdentifier,Status:DBInstanceStatus}" `
    --output table
