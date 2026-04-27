# System Architecture

## Overview

The AI-Based Smart Inventory Forecasting System follows a clean, three-tier architecture designed for scalability, maintainability, and production deployment.

---

## Architecture Layers

### 1. Presentation Layer (Frontend - React)

**Location:** `/frontend`

**Responsibilities:**
- User interface and user experience
- Form validation and input handling
- Real-time data visualization
- Client-side routing and navigation
- State management for UI

**Key Components:**
- Dashboard: KPI visualization and quick actions
- Products: Inventory management CRUD
- Analytics: Insights and trend analysis
- Settings: System configuration

**Technologies:**
- React 18.2+ (UI framework)
- React Router (client-side routing)
- Axios (HTTP client)
- Chart.js/Recharts (visualizations)
- CSS Grid/Flexbox (responsive layout)

---

### 2. Business Logic Layer (Backend - Flask)

**Location:** `/backend`

**Responsibilities:**
- API endpoint management
- Business logic implementation
- Data validation and processing
- Integration with database and ML models
- Error handling and logging

**Structure:**
```
backend/
├── app.py                 # Main Flask application
├── config.py             # Configuration management
├── database.py           # Database initialization
├── models.py             # Database models
├── routes_*.py           # API endpoints (blueprints)
├── ml_forecasting.py     # ML model implementation
├── commands.py           # CLI utilities
└── requirements.txt      # Dependencies
```

**API Design Pattern:**
- RESTful architecture
- Blueprint-based organization
- Centralized error handling
- CORS middleware for frontend communication
- JSON request/response format

**Key Routes:**
- `/api/products/*`: Product management
- `/api/sales/*`: Sales data operations
- `/api/forecast/*`: Demand predictions
- `/api/insights/*`: Analytics and recommendations

---

### 3. Data Layer (Database - SQLite/MySQL)

**Location:** `instance/inventory.db` (SQLite) or MySQL server

**Database Schema:**

#### Products Table
```sql
CREATE TABLE products (
  id INTEGER PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  sku VARCHAR(100) UNIQUE NOT NULL,
  description TEXT,
  current_stock INTEGER DEFAULT 0,
  min_stock INTEGER DEFAULT 10,
  max_stock INTEGER DEFAULT 100,
  reorder_point INTEGER DEFAULT 20,
  unit_cost FLOAT NOT NULL,
  selling_price FLOAT NOT NULL,
  category VARCHAR(100),
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
```

#### SalesData Table
```sql
CREATE TABLE sales_data (
  id INTEGER PRIMARY KEY,
  product_id INTEGER FOREIGN KEY,
  sale_date DATE NOT NULL,
  quantity_sold INTEGER NOT NULL,
  revenue FLOAT NOT NULL,
  unit_price FLOAT,
  created_at TIMESTAMP
);
```

#### Forecasts Table
```sql
CREATE TABLE forecasts (
  id INTEGER PRIMARY KEY,
  product_id INTEGER FOREIGN KEY,
  forecast_date DATE NOT NULL,
  predicted_quantity FLOAT NOT NULL,
  confidence_lower FLOAT,
  confidence_upper FLOAT,
  model_type VARCHAR(50),
  model_version VARCHAR(50),
  accuracy_score FLOAT,
  created_at TIMESTAMP
);
```

**Indexes for Performance:**
- `products.sku` (unique, frequently searched)
- `products.is_active` (filtering active products)
- `sales_data.product_id` (foreign key queries)
- `sales_data.sale_date` (date range queries)
- `forecasts.product_id` (forecast lookups)

---

## ML Pipeline Architecture

### Data Flow
```
Raw Sales Data (CSV)
    ↓
[Data Validation & Cleaning]
    ↓
[Feature Engineering]
    ├─→ Time-based features
    ├─→ Aggregations
    └─→ Scaling/Normalization
    ↓
[Model Training]
    ├─→ Linear Regression
    ├─→ ARIMA
    └─→ LSTM (optional)
    ↓
[Prediction Generation]
    ├─→ Point predictions
    ├─→ Confidence intervals
    └─→ Accuracy metrics
    ↓
[Database Storage]
    ↓
[API Delivery to Frontend]
```

### Model Selection Logic
```
IF insufficient_data (< 14 days):
    return ERROR

ELSE IF seasonal_pattern_detected:
    use ARIMA model

ELSE IF historical_accuracy[linear] > historical_accuracy[arima]:
    use Linear Regression

ELSE:
    use ARIMA model

RETURN predictions with confidence_intervals
```

---

## Data Flow Diagrams

### Product Creation Flow
```
Frontend Form → Validation → API POST /products 
    → Backend Validation → SQLAlchemy ORM 
    → Database Insert → Response JSON → UI Update
```

### Sales Data Upload Flow
```
CSV File → Validation → Stream Processing → Product Lookup 
    → Date Parsing → Batch Insert → Database → Response
```

### Forecast Generation Flow
```
GET /forecast/demand/:id 
    → Fetch Historical Sales 
    → Data Preparation & Scaling 
    → Model Selection 
    → Prediction Generation 
    → Confidence Calculation 
    → Database Storage 
    → JSON Response
```

---

## Security Architecture

### Input Validation
- Type checking (integers, floats, dates)
- String length limits
- SKU uniqueness constraints
- Date format validation

### Database Security
- Parameterized queries (SQLAlchemy ORM prevents SQL injection)
- Transaction management (ACID compliance)
- Foreign key constraints
- NO direct raw SQL queries

### API Security
- CORS enabled only for allowed origins
- Content-Type validation
- File upload size limits (16MB)
- Error messages don't expose sensitive info

### Configuration Security
- Sensitive data in environment variables
- SECRET_KEY for session management
- Environment-based settings (dev/prod)

---

## Scalability Considerations

### Current (Single Server)
```
Frontend → Backend → SQLite
(All on localhost)
```

### Medium Scale (Production)
```
Frontend (S3/CDN) → Load Balancer → 
Backend Instances (2+) → 
PostgreSQL (replicated) + Redis Cache
```

### Large Scale
```
Frontend (CDN) → API Gateway → 
Kubernetes Pods (auto-scaling) → 
PostgreSQL Cluster → 
Redis Cluster + ElasticSearch
```

### Optimization Opportunities
1. **Caching**: Add Redis for forecast caching
2. **Database**: Migrate to PostgreSQL for concurrency
3. **Async Tasks**: Use Celery for background forecasting
4. **Message Queue**: Add Kafka for event streaming
5. **Microservices**: Split ML into separate service

---

## Deployment Architecture

### Development
```
Local Machine
├── Frontend (npm start: localhost:3000)
├── Backend (python app.py: localhost:5000)
└── Database (SQLite: ./instance/inventory.db)
```

### Staging
```
AWS/Render Server
├── Frontend (build/ served via nginx)
├── Backend (gunicorn + flask)
└── Database (MySQL on RDS)
```

### Production
```
Multi-Region
├── Frontend (CloudFront CDN with S3)
├── Backend (ECS/Kubernetes with auto-scaling)
└── Database (RDS Multi-AZ, automated backups)
```

---

## Monitoring & Logging

### Key Metrics
- API response time (target: <200ms)
- Forecast accuracy (R² score)
- Database query performance
- Memory/CPU usage
- Error rates

### Logging Strategy
- Application logs (Flask built-in)
- Database query logs (SQLAlchemy)
- ML model performance logs
- Error tracking (Sentry integration recommended)

---

## Performance Optimization

### Backend Optimization
- Database indexes on frequently queried fields
- Query optimization (avoid N+1 queries)
- Response caching with Redis
- Batch processing for large CSV uploads

### Frontend Optimization
- Code splitting and lazy loading
- Image optimization
- Minification and bundling
- Service workers for offline capability

### ML Optimization
- Model serialization with joblib
- Batch predictions instead of single
- Hyperparameter tuning for accuracy
- Early stopping for LSTM training

---

## Technology Justification

| Component | Choice | Why |
|-----------|--------|-----|
| Framework | Flask | Lightweight, perfect for APIs |
| Database | SQLite (dev) / MySQL (prod) | Simple for MVP, scalable production |
| ORM | SQLAlchemy | Type-safe, migration-friendly |
| ML | scikit-learn | Battle-tested, industry standard |
| Frontend | React | Component reusability, large ecosystem |
| Styling | CSS + Responsive Design | No build step for CSS, lightweight |

---

## Testing Architecture

### Unit Tests
- Test individual functions and models
- Mock external dependencies
- Aim for 80%+ coverage

### Integration Tests
- Test API endpoints with sample data
- Test database operations
- Test ML model training

### E2E Tests
- Test critical user workflows
- Dashboard → Products → Forecast → Analytics

### Performance Tests
- Load testing with Locust
- Stress testing database
- ML model performance benchmarks

---

## Future Architecture Improvements

1. **Microservices**: Separate ML service
2. **Event-Driven**: Message queues for real-time updates
3. **GraphQL**: More efficient data fetching
4. **Machine Learning Ops**: Model versioning and A/B testing
5. **Containerization**: Docker + Kubernetes
6. **CI/CD**: GitHub Actions + automated testing
7. **Monitoring**: Prometheus + Grafana
8. **Security**: OAuth2 + API key management
