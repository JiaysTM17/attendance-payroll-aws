# Script dong goi & deploy AWS Lambda xuat phieu luong PDF (Tuan 2)
# Nguoi thuc hien: Ta Thuy Phuong Vy (24110069)

$Region = "us-east-1"
$FunctionName = "attendance-payroll-pdf-generator"
$StackName = "attendance-payroll-week1-foundation"
$ProjectTag = "AttendancePayroll"
$OwnerTag = "24110069_24110032"

Push-Location $PSScriptRoot
try {
    $pkgDir = Join-Path $PSScriptRoot "package"
    $zipFile = Join-Path $PSScriptRoot "lambda_function.zip"
    Remove-Item $pkgDir, $zipFile -Recurse -Force -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force -Path $pkgDir | Out-Null

    python -m pip install -r requirements.txt -t $pkgDir --quiet
    Copy-Item "lambda_function.py" $pkgDir -Force
    Compress-Archive -Path "$pkgDir\*" -DestinationPath $zipFile -Force

    $roleArn = aws iam get-role --role-name LabRole --query "Role.Arn" --output text
    $outputs = aws cloudformation describe-stacks --stack-name $StackName --region $Region --query "Stacks[0].Outputs" --output json | ConvertFrom-Json
    $bucket = ($outputs | Where-Object { $_.OutputKey -eq "PaySlipBucketName" }).OutputValue
    $topic = ($outputs | Where-Object { $_.OutputKey -eq "SNSTopicArn" }).OutputValue
    $kms = ($outputs | Where-Object { $_.OutputKey -eq "KMSKeyArn" }).OutputValue

    $exists = aws lambda get-function --function-name $FunctionName --region $Region 2>$null
    if ($LASTEXITCODE -eq 0) {
        aws lambda update-function-code --function-name $FunctionName --zip-file "fileb://lambda_function.zip" --region $Region
    } else {
        aws lambda create-function `
            --function-name $FunctionName `
            --runtime python3.12 `
            --role $roleArn `
            --handler lambda_function.lambda_handler `
            --zip-file "fileb://lambda_function.zip" `
            --timeout 30 `
            --memory-size 256 `
            --environment "Variables={S3_PAYSLIP_BUCKET=$bucket,SNS_TOPIC_ARN=$topic,KMS_KEY_ARN=$kms}" `
            --tags "Project=$ProjectTag,Owner=$OwnerTag" `
            --region $Region
    }
    Remove-Item $pkgDir -Recurse -Force -ErrorAction SilentlyContinue
}
finally {
    Pop-Location
}
