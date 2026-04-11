#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# setup_ec2.sh
# Runs once on a fresh Amazon Linux 2023 EC2 instance.
# Installs Docker, Docker Compose, and Git.
#
# Usage (from your Mac after SSH-ing in):
#   bash <(curl -s https://raw.githubusercontent.com/hannestt/DocAssistant/main/deploy/setup_ec2.sh)
# ---------------------------------------------------------------------------
set -euo pipefail

echo "==> Updating system packages..."
sudo dnf update -y

echo "==> Installing Docker..."
sudo dnf install -y docker git
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker ec2-user

echo "==> Installing Docker Compose plugin..."
COMPOSE_VERSION="2.27.0"
sudo mkdir -p /usr/local/lib/docker/cli-plugins
sudo curl -SL \
  "https://github.com/docker/compose/releases/download/v${COMPOSE_VERSION}/docker-compose-linux-x86_64" \
  -o /usr/local/lib/docker/cli-plugins/docker-compose
sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose

echo "==> Verifying installs..."
docker --version
docker compose version
git --version

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Setup complete!"
echo ""
echo "  IMPORTANT: Log out and back in for Docker group"
echo "  permissions to take effect:"
echo ""
echo "    exit"
echo "    ssh -i ~/.ssh/docassistant-key.pem ec2-user@<IP>"
echo ""
echo "  Then clone the repo and start services:"
echo "    git clone https://github.com/hannestt/DocAssistant.git"
echo "    cd DocAssistant"
echo "    cp .env.example .env   # fill in your secrets"
echo "    bash deploy/start.sh"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
