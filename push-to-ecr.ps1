# AWS ECR Push Script for ENGIE Powerplant API

param(
    [string]$ImageTag = "latest"
)

$secretsFile = Join-Path $PSScriptRoot "aws-secrets.ps1"
if (-not (Test-Path $secretsFile)) {
    Write-Host "[ERROR] Secrets file not found: $secretsFile" 
    exit 1
}

. $secretsFile

if (-not $AWS_ACCESS_KEY_ID -or -not $AWS_SECRET_ACCESS_KEY) {
    Write-Host "[ERROR] AWS credentials not found in secrets file"
    exit 1
}

$ECR_BASE_URI = $ECR_REPOSITORY_URI -replace '/.*$', ''

Write-Host "AWS ECR Push Script`n"

if (-not (Get-Command aws -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] AWS CLI not found. Install from: https://aws.amazon.com/cli/"
    exit 1
}
Write-Host "[OK] AWS CLI found"

docker ps | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Docker is not running. Start Docker Desktop."
    exit 1
}
Write-Host "[OK] Docker is running`n"

$env:AWS_ACCESS_KEY_ID = $AWS_ACCESS_KEY_ID
$env:AWS_SECRET_ACCESS_KEY = $AWS_SECRET_ACCESS_KEY
$env:AWS_DEFAULT_REGION = $AWS_REGION

Write-Host "ECR: $ECR_REPOSITORY_URI"
Write-Host "Tag: $ImageTag`n"

$loginPassword = aws ecr get-login-password --region $AWS_REGION 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to get ECR login: $loginPassword"
    exit 1
}

$loginPassword | docker login --username AWS --password-stdin $ECR_BASE_URI | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to authenticate with ECR"
    exit 1
}
Write-Host "[OK] Authenticated with ECR`n"

Write-Host "Building Docker image..."
$localTag = "engie-powerplant-api:${ImageTag}"
docker build -t $localTag .
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Build failed"
    exit 1
}
Write-Host "[OK] Build successful`n"

$ecrImageTag = "${ECR_REPOSITORY_URI}:${ImageTag}"
Write-Host "Tagging image..."
docker tag $localTag $ecrImageTag
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Tag failed"
    exit 1
}

Write-Host "Pushing to ECR...`n"
docker push $ecrImageTag
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Push failed"
    exit 1
}

Write-Host "`n[OK] Push complete!"
Write-Host "Image: $ecrImageTag"