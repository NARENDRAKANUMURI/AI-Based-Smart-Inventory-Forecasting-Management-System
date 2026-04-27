# Deployment Guide

## Pre-Deployment Checklist

- [ ] All tests passing (unit, integration, E2E)
- [ ] Environment variables configured
- [ ] Database migrations completed
- [ ] Static files optimized
- [ ] API documentation reviewed
- [ ] Security audit completed
- [ ] Performance benchmarks acceptable
- [ ] Backup strategy in place

---

## Deployment Options

### Option 1: Render (Recommended for Beginners)

#### Why Render?
- Free tier for small projects
- GitHub integration (auto-deploy)
- Simple configuration
- Good for portfolio projects
- No credit card required for initial exploration

#### Step-by-Step Setup

**Backend Deployment:**

1. Create Render account (render.com)
2. Connect GitHub repository
3. Create new "Web Service"
4. Configure:
   - Build Command: `pip install -r backend/requirements.txt`
   - Start Command: `cd backend && gunicorn app:app`
   - Environment:
     ```
     FLASK_ENV=production
     SECRET_KEY=<generate-random-key>
     DATABASE_URL=<provided-by-render>
     ```

5. Deploy!

**Frontend Deployment:**

1. Create new "Static Site"
2. Configure:
   - Build Command: `cd frontend && npm install && npm run build`
   - Publish Directory: `frontend/build`
   - Environment:
     ```
     REACT_APP_API_URL=https://<your-backend-url>/api
     ```

3. Deploy!

---

### Option 2: AWS (Production Grade)

#### Architecture
```
CloudFront (CDN) → S3 (Frontend) ↘
                                  ↘ → API Gateway → ALB → EC2 (Backend)
                                       ↓
                                    RDS (Database)
```

#### Prerequisites
- AWS account
- AWS CLI configured
- Docker installed

#### Backend Deployment (ECS Fargate)

**1. Create RDS Database:**
```bash
# Create MySQL RDS instance
aws rds create-db-instance \
  --db-instance-identifier inventory-db \
  --db-instance-class db.t3.micro \
  --engine mysql \
  --master-username admin \
  --master-user-password YOUR_PASSWORD \
  --allocated-storage 20
```

**2. Containerize Backend:**
```dockerfile
# backend/Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_ENV=production
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

**3. Push to ECR:**
```bash
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com

docker build -t inventory-backend .
docker tag inventory-backend:latest <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/inventory-backend:latest
docker push <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/inventory-backend:latest
```

**4. Create ECS Cluster:**
```bash
aws ecs create-cluster --cluster-name inventory-cluster
aws ecs register-task-definition --cli-input-json file://task-definition.json
aws ecs create-service --cluster inventory-cluster --service-name inventory-api --task-definition inventory-backend --desired-count 2 --load-balancers targetGroupArn=arn:aws:elasticloadbalancing:...
```

**5. Configure ALB:**
- Create Application Load Balancer
- Set target group port 5000
- Configure health checks
- Create listener on port 80/443

#### Frontend Deployment (S3 + CloudFront)

**1. Build Frontend:**
```bash
cd frontend
npm run build
```

**2. Create S3 Bucket:**
```bash
aws s3 mb s3://your-inventory-app-frontend

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket your-inventory-app-frontend \
  --versioning-configuration Status=Enabled

# Block public access except for CloudFront
aws s3api put-bucket-policy --bucket your-inventory-app-frontend --policy '{...}'
```

**3. Upload Build:**
```bash
aws s3 sync frontend/build s3://your-inventory-app-frontend --delete
```

**4. Create CloudFront Distribution:**
```bash
aws cloudfront create-distribution --distribution-config file://cloudfront-config.json
```

**5. Configure DNS:**
- Create Route53 hosted zone
- Add A record pointing to CloudFront distribution

#### Environment Variables for Production
```
FLASK_ENV=production
SECRET_KEY=<32-char-random-string>
DATABASE_URL=mysql+pymysql://user:password@your-rds-endpoint:3306/inventory
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
```

---

### Option 3: Heroku (Legacy but Simple)

```bash
# Install Heroku CLI
curl https://cli.heroku.com/install.sh | sh

# Login
heroku login

# Create app
heroku create your-inventory-app

# Add MySQL add-on
heroku addons:create jawsdb:mysql

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

---

### Option 4: Docker + Docker Compose (Local/Server)

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: root_password
      MYSQL_DATABASE: inventory
    volumes:
      - mysql_data:/var/lib/mysql
    ports:
      - "3306:3306"

  backend:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      FLASK_ENV: production
      DATABASE_URL: mysql+pymysql://root:root_password@mysql:3306/inventory
    depends_on:
      - mysql
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      REACT_APP_API_URL: http://localhost:5000/api
    depends_on:
      - backend

volumes:
  mysql_data:
```

**Deploy:**
```bash
docker-compose up -d
```

---

## Database Migration Strategy

### SQLite to MySQL Migration

**1. Export SQLite Data:**
```python
# backup_sqlite.py
import sqlite3
import json

conn = sqlite3.connect('instance/inventory.db')
cursor = conn.cursor()

# Export products
cursor.execute('SELECT * FROM products')
products = cursor.fetchall()
```

**2. Create MySQL Schema:**
```bash
# Run migrations
flask db upgrade
```

**3. Import Data:**
```python
# import_to_mysql.py
from app import create_app, db
from models import Product, SalesData

app = create_app('production')
with app.app_context():
    # Populate from JSON
    for product in products_json:
        db.session.add(Product(**product))
    db.session.commit()
```

---

## Monitoring & Logging

### Application Monitoring

**AWS CloudWatch:**
```bash
# View logs
aws logs tail /aws/ecs/inventory-backend --follow

# Create alarms
aws cloudwatch put-metric-alarm \
  --alarm-name high-cpu \
  --metric-name CPUUtilization \
  --threshold 80
```

**Sentry (Error Tracking):**
```python
import sentry_sdk
sentry_sdk.init("your-sentry-dsn", traces_sample_rate=1.0)
```

---

## Performance Optimization Checklist

- [ ] Enable gzip compression on responses
- [ ] Configure CDN for static assets
- [ ] Implement caching headers
- [ ] Database query optimization
- [ ] Minimize frontend bundle size
- [ ] Enable lazy loading for routes
- [ ] Use connection pooling for database
- [ ] Configure auto-scaling

---

## Rollback Strategy

### If Something Goes Wrong

**Render:**
```
Settings → Deploys → Select Previous → Re-deploy
```

**AWS:**
```bash
# Switch to previous task definition
aws ecs update-service \
  --cluster inventory-cluster \
  --service inventory-api \
  --task-definition inventory-backend:1  # Previous version
```

**Docker:**
```bash
docker pull your-registry/inventory-backend:v1.0.0
docker stop current-container
docker run -d your-registry/inventory-backend:v1.0.0
```

---

## Troubleshooting

### Common Issues

**"502 Bad Gateway"**
- Check backend service is running: `docker logs <container>`
- Verify database connection string
- Check environment variables

**"CORS Error"**
- Ensure frontend URL in CORS configuration
- Check CORS headers in backend
- Verify API_BASE_URL in frontend .env

**"Database Connection Failed"**
- Verify database URL format
- Check database credentials
- Ensure database is accessible from container
- Check security groups allow traffic

**"Out of Memory"**
- Reduce ML model size
- Implement batch processing
- Increase server RAM
- Enable auto-scaling

---

## Post-Deployment

### 1. Health Checks
```bash
curl https://your-api.com/api/health
curl https://your-domain.com/
```

### 2. Smoke Tests
- Create test product
- Upload sample sales data
- Generate forecast
- Check analytics

### 3. Performance Baseline
- Record response times
- Monitor resource usage
- Track error rates

### 4. Enable Monitoring
- Set up alerts
- Configure logging
- Enable auto-scaling policies

---

## Continuous Deployment (GitHub Actions)

**.github/workflows/deploy.yml:**
```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Render
        run: |
          curl -X POST "https://api.render.com/deploy/srv-xxx" \
            -H "Authorization: Bearer ${{ secrets.RENDER_API_KEY }}"
```

---

## Cost Estimation

| Service | Free Tier | Production |
|---------|-----------|-----------|
| Render | $5-7/mo | $20-100+/mo |
| AWS EC2 | 750h/mo | $50-200+/mo |
| AWS RDS | 750h/mo | $30-150+/mo |
| AWS S3 | 5GB | $0.023/GB |
| CloudFront | 1TB | $0.085/GB |
| **Total** | **Free** | **$100-500+/mo** |

---

## Security Best Practices

- [ ] Use HTTPS/TLS everywhere
- [ ] Rotate secrets regularly
- [ ] Implement rate limiting
- [ ] Enable firewall rules
- [ ] Regular security audits
- [ ] Keep dependencies updated
- [ ] Enable logging/monitoring
- [ ] Use managed databases
- [ ] Implement backup strategy
- [ ] Document incident response

---

## Maintenance Schedule

**Daily:** Monitor error rates and performance
**Weekly:** Review logs and metrics
**Monthly:** Update dependencies, security patches
**Quarterly:** Full backup tests, disaster recovery drills
**Yearly:** Architecture review, cost optimization

