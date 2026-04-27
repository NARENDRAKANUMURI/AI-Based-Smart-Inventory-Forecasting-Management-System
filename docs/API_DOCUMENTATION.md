# API Documentation

## Base URL
```
http://localhost:5000/api
```

## Headers Required
```
Content-Type: application/json
```

## Response Format
All responses follow this format:
```json
{
  "status": "success|error",
  "message": "Human readable message",
  "data": {}
}
```

---

## Endpoints

### Products

#### GET /products
List all products with pagination and filtering

**Parameters:**
- `page` (int): Page number (default: 1)
- `per_page` (int): Items per page (default: 20)
- `category` (string): Filter by category
- `is_active` (boolean): Filter by active status
- `search` (string): Search by name or SKU

**Response:**
```json
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "name": "Product Name",
      "sku": "SKU001",
      "current_stock": 50,
      "min_stock": 10,
      "max_stock": 100,
      "unit_cost": 10.00,
      "selling_price": 20.00,
      "category": "Electronics"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 150,
    "pages": 8
  }
}
```

#### POST /products
Create a new product

**Body:**
```json
{
  "name": "Product Name",
  "sku": "SKU001",
  "description": "Optional description",
  "current_stock": 50,
  "min_stock": 10,
  "max_stock": 100,
  "reorder_point": 20,
  "unit_cost": 10.00,
  "selling_price": 20.00,
  "category": "Electronics"
}
```

#### PUT /products/:id
Update product

**Body:** (same fields as POST)

#### DELETE /products/:id
Delete product

#### GET /products/stock-status
Get stock status summary

**Response:**
```json
{
  "status": "success",
  "data": {
    "low_stock": [...],
    "overstock": [...],
    "healthy": 45
  }
}
```

---

### Sales Data

#### GET /sales
Get sales records

**Parameters:**
- `product_id` (int): Filter by product
- `start_date` (string): YYYY-MM-DD format
- `end_date` (string): YYYY-MM-DD format
- `page` (int): Page number
- `per_page` (int): Items per page

#### POST /sales
Create sales record

**Body:**
```json
{
  "product_id": 1,
  "sale_date": "2024-01-15",
  "quantity_sold": 10,
  "revenue": 200.00,
  "unit_price": 20.00
}
```

#### POST /sales/upload-csv
Upload CSV file with sales data

**Form Data:**
- `file`: CSV file

**CSV Format:**
```
sku,sale_date,quantity_sold,revenue,unit_price
SKU001,2024-01-15,10,200.00,20.00
```

#### GET /sales/summary
Get sales summary statistics

**Parameters:**
- `start_date` (string): YYYY-MM-DD
- `end_date` (string): YYYY-MM-DD

---

### Forecasting

#### GET /forecast/demand/:product_id
Generate demand forecast

**Parameters:**
- `days` (int): Forecast period (1-365, default: 30)
- `model` (string): Model type - 'linear_regression', 'arima' (default: 'linear_regression')

**Response:**
```json
{
  "status": "success",
  "data": {
    "product_id": 1,
    "product_name": "Product Name",
    "model_type": "linear_regression",
    "forecast_days": 30,
    "forecasts": [
      {
        "date": "2024-02-15",
        "predicted_quantity": 25.5,
        "confidence_lower": 20.4,
        "confidence_upper": 30.6,
        "accuracy": 0.78
      }
    ]
  }
}
```

#### GET /forecast/history/:product_id
Get historical forecasts

**Parameters:**
- `model` (string): Filter by model type
- `limit` (int): Number of records (default: 30)

#### POST /forecast/all
Generate forecasts for all active products

**Parameters:**
- `days` (int): Forecast period (default: 30)
- `model` (string): Model type (default: 'linear_regression')

---

### Insights

#### GET /insights/top-products
Top selling products

**Parameters:**
- `days` (int): Period in days (default: 30)
- `limit` (int): Number of products (default: 10)

**Response:**
```json
{
  "status": "success",
  "data": {
    "period_days": 30,
    "products": [
      {
        "product_id": 1,
        "name": "Product Name",
        "sku": "SKU001",
        "total_quantity": 150,
        "total_revenue": 3000.00,
        "sale_count": 25,
        "avg_sale_value": 120.00
      }
    ]
  }
}
```

#### GET /insights/dead-stock
Products with no recent sales

**Parameters:**
- `days` (int): Period to check (default: 60)

#### GET /insights/inventory-value
Total inventory value and breakdown

#### GET /insights/sales-trend
Daily sales trends

**Parameters:**
- `days` (int): Period (default: 30)
- `product_id` (int): Optional - specific product

#### GET /insights/recommended-reorder/:product_id
Reorder recommendations

**Parameters:**
- `lead_time` (int): Lead time in days (default: 7)

**Response:**
```json
{
  "status": "success",
  "data": {
    "product_id": 1,
    "current_stock": 50,
    "avg_daily_demand": 5.2,
    "recommended_reorder_point": 56,
    "recommended_order_quantity": 120,
    "is_low_stock": false
  }
}
```

---

### System

#### GET /health
Health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00",
  "service": "AI Inventory Forecasting System",
  "version": "1.0.0"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "status": "error",
  "message": "Bad request",
  "error": "Validation error details"
}
```

### 404 Not Found
```json
{
  "status": "error",
  "message": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "status": "error",
  "message": "Internal server error",
  "error": "Error details"
}
```

---

## cURL Examples

### Create Product
```bash
curl -X POST http://localhost:5000/api/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop Charger",
    "sku": "SKU001",
    "unit_cost": 8.50,
    "selling_price": 19.99
  }'
```

### Upload Sales CSV
```bash
curl -X POST http://localhost:5000/api/sales/upload-csv \
  -F "file=@sales_data.csv"
```

### Get Forecast
```bash
curl "http://localhost:5000/api/forecast/demand/1?days=30&model=linear_regression"
```

### Get Top Products
```bash
curl "http://localhost:5000/api/insights/top-products?days=30&limit=10"
```

---

## Rate Limiting
Currently no rate limiting. Add for production deployment.

## Authentication
Implement JWT tokens for production deployment.

## CORS
Enabled for localhost:3000 in development. Configure for production domains.
