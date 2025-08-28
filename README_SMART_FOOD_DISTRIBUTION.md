# Smart Surplus Food Distribution Platform

A comprehensive, AI-powered zero-waste food distribution platform that connects donors, NGOs, and needy individuals to minimize food wastage and maximize community impact.

## 🌟 Key Features

### For General Users
- **Smart Food Donation**: Upload food with automatic expiry detection based on weather conditions
- **Interactive Maps**: Real-time Google Maps showing available food (red dots) and needy locations (green dots)
- **GPS Integration**: Auto-detect location or manual coordinate entry
- **Real-time Countdown**: Live expiry timers for all food donations
- **Instant Notifications**: Get updates when your food is picked up and delivered

### For NGOs
- **AI-Powered Matching**: Intelligent system matches donations based on distance, vehicle capacity, and urgency
- **Advanced Dashboard**: Comprehensive view of available donations with AI recommendations
- **Delivery Optimization**: Smart route planning for multiple beneficiaries
- **Real-time Tracking**: Live location updates during deliveries
- **Analytics**: Performance metrics and impact tracking

### For Beneficiaries
- **Profile Management**: Register dietary preferences and family size
- **Location-based Matching**: Automatic matching with nearby food donations
- **Delivery Tracking**: Real-time updates on incoming food deliveries

## 🤖 AI Integration

### Smart NGO Dispatch
- **Distance Optimization**: Prioritizes nearby NGOs for faster pickup
- **Vehicle Matching**: Automatically suggests bike (≤10kg) or van (>10kg) based on food weight
- **Urgency Scoring**: Higher priority for food nearing expiry
- **Capacity Analysis**: Considers NGO delivery radius and capabilities

### Intelligent Beneficiary Matching
- **Dietary Compatibility**: Matches vegetarian/non-vegetarian preferences
- **Family Size Priority**: Larger families receive higher priority scores
- **Delivery History**: Ensures fair distribution across beneficiaries
- **Route Optimization**: Creates efficient delivery routes for NGOs

### Weather-Based Expiry Prediction
- **Real-time Weather Data**: Integrates OpenWeatherMap API
- **Smart Expiry Calculation**: Adjusts food expiry based on temperature and humidity
- **Automatic Alerts**: Notifies when food is approaching expiry

## 💳 Payment Integration

### Secure Money Donations
- **Stripe Integration**: Secure payment processing for monetary donations
- **Multiple Payment Options**: Credit cards, debit cards, and digital wallets
- **Preset Amounts**: Quick donation buttons ($5, $10, $25, $50, $100)
- **Custom Amounts**: Flexible donation amounts starting from $0.50
- **Receipt Generation**: Automatic email receipts for all donations

## 🗺️ Google Maps Integration

### Interactive Mapping
- **Real-time Markers**: Live updates of food locations and needs
- **Color-coded System**: Red for available food, green for needy people, blue for user location
- **Click-to-Set Location**: Easy coordinate setting by clicking on map
- **Info Windows**: Detailed information popups for each marker
- **Responsive Design**: Works seamlessly on desktop and mobile

## 📱 Real-time Features

### WebSocket Notifications
- **Live Updates**: Instant notifications for new donations and status changes
- **Delivery Tracking**: Real-time location updates during food delivery
- **Status Changes**: Immediate updates when food is picked up or delivered
- **Multi-user Support**: Simultaneous notifications to donors, NGOs, and beneficiaries

### Email Notifications
- **AI-Enhanced Alerts**: Smart email notifications with AI match scores
- **Delivery Confirmations**: Automatic emails when food is connected to beneficiaries
- **Expiry Warnings**: Proactive alerts when food is approaching expiry
- **Receipt Generation**: Automatic receipts for monetary donations

## 🏗️ Technical Architecture

### Backend
- **Django 5.0.4**: Robust Python web framework
- **PostgreSQL/SQLite**: Reliable database management
- **Celery**: Background task processing for notifications
- **Redis**: Caching and real-time data management
- **Channels**: WebSocket support for real-time features

### Frontend
- **Bootstrap 5**: Responsive, mobile-first design
- **JavaScript ES6+**: Modern interactive features
- **Leaflet/Google Maps**: Interactive mapping
- **WebSocket Client**: Real-time communication
- **Progressive Enhancement**: Works without JavaScript

### APIs & Integrations
- **Google Maps API**: Location services and mapping
- **OpenWeatherMap API**: Weather data for smart expiry
- **Stripe API**: Secure payment processing
- **Nominatim API**: Reverse geocoding for addresses

## 🚀 Getting Started

### Prerequisites
```bash
Python 3.8+
Node.js (for frontend assets)
Redis Server
PostgreSQL (optional, SQLite included)
```

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd django-template

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys and settings

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start Redis server (in separate terminal)
redis-server

# Start Celery worker (in separate terminal)
celery -A web_django worker --loglevel=info

# Run development server
python manage.py runserver
```

### Environment Variables
```env
DJANGO_SECRET_KEY=your-secret-key
GOOGLE_MAPS_API_KEY=your-google-maps-key
OPENWEATHER_API_KEY=your-weather-api-key
STRIPE_PUBLISHABLE_KEY=your-stripe-public-key
STRIPE_SECRET_KEY=your-stripe-secret-key
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-email-password
```

## 📊 Database Models

### Core Models
- **CustomUser**: Extended user model with location and user type
- **FoodDonation**: Food items with smart expiry and location data
- **NGOProfile**: NGO information with vehicle and capacity details
- **Beneficiary**: Needy individuals/families with preferences
- **Connection**: Links donations to beneficiaries through NGOs
- **DeliveryTracking**: Real-time delivery status and location
- **MoneyDonation**: Monetary donation records with Stripe integration

## 🎯 AI Scoring System

### NGO Matching Algorithm
```python
Total Score = Distance Score (0-40) + Vehicle Score (0-30) + 
              Radius Score (0-15) + Urgency Score (0-15)

Distance Score: Closer NGOs get higher scores
Vehicle Score: Perfect vehicle match gets maximum points
Radius Score: NGOs within delivery radius get full points
Urgency Score: More urgent donations get higher priority
```

### Beneficiary Optimization
```python
Total Score = Distance Score (0-30) + Preference Score (0-25) + 
              Family Score (0-20) + Recency Score (0-25)

Distance Score: Closer beneficiaries preferred
Preference Score: Dietary compatibility matching
Family Score: Larger families get priority
Recency Score: Those without recent deliveries prioritized
```

## 🔐 Security Features

### Data Protection
- **CSRF Protection**: All forms protected against cross-site request forgery
- **SQL Injection Prevention**: Django ORM prevents SQL injection attacks
- **XSS Protection**: Template auto-escaping prevents cross-site scripting
- **HTTPS Enforcement**: SSL/TLS encryption in production
- **Secure Headers**: Security headers for enhanced protection

### Payment Security
- **PCI Compliance**: Stripe handles all payment data securely
- **No Card Storage**: No sensitive payment data stored on servers
- **Encrypted Transmission**: All payment data encrypted in transit
- **Fraud Detection**: Stripe's built-in fraud prevention

## 📈 Performance Optimizations

### Database Optimization
- **Query Optimization**: Efficient database queries with select_related
- **Indexing**: Strategic database indexes for fast lookups
- **Caching**: Redis caching for frequently accessed data
- **Connection Pooling**: Efficient database connection management

### Frontend Performance
- **Lazy Loading**: Images and maps loaded on demand
- **Minification**: Compressed CSS and JavaScript files
- **CDN Integration**: Bootstrap and libraries served from CDN
- **Progressive Enhancement**: Core functionality works without JavaScript

## 🌍 Deployment

### Production Checklist
- [ ] Set DEBUG=False in settings
- [ ] Configure proper SECRET_KEY
- [ ] Set up PostgreSQL database
- [ ] Configure Redis for production
- [ ] Set up SSL certificates
- [ ] Configure email backend
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy

### Recommended Hosting
- **Backend**: Heroku, DigitalOcean, AWS EC2
- **Database**: PostgreSQL on AWS RDS, Heroku Postgres
- **Cache**: Redis Cloud, AWS ElastiCache
- **Static Files**: AWS S3, Cloudinary
- **Email**: SendGrid, Mailgun, AWS SES

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Code Standards
- Follow PEP 8 for Python code
- Use ESLint for JavaScript code
- Write comprehensive tests
- Document new features
- Maintain backwards compatibility

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Django Community**: For the excellent web framework
- **Bootstrap Team**: For the responsive UI framework
- **Stripe**: For secure payment processing
- **Google**: For Maps API and location services
- **OpenWeatherMap**: For weather data integration
- **Contributors**: All developers who helped build this platform

## 📞 Support

For support, email support@foodshare.com or join our Slack channel.

## 🚀 Future Enhancements

- [ ] Mobile app development (React Native/Flutter)
- [ ] Machine learning for demand prediction
- [ ] Blockchain integration for transparency
- [ ] Multi-language support
- [ ] Advanced analytics dashboard
- [ ] Integration with food safety standards
- [ ] Volunteer management system
- [ ] Corporate partnership portal

---

**Built with ❤️ for zero food waste and maximum community impact**
