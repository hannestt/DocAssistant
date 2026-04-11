#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# provision_ec2.sh
# Provisions a fresh EC2 instance for DocAssistant.
# Run once from your local machine.
#
# Usage:
#   chmod +x deploy/provision_ec2.sh
#   ./deploy/provision_ec2.sh
# ---------------------------------------------------------------------------
set -euo pipefail

# ── Config ──────────────────────────────────────────────────────────────────
REGION="us-east-1"
INSTANCE_TYPE="t3.medium"
KEY_NAME="docassistant-key"
KEY_FILE="$HOME/.ssh/${KEY_NAME}.pem"
SG_NAME="docassistant-sg"
INSTANCE_NAME="docassistant-server"

echo "==> Fetching latest Amazon Linux 2023 AMI..."
AMI_ID=$(aws ec2 describe-images \
  --region "$REGION" \
  --owners amazon \
  --filters \
    "Name=name,Values=al2023-ami-2023*-kernel-*-x86_64" \
    "Name=state,Values=available" \
  --query "sort_by(Images, &CreationDate)[-1].ImageId" \
  --output text)
echo "    AMI: $AMI_ID"

# ── Key pair ────────────────────────────────────────────────────────────────
if aws ec2 describe-key-pairs --key-names "$KEY_NAME" --region "$REGION" \
     --query "KeyPairs[0].KeyName" --output text 2>/dev/null | grep -q "$KEY_NAME"; then
  echo "==> Key pair '$KEY_NAME' already exists, skipping."
else
  echo "==> Creating key pair '$KEY_NAME'..."
  aws ec2 create-key-pair \
    --key-name "$KEY_NAME" \
    --region "$REGION" \
    --query "KeyMaterial" \
    --output text > "$KEY_FILE"
  chmod 400 "$KEY_FILE"
  echo "    Saved to $KEY_FILE"
fi

# ── Security group ──────────────────────────────────────────────────────────
EXISTING_SG=$(aws ec2 describe-security-groups \
  --filters "Name=group-name,Values=$SG_NAME" \
  --region "$REGION" \
  --query "SecurityGroups[0].GroupId" \
  --output text 2>/dev/null || echo "None")

if [ "$EXISTING_SG" != "None" ] && [ -n "$EXISTING_SG" ]; then
  SG_ID="$EXISTING_SG"
  echo "==> Security group '$SG_NAME' already exists: $SG_ID"
else
  echo "==> Creating security group '$SG_NAME'..."
  SG_ID=$(aws ec2 create-security-group \
    --group-name "$SG_NAME" \
    --description "DocAssistant server security group" \
    --region "$REGION" \
    --query "GroupId" \
    --output text)
  echo "    SG ID: $SG_ID"

  echo "==> Adding inbound rules..."
  aws ec2 authorize-security-group-ingress \
    --group-id "$SG_ID" --region "$REGION" \
    --ip-permissions \
      "IpProtocol=tcp,FromPort=22,ToPort=22,IpRanges=[{CidrIp=0.0.0.0/0,Description=SSH}]" \
      "IpProtocol=tcp,FromPort=80,ToPort=80,IpRanges=[{CidrIp=0.0.0.0/0,Description=HTTP}]" \
      "IpProtocol=tcp,FromPort=443,ToPort=443,IpRanges=[{CidrIp=0.0.0.0/0,Description=HTTPS}]" \
      "IpProtocol=tcp,FromPort=8000,ToPort=8000,IpRanges=[{CidrIp=0.0.0.0/0,Description=FastAPI}]" \
    --output text > /dev/null
  echo "    Ports 22, 80, 443, 8000 open."
fi

# ── Launch instance ─────────────────────────────────────────────────────────
echo "==> Launching EC2 instance ($INSTANCE_TYPE)..."
INSTANCE_ID=$(aws ec2 run-instances \
  --image-id "$AMI_ID" \
  --instance-type "$INSTANCE_TYPE" \
  --key-name "$KEY_NAME" \
  --security-group-ids "$SG_ID" \
  --region "$REGION" \
  --block-device-mappings \
    "DeviceName=/dev/xvda,Ebs={VolumeSize=30,VolumeType=gp3,DeleteOnTermination=true}" \
  --tag-specifications \
    "ResourceType=instance,Tags=[{Key=Name,Value=$INSTANCE_NAME}]" \
  --query "Instances[0].InstanceId" \
  --output text)
echo "    Instance ID: $INSTANCE_ID"

# ── Wait for running ─────────────────────────────────────────────────────────
echo "==> Waiting for instance to be running (this takes ~1 minute)..."
aws ec2 wait instance-running \
  --instance-ids "$INSTANCE_ID" \
  --region "$REGION"

# ── Get public IP ────────────────────────────────────────────────────────────
PUBLIC_IP=$(aws ec2 describe-instances \
  --instance-ids "$INSTANCE_ID" \
  --region "$REGION" \
  --query "Reservations[0].Instances[0].PublicIpAddress" \
  --output text)

# ── Save state file ──────────────────────────────────────────────────────────
cat > deploy/.ec2_state << EOF
INSTANCE_ID=$INSTANCE_ID
PUBLIC_IP=$PUBLIC_IP
KEY_FILE=$KEY_FILE
REGION=$REGION
EOF

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  EC2 instance ready!"
echo ""
echo "  Instance ID : $INSTANCE_ID"
echo "  Public IP   : $PUBLIC_IP"
echo "  SSH key     : $KEY_FILE"
echo ""
echo "  Next step — SSH in and run setup:"
echo ""
echo "  ssh -i $KEY_FILE ec2-user@$PUBLIC_IP"
echo "  bash <(curl -s https://raw.githubusercontent.com/hannestt/DocAssistant/main/deploy/setup_ec2.sh)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
