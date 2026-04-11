#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# start.sh
# Pulls latest code and starts all services via Docker Compose.
# Run from the DocAssistant repo root on EC2.
#
# Usage:
#   cd ~/DocAssistant
#   bash deploy/start.sh
# ---------------------------------------------------------------------------
set -euo pipefail

echo "==> Pulling latest code..."
git pull origin main

echo "==> Building and starting services..."
docker compose pull --quiet
docker compose up -d --build

echo "==> Waiting for services to be healthy..."
sleep 10

echo "==> Service status:"
docker compose ps

PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "<your-ip>")

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  All services started!"
echo ""
echo "  FastAPI : http://$PUBLIC_IP:8000/health"
echo "  API docs: http://$PUBLIC_IP:8000/docs"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
