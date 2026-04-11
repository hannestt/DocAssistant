# EC2 Deployment Runbook

Step-by-step guide for setting up DocAssistant on a fresh EC2 instance
or recovering after a stop/start.

---

## A. Fresh EC2 Setup (run once)

### 1. Provision EC2 (from your Mac)
```bash
cd DocAssistant
chmod +x deploy/provision_ec2.sh
./deploy/provision_ec2.sh
# Note the Public IP printed at the end
```

### 2. Install Docker (on EC2)
```bash
ssh -i ~/.ssh/docassistant-key.pem ec2-user@<PUBLIC_IP>
bash <(curl -s https://raw.githubusercontent.com/hannestt/DocAssistant/practice/day-14/deploy/setup_ec2.sh)
exit
ssh -i ~/.ssh/docassistant-key.pem ec2-user@<PUBLIC_IP>   # re-login for docker group
```

### 3. Clone the repo and configure secrets
```bash
git clone https://github.com/hannestt/DocAssistant.git
cd DocAssistant
git checkout practice/day-14
cp .env.example .env
nano .env
```

Fill in:
```
OPENAI_API_KEY=sk-proj-...
E2B_API_KEY=e2b_...
POSTGRES_PASSWORD=choose-a-strong-password
NEO4J_PASSWORD=choose-a-strong-password
ALLOWED_ORIGIN=https://practice-day-14.d162hll3pblm3q.amplifyapp.com
```

### 4. Start all services
```bash
docker compose up -d
```

### 5. Install nginx + SSL
```bash
sudo dnf install -y nginx certbot python3-certbot-nginx
sudo systemctl enable nginx
sudo systemctl start nginx

sudo tee /etc/nginx/conf.d/docassistant.conf << 'EOF'
server {
    server_name api.bethlehemdatasolutions.com;
    client_max_body_size 50M;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
        proxy_pass_header Access-Control-Allow-Origin;
        proxy_pass_header Access-Control-Allow-Methods;
        proxy_pass_header Access-Control-Allow-Headers;
        proxy_pass_header Access-Control-Max-Age;
    }

    listen 80;
}
EOF

sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d api.bethlehemdatasolutions.com \
  --non-interactive --agree-tos -m hannesbeth13@gmail.com
```

---

## B. After EC2 Stop/Start (IP changes every time)

### 1. Get the new public IP
From AWS Console → EC2 → Instances, or:
```bash
aws ec2 describe-instances \
  --filters "Name=tag:Name,Values=docassistant-server" \
  --query "Reservations[0].Instances[0].PublicIpAddress" \
  --output text --region us-east-1
```

### 2. Update Route 53 DNS (from your Mac)
```bash
aws route53 change-resource-record-sets \
  --hosted-zone-id Z102619227ILS0QMKTDMH \
  --change-batch '{
    "Changes": [{
      "Action": "UPSERT",
      "ResourceRecordSet": {
        "Name": "api.bethlehemdatasolutions.com",
        "Type": "A",
        "TTL": 60,
        "ResourceRecords": [{"Value": "<NEW_IP>"}]
      }
    }]
  }'
```

### 3. SSH in and update .env
```bash
ssh -i ~/.ssh/docassistant-key.pem ec2-user@<NEW_IP>
cd ~/DocAssistant
sed -i 's|ALLOWED_ORIGIN=.*|ALLOWED_ORIGIN=https://practice-day-14.d162hll3pblm3q.amplifyapp.com|' .env
grep ALLOWED_ORIGIN .env   # verify
```

### 4. Start services (they stop when EC2 stops)
```bash
docker compose up -d
```

### 5. Verify nginx is running
```bash
sudo systemctl status nginx
# If not running:
sudo systemctl start nginx
```

### 6. Verify everything is working (from your Mac)
```bash
curl -s https://api.bethlehemdatasolutions.com/health
# Expected: {"status":"ok"}
```

---

## C. Deploy code changes

### On your Mac — push changes
```bash
git add .
git commit -m "your message"
git push
```

### On EC2 — pull and rebuild
```bash
ssh -i ~/.ssh/docassistant-key.pem ec2-user@<PUBLIC_IP>
cd ~/DocAssistant
git pull
docker compose up -d --no-deps --build backend
```

### If disk is full
```bash
docker system prune -af
docker volume prune -f
docker compose up -d --no-deps --build backend
```

---

## D. Key URLs and IDs

| Resource | Value |
|----------|-------|
| Amplify app ID | d162hll3pblm3q |
| Amplify URL | https://practice-day-14.d162hll3pblm3q.amplifyapp.com |
| API domain | https://api.bethlehemdatasolutions.com |
| Route 53 zone ID | Z102619227ILS0QMKTDMH |
| EC2 key file | ~/.ssh/docassistant-key.pem |
| EC2 instance ID | i-0c521efa93ce9c317 |

---

## E. Amplify — trigger manual redeploy (from your Mac)
```bash
aws amplify start-job \
  --app-id d162hll3pblm3q \
  --branch-name "practice/day-14" \
  --job-type RELEASE \
  --region us-east-1
```

## F. Amplify — update environment variables (from your Mac)
```bash
aws amplify update-app \
  --app-id d162hll3pblm3q \
  --region us-east-1 \
  --environment-variables \
    "NEXT_PUBLIC_API_URL=https://api.bethlehemdatasolutions.com,\
AUTH_SECRET=ak3ofcCxwKA+yhqjBNqsZVdZaWmcGiuMPCMiN8BGwwk=,\
NEXTAUTH_SECRET=ak3ofcCxwKA+yhqjBNqsZVdZaWmcGiuMPCMiN8BGwwk=,\
AUTH_URL=https://practice-day-14.d162hll3pblm3q.amplifyapp.com,\
NEXTAUTH_URL=https://practice-day-14.d162hll3pblm3q.amplifyapp.com"
```
