# Script khoi tao Amazon RDS PostgreSQL (Tuan 2)
# Nguoi thuc hien: Truong Gia Kiet (24110032)
# Luu y: Phai chay setup-foundation.ps1 (Tuan 1) truoc de co VPC, DBSubnetGroup, RDSSecurityGroup va KMSKey

param(
    [string]$DbPassword = $env:RDS_MASTER_PASSWORD
)

$Region = "us-east-1"
$StackName = "attendance-payroll-week1-foundation"
$DbInstanceId = "attendance-payroll-db"
$DbName = "attendance_payroll"
$DbUser = "postgres"
$ProjectTag = "AttendancePayroll"
$OwnerTag = "24110069_24110032"

if (-not $DbPassword) {
    $DbPassword = Read-Host "Nhap mat khau master cho RDS PostgreSQL (toi thieu 8 ky tu)"
}
if ($DbPassword.Length -lt 8) {
    Write-Error "Mat khau phai co it nhat 8 ky tu."
    exit 1
}

if (-not (Get-Command aws -ErrorAction SilentlyContinue)) {
    $candidatePaths = @(
        "C:\Program Files\Amazon\AWSCLIV2",
        "$env:LOCALAPPDATA\Programs\Amazon\AWSCLIV2\Amazon\AWSCLIV2"
    )
    $foundPath = $candidatePaths | Where-Object { Test-Path (Join-Path $_ "aws.exe") } | Select-Object -First 1
    if ($foundPath) { $env:Path += ";$foundPath" }
}

Write-Host "=== 1. Lay thong tin ha tang nen tu CloudFormation Stack ==="
$outputs = aws cloudformation describe-stacks --stack-name $StackName --region $Region --query "Stacks[0].Outputs" --output json | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or -not $outputs) {
    Write-Error "Khong tim thay Stack $StackName. Hay chay setup-foundation.ps1 truoc."
    exit 1
}

$DbSubnetGroup = ($outputs | Where-Object { $_.OutputKey -eq "DBSubnetGroupName" }).OutputValue
$RdsSgId = ($outputs | Where-Object { $_.OutputKey -eq "RDSSecurityGroupId" }).OutputValue
$KmsKeyArn = ($outputs | Where-Object { $_.OutputKey -eq "KMSKeyArn" }).OutputValue

Write-Host "DBSubnetGroup: $DbSubnetGroup"
Write-Host "RDSSecurityGroupId: $RdsSgId"
Write-Host "KMSKeyArn: $KmsKeyArn"

Write-Host "`n=== 2. Khoi tao Amazon RDS PostgreSQL (db.t3.micro, EBS gp3 20GB, Private Subnet, KMS) ==="
aws rds create-db-instance `
    --db-instance-identifier $DbInstanceId `
    --db-instance-class db.t3.micro `
    --engine postgres `
    --master-username $DbUser `
    --master-user-password $DbPassword `
    --db-name $DbName `
    --allocated-storage 20 `
    --storage-type gp3 `
    --storage-encrypted `
    --kms-key-id $KmsKeyArn `
    --vpc-security-group-ids $RdsSgId `
    --db-subnet-group-name $DbSubnetGroup `
    --no-publicly-accessible `
    --backup-retention-period 1 `
    --region $Region `
    --tags "Key=Project,Value=$ProjectTag" "Key=Owner,Value=$OwnerTag" "Key=Name,Value=$DbInstanceId"

if ($LASTEXITCODE -ne 0) {
    Write-Error "Khoi tao RDS that bai."
    exit 1
}

Write-Host "`n=== 3. Cho RDS chuyen sang trang thai available (khoang 4-6 phut) ==="
aws rds wait db-instance-available --db-instance-identifier $DbInstanceId --region $Region

Write-Host "`n=== 4. Thong tin RDS Endpoint ==="
aws rds describe-db-instances `
    --db-instance-identifier $DbInstanceId `
    --region $Region `
    --query "DBInstances[0].{Identifier:DBInstanceIdentifier,Status:DBInstanceStatus,Endpoint:Endpoint.Address,Port:Endpoint.Port,Encrypted:StorageEncrypted}" `
    --output table
