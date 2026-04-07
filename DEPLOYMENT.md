# 🚀 Deployment Guide

Panduan deployment aplikasi Agriculture Efficiency Profit Optimizer ke berbagai platform.

## 📋 Prerequisites

- Python 3.8+
- Git
- Account di platform deployment pilihan

## 🌐 Option 1: Streamlit Cloud (Recommended)

### Langkah-langkah:

1. **Push ke GitHub**
```bash
git add .
git commit -m "Deploy Agriculture Efficiency Profit Optimizer"
git push origin main
```

2. **Login ke Streamlit Cloud**
- Kunjungi: https://streamlit.io/cloud
- Login dengan GitHub account

3. **Deploy New App**
- Click "New app"
- Select repository: `Agriculture Efficiency Profit Optimizer`
- Branch: `main`
- Main file path: `app.py`
- Click "Deploy"

4. **Settings (Optional)**
- Custom subdomain
- Environment variables (if any)
- Resource allocation

### Konfigurasi Tambahan:

Buat file `.streamlit/config.toml`:
```toml
[theme]
primaryColor = "#2E7D32"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[server]
headless = true
port = 8501
enableCORS = false
```

## 🐳 Option 2: Docker

### Dockerfile:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Run streamlit
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Build & Run:
```bash
# Build image
docker build -t Agriculture-Efficienc- Profit-Optimizer:latest .

# Run container
docker run -p 8501:8501 Agriculture-Efficiency-Profit-Optimizer:latest

# With volume mount (for development)
docker run -p 8501:8501 -v $(pwd):/app Agriculture-Efficiency-Profit-Optimizer:latest
```

### docker-compose.yml:
```yaml
version: '3.8'

services:
  agriculture-efficiency-profit-optimizer:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
```

## ☁️ Option 3: Heroku

### Setup:

1. **Install Heroku CLI**
```bash
curl https://cli-assets.heroku.com/install.sh | sh
heroku login
```

2. **Create Procfile**
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

3. **Create setup.sh**
```bash
mkdir -p ~/.streamlit/

echo "\
[server]\n\
headless = true\n\
port = $PORT\n\
enableCORS = false\n\
\n\
" > ~/.streamlit/config.toml
```

4. **Deploy**
```bash
heroku create agriculture-efficiency-profit-optimizer-app
git push heroku main
heroku open
```

## 🔧 Option 4: AWS EC2

### Setup EC2 Instance:

1. **Launch EC2 Instance**
- AMI: Ubuntu 22.04 LTS
- Instance type: t2.medium (or larger)
- Security group: Allow ports 22 (SSH), 80 (HTTP), 8501 (Streamlit)

2. **Connect & Setup**
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python & pip
sudo apt install python3-pip python3-venv -y

# Clone repository
git clone https://github.com/AryHHAry/Agriculture-Efficiency-Profit-Optimizer.git
cd Agriculture-Efficiency-Profit-Optimizer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

3. **Run with systemd (Production)**

Create `/etc/systemd/system/agriculture-efficiency-profit-optimizer.service`:
```ini
[Unit]
Description=Agricultural Efficiency Profit Optimizer
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/Agriculture-Efficiency-Profit-Optimizer
Environment="PATH=/home/ubuntu/agriculture-efficiency-profit-optimizer/venv/bin"
ExecStart=/home/ubuntu/agriculture-efficiency-profit-optimizer/venv/bin/streamlit run app.py --server.port=8501 --server.address=0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable & start:
```bash
sudo systemctl enable agriculture-efficiency-profit-optimizer
sudo systemctl start agriculture-efficiency-profit-optimizer
sudo systemctl status agriculture-efficiency-profit-optimizer
```

4. **Setup Nginx (Optional)**
```bash
sudo apt install nginx -y
```

Create `/etc/nginx/sites-available/agriculture-efficiency-profit-optimizer`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/agriculture-efficiency-profit-optimizer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

5. **SSL with Let's Encrypt**
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

## 🌍 Option 5: DigitalOcean App Platform

### Setup:

1. **Create Account**
- Sign up at digitalocean.com

2. **Create New App**
- Connect GitHub repository
- Select branch: `main`
- Auto-detect: Streamlit

3. **Configure**
- Run command: `streamlit run app.py`
- HTTP port: 8501
- Environment: Python 3.9

4. **Deploy**
- Click "Deploy"
- Wait for build

## 📱 Option 6: Mobile Access

### Progressive Web App (PWA):

Create `manifest.json`:
```json
{
  "name": "agriculture-efficiency-profit-optimizer",
  "short_name": "agriculture-efficiency-profit-optimizer",
  "description": "Optimasi Pertanian Solo Raya",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#FFFFFF",
  "theme_color": "#2E7D32",
  "icons": [
    {
      "src": "/static/icon-192.png",
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": "/static/icon-512.png",
      "sizes": "512x512",
      "type": "image/png"
    }
  ]
}
```

## 🔒 Security Considerations

### Environment Variables:
Create `.env` file (DO NOT commit):
```bash
# API Keys (if needed)
WEATHER_API_KEY=your_key_here
MARKET_API_KEY=your_key_here

# Database (if needed)
DATABASE_URL=postgresql://user:pass@host:port/db

# Secret key for sessions
SECRET_KEY=your_secret_key_here
```

Load in app.py:
```python
from dotenv import load_dotenv
import os

load_dotenv()

WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
```

### .gitignore:
```
# Environment
.env
*.env

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
ENV/

# Data
*.db
*.sqlite
data/*.csv
data/*.xlsx

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db
```

## 📊 Monitoring & Logging

### Setup Logging:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('agriculture_efficiency.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

### Health Check Endpoint:
Add to app.py:
```python
import streamlit as st

# Health check
if st.query_params.get("health") == "check":
    st.write("OK")
    st.stop()
```

## 🔄 CI/CD Pipeline

### GitHub Actions:
Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy Agriculture Efficiency Profit Optimizer

on:
  push:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run validation tests
      run: |
        python test_validation.py
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v2
    
    # Add deployment steps based on your platform
    # Example: Heroku, AWS, etc.
```

## 🎯 Performance Optimization

### Caching:
```python
import streamlit as st

@st.cache_data(ttl=3600)  # Cache for 1 hour
def load_data():
    # Expensive data loading
    return data

@st.cache_resource
def load_model():
    # Load ML model once
    return model
```

### Compression:
Enable gzip in Streamlit config:
```toml
[server]
enableCORS = false
enableXsrfProtection = true
maxUploadSize = 200
```

## 📈 Scaling Considerations

### Horizontal Scaling:
- Use load balancer (AWS ELB, nginx)
- Multiple app instances
- Session state management

### Vertical Scaling:
- Increase EC2 instance size
- Add more RAM/CPU
- Optimize database queries

## 🆘 Troubleshooting

### Common Issues:

1. **Port Already in Use**
```bash
# Find process
lsof -i :8501

# Kill process
kill -9 <PID>
```

2. **Memory Issues**
```python
# Add to app.py
import streamlit as st

st.set_page_config(
    page_title="Agriculture Efficiency Profit Optimizer",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Clear cache periodically
if st.button("Clear Cache"):
    st.cache_data.clear()
    st.cache_resource.clear()
```

3. **Slow Performance**
- Enable caching
- Optimize calculations
- Use pagination for large datasets
- Implement lazy loading

## 📞 Support

For deployment issues:
- GitHub Issues: https://github.com/AryHHAry/agriculture-efficiency-profit-optimizer/issues
- Email: aryhharyanto@proton.me
- Documentation: See README.md

---

**Last Updated:** 2026-01-27
