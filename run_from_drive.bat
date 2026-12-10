@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
if not exist reports mkdir reports

set IMAGE_NAME=agentops-cloud:latest

docker image inspect %IMAGE_NAME% >nul 2>&1
if errorlevel 1 (
  if exist "..\agentops-cloud-image.tar.gz" (
    echo Importing Docker image from Google Drive ^(../agentops-cloud-image.tar.gz^)...
    docker load -i "..\agentops-cloud-image.tar.gz"
  ) else if exist ".\agentops-cloud-image.tar.gz" (
    echo Importing Docker image from .\agentops-cloud-image.tar.gz...
    docker load -i ".\agentops-cloud-image.tar.gz"
  ) else (
    echo Building Docker image from Dockerfile...
    docker build -t %IMAGE_NAME% .
  )
)

docker rm -f agentops-cloud >nul 2>&1
docker run -d --name agentops-cloud -p 8000:8000 -v "%CD%\reports:/app/reports" --restart unless-stopped %IMAGE_NAME%

echo AgentOps Cloud container is running at http://localhost:8000
start "" "http://localhost:8000"
endlocal
