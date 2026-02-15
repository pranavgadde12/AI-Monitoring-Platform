# Deployment Guide

## Table of Contents
1. [Docker Compose (Local)](#docker-compose-local)
2. [Azure Deployment](#azure-deployment)
3. [GCP Deployment](#gcp-deployment)
4. [AWS Deployment](#aws-deployment)
5. [Production Checklist](#production-checklist)

---

## Docker Compose (Local)

The easiest way to get started locally.

### Prerequisites
- Docker Desktop installed
- CLAUDE_API_KEY from Anthropic

### Setup

1. **Clone repository**
```bash
git clone <repo-url>
cd project
```

2. **Configure environment**
```bash
cp backend/.env.example backend/.env
# Edit backend/.env and add CLAUDE_API_KEY
```

3. **Start services**
```bash
docker-compose up --build
```

4. **Access application**
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Troubleshooting

**Port already in use:**
```bash
# Change ports in docker-compose.yml
# Or kill existing processes:
lsof -i :8000  # Find process on port 8000
kill -9 <PID>
```

**Database connection errors:**
```bash
# Restart database service
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

---

## Azure Deployment

### Prerequisites
- Azure subscription
- Azure CLI installed
- Container registry (ACR)

### Step 1: Create Container Registry

```bash
az group create --name myResourceGroup --location eastus

az acr create --resource-group myResourceGroup \
  --name mycontainerregistry \
  --sku Basic
```

### Step 2: Build and Push Images

```bash
# Login to ACR
az acr login --name mycontainerregistry

# Tag images
docker tag ai-ops-copilot-backend mycontainerregistry.azurecr.io/backend:latest
docker tag ai-ops-copilot-frontend mycontainerregistry.azurecr.io/frontend:latest

# Push images
docker push mycontainerregistry.azurecr.io/backend:latest
docker push mycontainerregistry.azurecr.io/frontend:latest
```

### Step 3: Create Database

```bash
az postgres server create \
  --resource-group myResourceGroup \
  --name mypostgresserver \
  --location eastus \
  --admin-user adminuser \
  --admin-password <password>

az postgres server firewall-rule create \
  --resource-group myResourceGroup \
  --server mypostgresserver \
  --name MyFirewallRule \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 255.255.255.255
```

### Step 4: Create Redis Cache

```bash
az redis create \
  --resource-group myResourceGroup \
  --name myredis \
  --location eastus \
  --sku basic \
  --vm-size c0
```

### Step 5: Deploy Backend (App Service)

```bash
# Create App Service Plan
az appservice plan create \
  --name myappplan \
  --resource-group myResourceGroup \
  --sku B2 --is-linux

# Create App Service
az webapp create \
  --resource-group myResourceGroup \
  --plan myappplan \
  --name myaiops-backend \
  --deployment-container-image-name mycontainerregistry.azurecr.io/backend:latest

# Configure environment variables
az webapp config appsettings set \
  --resource-group myResourceGroup \
  --name myaiops-backend \
  --settings \
  DATABASE_URL="postgresql://user:pass@host/db" \
  REDIS_URL="redis://user:pass@host:6379/0" \
  CLAUDE_API_KEY="sk-ant-xxxx" \
  DEBUG="False"
```

### Step 6: Deploy Frontend (Static Web App or App Service)

```bash
# Option A: Static Web App (recommended for Next.js)
az staticwebapp create \
  --name myaiops-frontend \
  --resource-group myResourceGroup \
  --source https://github.com/yourrepo \
  --location "East US" \
  --branch main \
  --app-location "frontend" \
  --output-location "out"

# Option B: App Service
az webapp create \
  --resource-group myResourceGroup \
  --plan myappplan \
  --name myaiops-frontend \
  --deployment-container-image-name mycontainerregistry.azurecr.io/frontend:latest
```

### Step 7: Configure CORS and DNS

```bash
# Update CORS in backend
az webapp cors add \
  --resource-group myResourceGroup \
  --name myaiops-backend \
  --allowed-origins "https://myaiops-frontend.azurewebsites.net"

# Configure custom domain (optional)
az appservice domain create \
  --resource-group myResourceGroup \
  --name yourdomain.com
```

---

## GCP Deployment

### Prerequisites
- GCP project
- gcloud CLI installed
- Artifact Registry enabled

### Step 1: Create Project and Enable APIs

```bash
gcloud projects create ai-ops-copilot
gcloud config set project ai-ops-copilot

gcloud services enable \
  compute.googleapis.com \
  run.googleapis.com \
  sql-component.googleapis.com \
  container.googleapis.com
```

### Step 2: Setup Cloud SQL

```bash
# Create PostgreSQL instance
gcloud sql instances create ai-ops-db \
  --database-version=POSTGRES_15 \
  --tier=db-g1-small \
  --region=us-central1

# Create database
gcloud sql databases create ai_ops_copilot \
  --instance=ai-ops-db

# Create user
gcloud sql users create copilot \
  --instance=ai-ops-db \
  --password=<password>
```

### Step 3: Setup Memorystore Cache

```bash
gcloud redis instances create ai-ops-cache \
  --size=2 \
  --region=us-central1
```

### Step 4: Build and Push Images

```bash
# Configure Docker with GCP
gcloud auth configure-docker us-central1-docker.pkg.dev

# Tag images
docker tag ai-ops-copilot-backend us-central1-docker.pkg.dev/ai-ops-copilot/app/backend:latest
docker tag ai-ops-copilot-frontend us-central1-docker.pkg.dev/ai-ops-copilot/app/frontend:latest

# Push images
docker push us-central1-docker.pkg.dev/ai-ops-copilot/app/backend:latest
docker push us-central1-docker.pkg.dev/ai-ops-copilot/app/frontend:latest
```

### Step 5: Deploy Backend to Cloud Run

```bash
gcloud run deploy ai-ops-backend \
  --image us-central1-docker.pkg.dev/ai-ops-copilot/app/backend:latest \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars DATABASE_URL="postgresql://copilot:password@10.0.0.3:5432/ai_ops_copilot" \
  --set-env-vars REDIS_URL="redis://10.0.0.2:6379/0" \
  --set-env-vars CLAUDE_API_KEY="sk-ant-xxxx" \
  --memory 1GB \
  --timeout 3600
```

### Step 6: Deploy Frontend to Cloud Run or Cloud Storage + CDN

```bash
# Option A: Cloud Run
gcloud run deploy ai-ops-frontend \
  --image us-central1-docker.pkg.dev/ai-ops-copilot/app/frontend:latest \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars NEXT_PUBLIC_API_URL="https://ai-ops-backend-xxx.run.app"

# Option B: Cloud Storage + CDN (static export)
npm run export  # Generate static files
gsutil -m cp -r out/* gs://ai-ops-frontend/
gcloud compute backend-buckets create ai-ops-backend-bucket \
  --gcs-bucket-name ai-ops-frontend \
  --enable-cdn
```

---

## AWS Deployment

### Prerequisites
- AWS account
- AWS CLI configured
- ECR repository created

### Step 1: Create ECR Repositories

```bash
aws ecr create-repository --repository-name ai-ops-backend --region us-east-1
aws ecr create-repository --repository-name ai-ops-frontend --region us-east-1
```

### Step 2: Push Images to ECR

```bash
# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

# Tag and push
docker tag ai-ops-copilot-backend 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-ops-backend:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-ops-backend:latest

docker tag ai-ops-copilot-frontend 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-ops-frontend:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-ops-frontend:latest
```

### Step 3: Create RDS Database

```bash
aws rds create-db-instance \
  --db-instance-identifier ai-ops-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username admin \
  --master-user-password <password> \
  --allocated-storage 20
```

### Step 4: Create ElastiCache

```bash
aws elasticache create-cache-cluster \
  --cache-cluster-id ai-ops-cache \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1
```

### Step 5: Deploy to ECS

```bash
# Create ECS cluster
aws ecs create-cluster --cluster-name ai-ops

# Register task definition (create task-def.json first)
aws ecs register-task-definition --cli-input-json file://task-def.json

# Create service
aws ecs create-service \
  --cluster ai-ops \
  --service-name ai-ops-backend \
  --task-definition ai-ops-backend \
  --desired-count 2 \
  --launch-type FARGATE
```

---

## Production Checklist

### Security
- [ ] Enable HTTPS/TLS (SSL certificates)
- [ ] Set up WAF rules
- [ ] Configure CORS properly (restrict origins)
- [ ] Use strong secrets (key management service)
- [ ] Enable database encryption at rest
- [ ] Set up VPC/security groups
- [ ] Regular security audits
- [ ] DDoS protection

### Performance
- [ ] Setup CDN for frontend (CloudFront, CloudFlare)
- [ ] Configure caching headers
- [ ] Database query optimization
- [ ] Connection pooling
- [ ] API rate limiting
- [ ] Load balancing
- [ ] Auto-scaling policies

### Monitoring
- [ ] Setup CloudWatch/Stackdriver/Application Insights
- [ ] Configure alerts for:
  - High error rate (>5%)
  - Database issues
  - Memory/CPU >80%
  - API latency >2s
- [ ] Setup logging
- [ ] Configure log retention
- [ ] Setup health checks

### Backup & Recovery
- [ ] Database automated backups
- [ ] Point-in-time recovery enabled
- [ ] Regular backup tests
- [ ] Disaster recovery plan
- [ ] Failover configured

### Compliance
- [ ] Data retention policies
- [ ] Audit logging
- [ ] GDPR compliance (if EU data)
- [ ] SOC 2 compliance
- [ ] Regular penetration testing

### Operations
- [ ] Runbooks for common issues
- [ ] On-call rotation
- [ ] Incident response plan
- [ ] Change management process
- [ ] Documentation updated
- [ ] Team trained

---

## Environment Variables Reference

### Backend (.env)

```
# Database
DATABASE_URL=postgresql://user:pass@host:5432/ai_ops_copilot

# Cache
REDIS_URL=redis://host:6379/0

# JWT
SECRET_KEY=your-secret-key-change-to-72-chars-minimum
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Claude API
CLAUDE_API_KEY=sk-ant-xxxx
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# Server
DEBUG=False
LOG_LEVEL=INFO

# Observability
JAEGER_ENABLED=True
JAEGER_HOST=jaeger.example.com
JAEGER_PORT=6831
```

### Frontend (.env.local)

```
NEXT_PUBLIC_API_URL=https://api.example.com
```

---

## Scaling

### Horizontal Scaling
- Backend: Run multiple instances behind load balancer
- Frontend: Serve from CDN + static hosting
- Database: Read replicas for analytics queries

### Vertical Scaling
- Increase compute tier for backend/database
- Increase memory for cache

### Optimization
- Implement query caching
- Database indexing strategy
- API response compression
- Frontend code splitting

---

## Support

For deployment issues:
1. Check logs: `docker-compose logs -f <service>`
2. Review API documentation: `/docs`
3. Open GitHub issue with details

---

**Last updated: 2024**
