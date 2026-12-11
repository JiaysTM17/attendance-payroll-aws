# Week 1 Foundation Setup Script (AWS Learner Lab)
# Region allowed: us-east-1 or us-west-2
# Note: Do NOT create new IAM users or roles; always use existing LabRole / LabInstanceProfile.

$Region = "us-east-1"
$StackName = "attendance-payroll-week1-foundation"
$ProjectTag = "AttendancePayroll"
$OwnerTag = "24110069_24110032"
$TemplateFile = "foundation-week1.yaml"

# Ensure AWS CLI is available in PATH or install folders
if (-not (Get-Command aws -ErrorAction SilentlyContinue)) {
    $candidatePaths = @(
        "C:\Program Files\Amazon\AWSCLIV2",
        "$env:LOCALAPPDATA\Programs\Amazon\AWSCLIV2\Amazon\AWSCLIV2"
    )
    $foundPath = $candidatePaths | Where-Object { Test-Path (Join-Path $_ "aws.exe") } | Select-Object -First 1
    if ($foundPath) {
        $env:Path += ";$foundPath"
    } else {
        Write-Host "================================================================"
        Write-Host "LOI: May tinh chua cai dat AWS CLI v2!"
        Write-Host "Vui long cai dat AWS CLI v2 bang mot trong hai cach sau:"
        Write-Host "  Cach 1 (PowerShell): winget install Amazon.AWSCLI"
        Write-Host "  Cach 2 (Bo cai MSI): https://awscli.amazonaws.com/AWSCLIV2.msi"
        Write-Host "Sau khi cai xong, hay DONG PowerShell va MO LAI cua so moi roi chay lai script."
        Write-Host "================================================================"
        exit 1
    }
}

# Move to script directory so relative path avoids Windows Unicode/space path issues in AWS CLI
Push-Location $PSScriptRoot
try {
    Write-Host "=== Timestamp ==="
    Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"

    Write-Host "`n=== 1. Checking AWS Identity & Account ID ==="
    aws sts get-caller-identity --region $Region
    if ($LASTEXITCODE -ne 0) {
        Write-Error "AWS CLI is not configured. Please paste AWS Learner Lab credentials into ~\.aws\credentials first."
        exit 1
    }

    Write-Host "`n=== 2. Verifying Existing LabRole & LabInstanceProfile ==="
    aws iam get-role --role-name LabRole --query "Role.{RoleName:RoleName,Arn:Arn}" --output table
    aws iam get-instance-profile --instance-profile-name LabInstanceProfile --query "InstanceProfile.{Name:InstanceProfileName,Arn:Arn}" --output table

    Write-Host "`n=== 3. Validating CloudFormation Template ==="
    aws cloudformation validate-template --template-body "file://$TemplateFile" --region $Region
    if ($LASTEXITCODE -ne 0) {
        Write-Error "CloudFormation template validation failed."
        exit 1
    }

    Write-Host "`n=== 4. Deploying Week 1 Foundation Stack ==="
    aws cloudformation deploy `
        --template-file $TemplateFile `
        --stack-name $StackName `
        --region $Region `
        --parameter-overrides ProjectName=$ProjectTag OwnerName=$OwnerTag `
        --tags Project=$ProjectTag Owner=$OwnerTag
    if ($LASTEXITCODE -ne 0) {
        Write-Error "CloudFormation deployment failed."
        exit 1
    }

    Write-Host "`n=== 5. Displaying Stack Outputs ==="
    aws cloudformation describe-stacks `
        --stack-name $StackName `
        --region $Region `
        --query "Stacks[0].Outputs" `
        --output table

    Write-Host "`n=== 6. Verifying Tagged Resources ==="
    aws resourcegroupstaggingapi get-resources `
        --tag-filters "Key=Project,Values=$ProjectTag" `
        --region $Region `
        --query "ResourceTagMappingList[].ResourceARN" `
        --output table

    Write-Host "`n=== Completed Timestamp ==="
    Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"
}
finally {
    Pop-Location
}
