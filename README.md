# 🚜 Farm-Ease Backend API

Django REST Framework backend for the Farm-Ease AgriTech platform.

## 🛠️ Tech Stack

- **Django 4.2.7** - Web framework
- **Django REST Framework** - API development
- **PostgreSQL** - Database
- **JWT Authentication** - Token-based auth
- **Celery** - Background tasks
- **Redis** - Caching & message broker
- **Web3.py** - Blockchain integration

## 📁 Project Structure

```
backend/
├── farmease/              # Main Django project
│   ├── settings/          # Settings configuration
│   ├── urls.py           # Main URL routing
│   └── wsgi.py           # WSGI application
├── apps/                  # Django applications
│   ├── users/            # User management
│   ├── products/         # Product catalog
│   ├── orders/           # Order management
│   ├── blockchain/       # Smart contract integration
│   └── payments/         # Payment processing
├── api/                  # API endpoints
├── utils/                # Utility functions
├── requirements.txt       # Python dependencies
└── manage.py            # Django management
```

## 🚀 Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Environment Setup
```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser
```bash
python manage.py createsuperuser
```

### 5. Run Development Server
```bash
python manage.py runserver
```

## 🔗 API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/refresh/` - Token refresh
- `POST /api/auth/logout/` - User logout

### Users
- `GET /api/users/profile/` - Get user profile
- `PUT /api/users/profile/` - Update profile
- `PUT /api/users/password/` - Change password

### Products
- `GET /api/products/` - List products
- `POST /api/products/` - Create product
- `GET /api/products/{id}/` - Get product details
- `PUT /api/products/{id}/` - Update product
- `DELETE /api/products/{id}/` - Delete product

### Orders
- `GET /api/orders/` - List orders
- `POST /api/orders/` - Create order
- `GET /api/orders/{id}/` - Get order details
- `PUT /api/orders/{id}/` - Update order status

### Blockchain
- `POST /api/blockchain/create-product/` - Create product on blockchain
- `POST /api/blockchain/create-order/` - Create order on blockchain
- `GET /api/blockchain/orders/{id}/` - Get blockchain order

## 🔧 Configuration

### Environment Variables
```env
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:pass@localhost:5432/farmease
REDIS_URL=redis://localhost:6379
BLOCKCHAIN_NETWORK=sepolia
CONTRACT_ADDRESS=0xCc70742dad497cC63722A8157069187A2A5CD5C8
```

## 🧪 Testing
```bash
python manage.py test
```

## 📊 Database Schema

### Users
- User authentication and profiles
- Farmer/Seller registration
- Address management

### Products
- Product catalog with categories
- Inventory management
- Price tracking

### Orders
- Order lifecycle management
- Payment processing
- Blockchain integration

### Blockchain
- Smart contract interactions
- Transaction history
- Escrow management

## 🚀 Deployment

### Production Setup
1. Set `DEBUG=False`
2. Configure production database
3. Set up static file serving
4. Configure SSL certificates
5. Set up monitoring and logging

### Docker Deployment
```bash
docker-compose up -d
```

## 📝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## 📄 License

MIT License - see LICENSE file for details 