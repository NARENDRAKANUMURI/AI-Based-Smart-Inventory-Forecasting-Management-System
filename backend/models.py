"""
Product Model
Represents inventory products
"""

from database import db
from datetime import datetime
from sqlalchemy.dialects.sqlite import JSON


class Product(db.Model):
    """
    Product Model
    Stores product information and inventory details
    """
    __tablename__ = 'products'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # Product Information
    name = db.Column(db.String(255), nullable=False, index=True)
    sku = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    
    # Inventory Management
    current_stock = db.Column(db.Integer, default=0, nullable=False)
    min_stock = db.Column(db.Integer, default=10, nullable=False)
    max_stock = db.Column(db.Integer, default=100, nullable=False)
    reorder_point = db.Column(db.Integer, default=20, nullable=False)
    
    # Cost & Pricing
    unit_cost = db.Column(db.Float, nullable=False)
    selling_price = db.Column(db.Float, nullable=False)
    
    # Status
    category = db.Column(db.String(100), nullable=True, index=True)
    is_active = db.Column(db.Boolean, default=True, index=True)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    sales_data = db.relationship('SalesData', backref='product', lazy='dynamic', cascade='all, delete-orphan')
    forecasts = db.relationship('Forecast', backref='product', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Product {self.sku}: {self.name}>'
    
    def to_dict(self):
        """Convert product to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'sku': self.sku,
            'description': self.description,
            'current_stock': self.current_stock,
            'min_stock': self.min_stock,
            'max_stock': self.max_stock,
            'reorder_point': self.reorder_point,
            'unit_cost': self.unit_cost,
            'selling_price': self.selling_price,
            'category': self.category,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }
    
    @staticmethod
    def is_low_stock(product):
        """Check if product has low stock"""
        return product.current_stock < product.reorder_point
    
    @staticmethod
    def is_overstock(product):
        """Check if product has excess stock"""
        return product.current_stock > product.max_stock


class SalesData(db.Model):
    """
    Sales Data Model
    Stores daily/periodic sales information for forecasting
    """
    __tablename__ = 'sales_data'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # Foreign Key
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False, index=True)
    
    # Sales Information
    sale_date = db.Column(db.Date, nullable=False, index=True)
    quantity_sold = db.Column(db.Integer, nullable=False)
    revenue = db.Column(db.Float, nullable=False)
    
    # Optional: Additional metrics
    unit_price = db.Column(db.Float, nullable=True)  # Price at time of sale
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<SalesData Product {self.product_id}: {self.sale_date}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'product_id': self.product_id,
            'sale_date': self.sale_date.isoformat(),
            'quantity_sold': self.quantity_sold,
            'revenue': self.revenue,
            'unit_price': self.unit_price,
            'created_at': self.created_at.isoformat(),
        }


class Forecast(db.Model):
    """
    Forecast Model
    Stores demand predictions and model metadata
    """
    __tablename__ = 'forecasts'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # Foreign Key
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False, index=True)
    
    # Forecast Details
    forecast_date = db.Column(db.Date, nullable=False, index=True)
    predicted_quantity = db.Column(db.Float, nullable=False)
    confidence_lower = db.Column(db.Float, nullable=True)  # 95% CI lower bound
    confidence_upper = db.Column(db.Float, nullable=True)  # 95% CI upper bound
    
    # Model Information
    model_type = db.Column(db.String(50), nullable=False)  # 'linear_regression', 'arima', 'lstm'
    model_version = db.Column(db.String(50), nullable=True)
    accuracy_score = db.Column(db.Float, nullable=True)  # R² score or similar
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<Forecast Product {self.product_id}: {self.forecast_date}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'product_id': self.product_id,
            'forecast_date': self.forecast_date.isoformat(),
            'predicted_quantity': self.predicted_quantity,
            'confidence_lower': self.confidence_lower,
            'confidence_upper': self.confidence_upper,
            'model_type': self.model_type,
            'accuracy_score': self.accuracy_score,
            'created_at': self.created_at.isoformat(),
        }
