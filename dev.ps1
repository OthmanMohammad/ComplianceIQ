# ComplianceIQ - Windows Development Script
param(
    [string]$Command = "help"
)

function Show-Help {
    Write-Host "ComplianceIQ Development Commands" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "setup" -ForegroundColor Green -NoNewline
    Write-Host "    Initial project setup (run once)"
    Write-Host "dev" -ForegroundColor Green -NoNewline
    Write-Host "      Start all development services"
    Write-Host "stop" -ForegroundColor Green -NoNewline
    Write-Host "     Stop all services"
    Write-Host "db" -ForegroundColor Green -NoNewline
    Write-Host "       Start databases only"
    Write-Host "status" -ForegroundColor Green -NoNewline
    Write-Host "   Check service status"
    Write-Host "clean" -ForegroundColor Green -NoNewline
    Write-Host "    Clean up containers"
    Write-Host ""
    Write-Host "Usage: .\dev.ps1 <command>" -ForegroundColor Cyan
}

function Start-Setup {
    Write-Host "Setting up ComplianceIQ development environment..." -ForegroundColor Yellow
    
    # Check Docker
    Write-Host "Checking Docker..." -ForegroundColor Green
    $dockerCheck = Get-Command docker -ErrorAction SilentlyContinue
    if (-not $dockerCheck) {
        Write-Host "❌ Docker not found. Please install Docker Desktop" -ForegroundColor Red
        return
    }
    Write-Host "✓ Docker found" -ForegroundColor Green

    # Check Python
    Write-Host "Checking Python..." -ForegroundColor Green
    $pythonCheck = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonCheck) {
        Write-Host "❌ Python not found" -ForegroundColor Red
        return
    }
    $pythonVersion = python --version
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green

    # Check Node.js
    Write-Host "Checking Node.js..." -ForegroundColor Green
    $nodeCheck = Get-Command node -ErrorAction SilentlyContinue
    if (-not $nodeCheck) {
        Write-Host "❌ Node.js not found" -ForegroundColor Red
        return
    }
    $nodeVersion = node --version
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green

    # Start databases
    Write-Host "Starting databases..." -ForegroundColor Green
    docker-compose up -d

    Write-Host "🎉 Setup complete! Run '.\dev.ps1 dev' to start development" -ForegroundColor Green
}

function Start-Dev {
    Write-Host "Starting ComplianceIQ development environment..." -ForegroundColor Yellow
    
    # Start databases
    Write-Host "Starting databases..." -ForegroundColor Green
    docker-compose up -d
    
    Write-Host "🚀 Development environment running:" -ForegroundColor Green
    Write-Host "  - PostgreSQL: localhost:5432"
    Write-Host "  - MongoDB: localhost:27017"
    Write-Host "  - Redis: localhost:6379"
    Write-Host "  - Qdrant: http://localhost:6333/dashboard"
    Write-Host "  - Neo4j: http://localhost:7474"
    Write-Host "  - MinIO: http://localhost:9001"
    Write-Host ""
    Write-Host "Run '.\dev.ps1 stop' to stop all services" -ForegroundColor Yellow
}

function Stop-Services {
    Write-Host "Stopping all services..." -ForegroundColor Yellow
    docker-compose down
    Write-Host "✓ All services stopped" -ForegroundColor Green
}

function Start-Databases {
    Write-Host "Starting databases..." -ForegroundColor Green
    docker-compose up -d
    Write-Host "✓ Databases started" -ForegroundColor Green
}

function Show-Status {
    Write-Host "Service Status:" -ForegroundColor Yellow
    docker-compose ps
}

function Clean-Environment {
    Write-Host "Cleaning up environment..." -ForegroundColor Yellow
    docker-compose down -v
    Write-Host "✓ Cleanup complete" -ForegroundColor Green
}

# Command router
switch ($Command.ToLower()) {
    "help" { Show-Help }
    "setup" { Start-Setup }
    "dev" { Start-Dev }
    "stop" { Stop-Services }
    "db" { Start-Databases }
    "status" { Show-Status }
    "clean" { Clean-Environment }
    default { 
        Write-Host "Unknown command: $Command" -ForegroundColor Red
        Show-Help 
    }
}