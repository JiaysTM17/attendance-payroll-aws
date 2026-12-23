# Kich ban kiem tra va trien khai CloudFormation Stack Tuan 3 (IaC)
# Nguoi thuc hien: Truong Gia Kiet (24110032)

param(
    [string]$Region = "us-east-1",
    [string]$FoundationStack = "attendance-payroll-week1-foundation",
    [string]$Week3Stack = "attendance-payroll-week3-iac",
    [string]$ResourceSuffix = "-iac",
    [string]$LambdaS3Key = "iac/payslip_lambda.zip",
    [string]$DbPassword = $env:RDS_MASTER_PASSWORD,
    [switch]$ValidateOnly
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

Push-Location $PSScriptRoot
try {
    $TemplatePath = Join-Path (Split-Path $PSScriptRoot -Parent) "iac\platform-monitoring-week3.yaml"
    if (-not (Test-Path $TemplatePath)) {
        throw "Khong tim thay template: $TemplatePath"
    }

    Write-Host "=== 1. Kiem tra cu phap CloudFormation template ==="
    aws cloudformation validate-template --template-body "file://$TemplatePath" --region $Region
    if ($LASTEXITCODE -ne 0) { throw "validate-template that bai." }

    if ($ValidateOnly) {
        Write-Host "ValidateOnly hoan tat thanh cong."
        return
    }

    Write-Host "`n=== 2. Doc Outputs tu Stack Tuan 1 ($FoundationStack) ==="
    $outputsJson = aws cloudformation describe-stacks --stack-name $FoundationStack --region $Region --query "Stacks[0].Outputs" --output json
    if ($LASTEXITCODE -ne 0 -or -not $outputsJson) {
        throw "Khong doc duoc Outputs cua stack $FoundationStack."
    }
    $outputs = $outputsJson | ConvertFrom-Json
    $DbSubnetGroup = ($outputs | Where-Object { $_.OutputKey -eq "DBSubnetGroupName" }).OutputValue
    $RdsSgId = ($outputs | Where-Object { $_.OutputKey -eq "RDSSecurityGroupId" }).OutputValue
    $KmsKeyArn = ($outputs | Where-Object { $_.OutputKey -eq "KMSKeyArn" }).OutputValue
    $BucketName = ($outputs | Where-Object { $_.OutputKey -eq "PaySlipBucketName" }).OutputValue
    $SnsTopicArn = ($outputs | Where-Object { $_.OutputKey -eq "SNSTopicArn" }).OutputValue

    if (-not $DbPassword) {
        $secPwd = Read-Host "Nhap mat khau master cho RDS test stack (toi thieu 8 ky tu)" -AsSecureString
        $bstr = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($secPwd)
        try { $DbPassword = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr) }
        finally { [System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
    }
    if ($DbPassword.Length -lt 8) {
        throw "Mat khau RDS phai co it nhat 8 ky tu."
    }

    Write-Host "`n=== 3. Dong goi va upload payslip_lambda.zip len S3 ($BucketName/$LambdaS3Key) ==="
    $RepoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
    $LambdaDir = Join-Path $RepoRoot "week_2\lambda"
    $ZipPath = Join-Path $LambdaDir "payslip_lambda.zip"
    $BuildScript = Join-Path $LambdaDir "build_package.ps1"

    if (-not (Test-Path $ZipPath) -and (Test-Path $BuildScript)) {
        & $BuildScript
    }
    if (-not (Test-Path $ZipPath)) {
        throw "Khong tim thay goi $ZipPath de upload len S3."
    }
    aws s3 cp $ZipPath "s3://$BucketName/$LambdaS3Key" --region $Region
    if ($LASTEXITCODE -ne 0) { throw "Upload payslip_lambda.zip len S3 that bai." }

    $EbInstanceId = aws elasticbeanstalk describe-environment-resources `
        --environment-name "attendance-payroll-env" `
        --region $Region `
        --query "EnvironmentResources.Instances[0].Id" `
        --output text
    if (-not $EbInstanceId -or $EbInstanceId -eq "None") {
        $EbInstanceId = "i-03d82959ae5b7d5df"
    }

    Write-Host "`n=== 4. Trien khai CloudFormation Stack Tuan 3 ($Week3Stack) ==="
    aws cloudformation deploy `
        --template-file $TemplatePath `
        --stack-name $Week3Stack `
        --region $Region `
        --parameter-overrides `
            "ProjectName=AttendancePayroll" `
            "OwnerName=24110069_24110032" `
            "ResourceSuffix=$ResourceSuffix" `
            "DBSubnetGroupName=$DbSubnetGroup" `
            "RDSSecurityGroupId=$RdsSgId" `
            "KMSKeyArn=$KmsKeyArn" `
            "DBPassword=$DbPassword" `
            "PaySlipBucketName=$BucketName" `
            "SNSTopicArn=$SnsTopicArn" `
            "LambdaS3Key=$LambdaS3Key" `
            "MonitoredEC2InstanceId=$EbInstanceId" `
        --tags "Project=AttendancePayroll" "Owner=24110069_24110032"

    if ($LASTEXITCODE -ne 0) { throw "Trien khai stack $Week3Stack that bai." }

    Write-Host "`n=== 5. Outputs cua Stack $Week3Stack ==="
    aws cloudformation describe-stacks --stack-name $Week3Stack --region $Region --query "Stacks[0].Outputs" --output table
}
finally {
    Pop-Location
}
