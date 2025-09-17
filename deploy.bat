@echo off
setlocal enabledelayedexpansion

REM BAI Funds Financial Dashboard Deployment Script for Windows

echo [INFO] Starting BAI Funds Financial Dashboard deployment...

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running. Please start Docker Desktop and try again.
    pause
    exit /b 1
)
echo [INFO] Docker is running

REM Check if Docker Compose is available
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not available. Please install Docker Compose and try again.
    pause
    exit /b 1
)
echo [INFO] Docker Compose is available

REM Parse command line arguments
set "command=%~1"
if "%command%"=="" set "command=deploy"

if "%command%"=="deploy" (
    echo [INFO] Starting deployment...
    docker-compose up -d --build
    
    echo [INFO] Waiting for services to be ready...
    timeout /t 10 /nobreak >nul
    
    echo [INFO] Service status:
    docker-compose ps
    
    echo.
    echo [INFO] Deployment completed successfully!
    echo [INFO] Frontend: http://localhost
    echo [INFO] Backend API: http://localhost:5000
    echo [INFO] Health Check: http://localhost:5000/api/health
    
) else if "%command%"=="stop" (
    echo [INFO] Stopping services...
    docker-compose down
    echo [INFO] Services stopped
    
) else if "%command%"=="restart" (
    echo [INFO] Restarting services...
    docker-compose restart
    echo [INFO] Services restarted
    
) else if "%command%"=="status" (
    echo [INFO] Service status:
    docker-compose ps
    echo.
    echo [INFO] Container logs (last 20 lines):
    docker-compose logs --tail=20
    
) else if "%command%"=="logs" (
    echo [INFO] Showing logs (press Ctrl+C to exit):
    docker-compose logs -f
    
) else if "%command%"=="cleanup" (
    echo [WARNING] This will remove all containers, images, and volumes. Are you sure? (y/N)
    set /p response=
    if /i "!response!"=="y" (
        echo [INFO] Cleaning up...
        docker-compose down -v --rmi all
        docker system prune -f
        echo [INFO] Cleanup completed
    ) else (
        echo [INFO] Cleanup cancelled
    )
    
) else if "%command%"=="help" (
    echo BAI Funds Financial Dashboard Deployment Script for Windows
    echo.
    echo Usage: %0 [COMMAND]
    echo.
    echo Commands:
    echo   deploy    - Deploy the application (default)
    echo   stop      - Stop all services
    echo   restart   - Restart all services
    echo   status    - Show service status
    echo   logs      - Show service logs
    echo   cleanup   - Remove all containers, images, and volumes
    echo   help      - Show this help message
    echo.
    echo Examples:
    echo   %0 deploy    # Deploy the application
    echo   %0 status    # Check service status
    echo   %0 logs      # View logs
    
) else (
    echo [ERROR] Unknown command: %command%
    echo [INFO] Use '%0 help' for usage information
    pause
    exit /b 1
)

echo.
pause
