#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
mkdir -p reports

IMAGE_NAME="agentops-cloud:latest"

if ! docker image inspect "$IMAGE_NAME" >/dev/null 2>&1; then
  if [ -f "../agentops-cloud-image.tar.gz" ]; then
    echo "Importing Docker image from Google Drive (../agentops-cloud-image.tar.gz)..."
    docker load -i "../agentops-cloud-image.tar.gz"
  elif [ -f "./agentops-cloud-image.tar.gz" ]; then
    echo "Importing Docker image from ./agentops-cloud-image.tar.gz..."
    docker load -i "./agentops-cloud-image.tar.gz"
  else
    echo "Building Docker image from Dockerfile..."
    docker build -t "$IMAGE_NAME" .
  fi
fi

docker rm -f agentops-cloud >/dev/null 2>&1 || true
docker run -d \
  --name agentops-cloud \
  -p 8000:8000 \
  -v "$(pwd)/reports:/app/reports" \
  --restart unless-stopped \
  "$IMAGE_NAME"

echo "AgentOps Cloud container is running at http://localhost:8000"
if command -v open >/dev/null 2>&1; then
  open "http://localhost:8000" >/dev/null 2>&1 || true
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "http://localhost:8000" >/dev/null 2>&1 || true
fi
