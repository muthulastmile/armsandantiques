# Arms & Antiques API

A Django-based REST API for managing an antique weapons and artifacts catalog. This project provides a comprehensive API for browsing products, managing orders, and handling customer feedback.

## 🚀 Quick Start

### Prerequisites

- **Python**: 3.10+
- **PostgreSQL**: 12+ 
- **System Libraries**: For image processing (Pillow)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd arms_api_prod
   ```

2. **Install system dependencies**
   ```bash
   sudo apt-get update
   sudo apt-get install -y libjpeg-dev libpng-dev libfreetype6-dev liblcms2-dev libwebp-dev libtiff5-dev libopenjp2-7-dev libimagequant-dev libxcb1-dev postgresql postgresql-contrib
   ```

3. **Set up PostgreSQL**
   ```bash
   # Start PostgreSQL service
   sudo systemctl start postgresql
   sudo systemctl enable postgresql
   
   # Create database and user
   sudo -u postgres createdb arms
   sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'postgres';"
   ```

4. **Activate virtual environment**
   ```bash
   source venv/bin/activate
   cd www
   ```

5. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

6. **Restore database (optional)**
   ```bash
   # If you have a database dump
   cd ..
   sudo -u postgres psql arms < arms_stage.sql
   cd www
   ```

7. **Run migrations**
   ```bash
   python manage.py migrate
   ```

8. **Start the development server**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://localhost:8000/`

## 📚 API Documentation
- `GET /apidocs/` - Interactive API documentation

## 🛠 Development

### Environment Variables

The following environment variables can be configured:

```bash
# Database
DATABASE_HOST=127.0.0.1
DATABASE_USER=postgres
DATABASE_NAME=arms
DATABASE_PASSWORD=postgres

# PayPal (production)
PAYPAL_CLIENT_ID=your_paypal_client_id
PAYPAL_SECRET=your_paypal_secret
PAYPAL_WEBHOOK_ID=your_webhook_id

# Email (production)
EMAIL_HOST=smtp.your-provider.com
EMAIL_HOST_USER=your_email
EMAIL_HOST_PASSWORD=your_password

# Sentry (production)
SENTRY_DSN=your_sentry_dsn
```

### Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test catalog
python manage.py test orders
```

## Database Connection
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql -h 127.0.0.1 -U postgres -d arms

# Reset database
sudo -u postgres dropdb arms
sudo -u postgres createdb arms
```

## Production Deployment

The project includes Ansible playbooks for automated deployment:

```bash
# Quick deployment (app only)
./ansible/play.sh deploy stage --tags=app

# Full deployment (app + server config)
./ansible/play.sh deploy stage
```