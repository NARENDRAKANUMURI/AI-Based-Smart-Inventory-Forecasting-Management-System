# QUICK START GUIDE

## 🚀 Get Up & Running in 10 Minutes

### Prerequisites
- Python 3.8+ installed
- Node.js 14+ installed  
- Git installed

---

## Step 1: Clone & Navigate (1 minute)

```bash
# Clone the repository
git clone https://github.com/yourusername/AI-Inventory-System.git
cd AI-Inventory-System
```

---

## Step 2: Backend Setup (4 minutes)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database with sample data
python
>>> from app import create_app
>>> from commands import seed_sample_data
>>> app = create_app()
>>> seed_sample_data(app)
>>> exit()

# Start backend server
python app.py
```

**Expected Output:**
```
✓ Database tables created successfully!
✓ All blueprints registered successfully!
🚀 AI-Based Smart Inventory Forecasting System
======================================================
Starting Flask server...
📍 Server running at: http://localhost:5000
✓ Press CTRL+C to stop the server
```

---

## Step 3: Frontend Setup (3 minutes)

**In a new terminal:**

```bash
# Navigate to frontend
cd frontend

# Install dependencies (takes 1-2 minutes)
npm install

# Start development server
npm start
```

**Expected Output:**
```
On Your Network: http://192.x.x.x:3000
Local: http://localhost:3000
```

---

## Step 4: Access the Application (2 minutes)

### Frontend
- Open browser to: **http://localhost:3000**
- You should see the dashboard with sample data!

### Backend API
- Test health: **http://localhost:5000/api/health**
- API Docs: See [API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)

---

## First Time Setup Checklist

- [ ] Backend terminal shows "Server running at http://localhost:5000"
- [ ] Frontend terminal shows "Local: http://localhost:3000"
- [ ] Dashboard displays 15 products
- [ ] Dashboard shows 4 stat cards (Products, Low Stock, Overstock, Inventory Value)
- [ ] No errors in browser console (F12)

---

## Common First Tasks

### 1️⃣ View Sample Data
1. Click "Dashboard" in navigation
2. Observe 15 products loaded with sample sales data
3. See alerts for low stock items

### 2️⃣ Create a New Product
1. Go to "Products" page
2. Click "+ Add Product"
3. Fill in form:
   - Name: "Test Product"
   - SKU: "TEST001"
   - Unit Cost: 10.00
   - Selling Price: 25.00
4. Click "Create"

### 3️⃣ Generate Forecast
1. Go to Dashboard
2. Click "Generate Forecast"
3. Select a product
4. Choose forecast period (30 days)
5. View predictions with confidence intervals

### 4️⃣ View Analytics
1. Go to "Analytics"
2. Browse tabs:
   - Top Selling Products
   - Dead Stock
   - Sales Trends

---

## File Structure Overview

```
AI-Inventory-System/
├── backend/              # Flask API
│   ├── app.py           # Main app file
│   ├── models.py        # Database models
│   ├── routes_*.py      # API endpoints
│   └── ml_forecasting.py # ML models
├── frontend/            # React UI
│   ├── src/
│   │   ├── pages/       # Dashboard, Products, Analytics
│   │   ├── services/    # API calls
│   │   └── components/  # Reusable components
│   └── package.json
├── data/                # Sample data
│   ├── sample_products.csv
│   └── sample_sales_data.csv
└── docs/                # Documentation
    ├── README.md
    ├── API_DOCUMENTATION.md
    └── DEPLOYMENT.md
```

---

## Troubleshooting

### "Address already in use" Error
```bash
# Backend (port 5000 in use)
# On Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Mac/Linux:
lsof -i :5000
kill -9 <PID>
```

### "Module not found" Error
```bash
# Make sure virtual environment is activated
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Frontend Blank Page
1. Open browser DevTools (F12)
2. Check Console tab for errors
3. Verify API URL: Should be `http://localhost:5000/api`
4. Check Network tab to see API calls

### Database Already Exists
```bash
# Delete old database and recreate
rm backend/instance/inventory.db
python
>>> from commands import seed_sample_data
>>> from app import create_app
>>> seed_sample_data(create_app())
```

---

## Next Steps

### 🔧 Customize
- Modify sample data in `data/` folder
- Change min/max stock thresholds in Products
- Adjust forecast parameters

### 📊 Explore Features
- Upload your own sales data (CSV)
- Test different ML models
- Compare forecasting accuracy

### 🚀 Deploy
- See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for production setup
- Deploy to Render, AWS, or Heroku

### 📚 Learn More
- Read [ARCHITECTURE.md](docs/ARCHITECTURE.md) for system design
- Review [ML_MODELS.md](docs/ML_MODELS.md) for ML details
- Check [API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) for API reference

---

## Quick Reference

| Action | Command |
|--------|---------|
| **Start Backend** | `cd backend && source venv/bin/activate && python app.py` |
| **Start Frontend** | `cd frontend && npm start` |
| **Stop Servers** | Ctrl+C in both terminals |
| **Load Sample Data** | See Backend Setup section |
| **View Logs** | Backend terminal shows in real-time |
| **Test API** | `curl http://localhost:5000/api/health` |

---

## Sample API Calls

### Get All Products
```bash
curl http://localhost:5000/api/products
```

### Create Product
```bash
curl -X POST http://localhost:5000/api/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Product",
    "sku": "SKU999",
    "unit_cost": 10,
    "selling_price": 20
  }'
```

### Generate Forecast
```bash
curl "http://localhost:5000/api/forecast/demand/1?days=30&model=linear_regression"
```

---

## Tips & Tricks

💡 **Tip 1**: Keep browser DevTools open (F12) while developing
- Console shows API errors
- Network tab shows requests

💡 **Tip 2**: Use Postman or Insomnia for API testing
- Better than curl for complex requests
- Save requests for reuse

💡 **Tip 3**: Monitor Flask logs
- Backend prints helpful debug info
- Check for SQL errors and warnings

💡 **Tip 4**: Use browser React DevTools extension
- Inspect component state
- Debug rendering issues

---

## Video Walkthrough (Optional)

[Link to demo video showing UI walkthrough]

---

## Need Help?

- 📖 Read the [README.md](README.md)
- 🔍 Check [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 📞 Create an issue on GitHub
- 💬 Start a discussion

---

**You're all set! 🎉 Start exploring the application.**

Make your first product → Generate a forecast → Watch the magic happen! ✨
