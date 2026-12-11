$Region = "us-east-1"
$StackName = "attendance-payroll-week1-foundation"

if (-not (Get-Command aws -ErrorAction SilentlyContinue)) {
    $candidatePaths = @(
        "C:\Program Files\Amazon\AWSCLIV2",
        "$env:LOCALAPPDATA\Programs\Amazon\AWSCLIV2\Amazon\AWSCLIV2"
    )
    $foundPath = $candidatePaths | Where-Object { Test-Path (Join-Path $_ "aws.exe") } | Select-Object -First 1
    if ($foundPath) {
        $env:Path += ";$foundPath"
    } else {
        Write-Error "Khong tim thay AWS CLI v2 tren may."
        exit 1
    }
}

Write-Host "=== 1. Lay ten S3 Bucket tu Stack Outputs ==="
$BucketName = aws cloudformation describe-stacks `
    --stack-name $StackName `
    --region $Region `
    --query "Stacks[0].Outputs[?OutputKey=='PaySlipBucketName'].OutputValue" `
    --output text 2>$null

if ($BucketName -and $BucketName -ne "None") {
    Write-Host "Dang kiem tra va lam rong S3 Bucket (bao gom versions va delete markers): $BucketName"
    $rawJson = aws s3api list-object-versions --bucket $BucketName --region $Region --output json 2>$null
    if ($LASTEXITCODE -eq 0 -and $rawJson) {
        $versionsJson = $rawJson | ConvertFrom-Json
        if ($versionsJson.Versions) {
            foreach ($v in $versionsJson.Versions) {
                aws s3api delete-object --bucket $BucketName --key $v.Key --version-id $v.VersionId --region $Region | Out-Null
            }
        }
        if ($versionsJson.DeleteMarkers) {
            foreach ($d in $versionsJson.DeleteMarkers) {
                aws s3api delete-object --bucket $BucketName --key $d.Key --version-id $d.VersionId --region $Region | Out-Null
            }
        }
    }
}

Write-Host "`n=== 2. Xoa CloudFormation Stack ==="
aws cloudformation delete-stack --stack-name $StackName --region $Region
Write-Host "Dang cho Stack xoa xong..."
aws cloudformation wait stack-delete-complete --stack-name $StackName --region $Region

Write-Host "`n=== 3. Hoan tat don dep (Luu y: KMS Key se vao trang thai PendingDeletion toi thieu 7 ngay) ==="
Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"
