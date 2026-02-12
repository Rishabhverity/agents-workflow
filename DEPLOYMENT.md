# Flask CRUD Chatbot - Deployment Guide

## 🚀 Deployment Options

This application can be deployed to multiple platforms:

---

## 1️⃣ Heroku Deployment

### Prerequisites
- Heroku account
- Heroku CLI installed

### Files Required
Already created:
- `requirements.txt` ✅
- `Procfile` (see below)
- `runtime.txt` (see below)

### Setup Steps

```bash
# 1. Create Procfile
echo "web: gunicorn app:app" > Procfile

# 2. Create runtime.txt (specify Python version)
echo "python-3.11.7" > runtime.txt

# 3. Login to Heroku
heroku login

# 4. Create Heroku app
heroku create your-app-name

# 5. Deploy
git push heroku main

# 6. Scale the app
heroku ps:scale web=1

# 7. Open the app
heroku open
```

### Environment Variables
```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key
```

---

## 2️⃣ Azure App Service

### Prerequisites
- Azure account
- Azure CLI installed

### Setup Steps

```bash
# 1. Login to Azure
az login

# 2. Create resource group
az group create --name flask-chatbot-rg --location eastus

# 3. Create App Service plan
az appservice plan create --name flask-chatbot-plan --resource-group flask-chatbot-rg --sku B1 --is-linux

# 4. Create web app
az webapp create --resource-group flask-chatbot-rg --plan flask-chatbot-plan --name your-app-name --runtime "PYTHON:3.11"

# 5. Configure startup command
az webapp config set --resource-group flask-chatbot-rg --name your-app-name --startup-file "gunicorn app:app"

# 6. Deploy code
az webapp up --name your-app-name --resource-group flask-chatbot-rg
```

---

## 3️⃣ AWS Elastic Beanstalk

### Prerequisites
- AWS account
- EB CLI installed

### Setup Steps

```bash
# 1. Initialize EB
eb init -p python-3.11 flask-chatbot

# 2. Create environment
eb create flask-chatbot-env

# 3. Deploy
eb deploy

# 4. Open app
eb open
```

### .ebextensions Configuration
Create `.ebextensions/python.config`:

```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: app:app
```

---

## 4️⃣ Google Cloud Run

### Prerequisites
- Google Cloud account
- gcloud CLI installed

### Setup Steps

```bash
# 1. Create Dockerfile
# See Dockerfile section below

# 2. Build container
gcloud builds submit --tag gcr.io/PROJECT_ID/flask-chatbot

# 3. Deploy to Cloud Run
gcloud run deploy flask-chatbot --image gcr.io/PROJECT_ID/flask-chatbot --platform managed --region us-central1 --allow-unauthenticated
```

---

## 5️⃣ Docker Deployment

### Dockerfile
Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 5000

# Run with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
```

### Docker Compose
Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
    volumes:
      - .:/app
    restart: unless-stopped
```

### Commands
```bash
# Build image
docker build -t flask-chatbot .

# Run container
docker run -p 5000:5000 flask-chatbot

# Using docker-compose
docker-compose up -d
```

---

## 6️⃣ Railway Deployment

### Setup Steps
1. Connect GitHub repository to Railway
2. Railway auto-detects Python
3. Add environment variables
4. Deploy automatically on push

---

## 🔧 Production Configuration

### Update app.py for Production
Add this to [app.py](app.py):

```python
import os

# Production configuration
if os.environ.get('FLASK_ENV') == 'production':
    app.config['DEBUG'] = False
    app.config['TESTING'] = False
else:
    app.config['DEBUG'] = True
```

### Environment Variables
Create `.env` file (don't commit this):

```env
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///app_database.db
```

---

## 📊 Monitoring & Logging

### Add Logging to app.py
```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Use in endpoints
logger.info(f"Item created: {item_id}")
logger.error(f"Error occurred: {str(e)}")
```

### Health Check Endpoint
Already exists at `/db/health`

---

## 🔒 Security Best Practices

1. **Use HTTPS** - Enable SSL certificates
2. **Environment Variables** - Never hardcode secrets
3. **CORS** - Configure properly for production
4. **Rate Limiting** - Add Flask-Limiter
5. **Input Validation** - Already implemented

---

## 🧪 Pre-Deployment Checklist

- [ ] Run tests: `pytest tests/`
- [ ] Check code quality: `flake8 .`
- [ ] Update requirements.txt
- [ ] Set environment variables
- [ ] Configure production database
- [ ] Test locally with production settings
- [ ] Setup monitoring/logging
- [ ] Configure CI/CD pipeline
- [ ] Test health check endpoint

---

## 📈 Scaling Considerations

### Database
- Migrate from SQLite to PostgreSQL/MySQL for production
- Add database connection pooling
- Implement caching (Redis)

### Performance
- Use gunicorn with multiple workers
- Add CDN for static files
- Implement rate limiting
- Enable compression

---

## 🔄 CI/CD Integration

The GitHub Actions workflow (`.github/workflows/ci-cd.yml`) handles:
- ✅ Automated testing
- ✅ Code quality checks
- ✅ Security scans
- ✅ Build artifacts
- ✅ Staging deployment
- ✅ Production deployment

---

## 📞 Support & Troubleshooting

### Common Issues

**Issue**: App crashes on startup
- **Solution**: Check logs, verify dependencies

**Issue**: Database errors
- **Solution**: Ensure database file exists, check permissions

**Issue**: Port conflicts
- **Solution**: Change port in deployment config

---

## 🎉 Deployment Complete!

After deployment:
1. Test all endpoints
2. Verify chatbot functionality
3. Check database operations
4. Monitor logs
5. Setup alerts

**Your app is now live! 🚀**
