# Food Donation Website - Deployment Guide

## Overview
This Django-based web application facilitates smart surplus food distribution with AI-powered dispatch, real-time tracking, and payment integration.

## Prerequisites
- Python 3.8+
- Redis server
- PostgreSQL (for production)
- API Keys for external services

## Required API Keys
1. **Google Maps API** - For map displays and location services
2. **OpenWeatherMap API** - For weather-based expiry calculations  
3. **Stripe API** - For payment processing

## Installation Steps

### 1. Clone and Setup
```bash
git clone <repository-url>
cd django-template
pip install -r requirements.txt
```

### 2. Environment Configuration
```bash
cp .env.example .env
# Edit .env with your actual API keys and configuration
```

### 3. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. Static Files
```bash
python manage.py collectstatic
```

### 5. Start Services
```bash
# Terminal 1: Redis server
redis-server

# Terminal 2: Celery worker
celery -A web_django worker --loglevel=info

# Terminal 3: Django server
python manage.py runserver
```

## Key Features
- **Smart Expiry System**: AI calculates food expiry based on cooking time and weather
- **NGO Dispatch**: Automatically notifies nearest NGOs with appropriate vehicles
- **Real-time Tracking**: Live delivery tracking with Google Maps
- **Payment Gateway**: Stripe integration for monetary donations
- **Dashboard Analytics**: Live counters and impact statistics

## User Roles
- **Donors**: Add food donations with details
- **NGOs**: Manage deliveries and connect with beneficiaries
- **Admin**: Oversee entire system

## Security Notes
- Never commit API keys to version control
- Use HTTPS in production
- Configure proper CORS settings
- Set strong SECRET_KEY in production

## Support
For issues or questions, refer to the application documentation or contact the development team.
