# Docker Build and Run Script for ENGIE Powerplant API

param(
    [switch]$NoCache = $false
)

$buildArgs = ""
if ($NoCache) {
    $buildArgs = "--no-cache"
    Write-Host "Building Docker image without cache..."
} else {
    Write-Host "Building Docker image..."
}

docker build $buildArgs -t engie-powerplant-api:latest .

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Build failed. Ensure Docker Desktop is running."
    exit 1
}

Write-Host "[OK] Build successful`n"

docker stop engie-api-container 2>$null
docker rm engie-api-container 2>$null

Write-Host "Loading environment variables from .env file..."
$envArgs = @()

if (Test-Path .env) {
    Get-Content .env | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith("#")) {
            if ($line -match '^([^=]+)=(.*)$') {
                $key = $matches[1].Trim()
                $value = $matches[2].Trim()
                if ($key -and $value) {
                    $envArgs += "-e"
                    $envArgs += "${key}=${value}"
                }
            }
        }
    }
    Write-Host "[OK] Loaded environment variables from .env`n"
} else {
    Write-Host "[WARNING] .env file not found. Using default values.`n"
}

Write-Host "Starting container..."
docker run -d --name engie-api-container -p 8000:8000 $envArgs engie-powerplant-api:latest

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n[OK] Container started successfully!`n"
    Write-Host "API available at:"
    Write-Host "  http://localhost:8000/docs (Swagger UI)"
    Write-Host "  http://localhost:8000/redoc (ReDoc)"
    Write-Host "  http://localhost:8000 (API Base)`n"
    Write-Host "Commands:"
    Write-Host "  docker logs -f engie-api-container"
    Write-Host "  docker stop engie-api-container"
} else {
    Write-Host "[ERROR] Failed to start container"
    exit 1
}