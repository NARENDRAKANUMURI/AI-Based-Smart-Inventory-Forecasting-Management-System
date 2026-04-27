#!/usr/bin/env python
"""
Direct database seeding script
Adds sample data without requiring CSV files
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from database import db
from models import Product, SalesData
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    # Clear existing data
    SalesData.query.delete()
    Product.query.delete()
    db.session.commit()
    
    # Create sample products with varying stock levels
    products = [
        # Healthy stock
        Product(name='Laptop Charger', sku='LC-001', description='65W Universal Laptop Charger', 
                current_stock=50, min_stock=20, max_stock=100, reorder_point=25,
                unit_cost=15.00, selling_price=35.00, category='Electronics', is_active=True),
        
        # Low stock (current_stock < reorder_point)
        Product(name='Wireless Mouse', sku='WM-001', description='Bluetooth Wireless Mouse',
                current_stock=15, min_stock=50, max_stock=200, reorder_point=75,
                unit_cost=8.00, selling_price=20.00, category='Electronics', is_active=True),
        
        # Healthy stock
        Product(name='HDMI Cable', sku='HC-001', description='High-Speed HDMI 2.1 Cable',
                current_stock=250, min_stock=100, max_stock=300, reorder_point=150,
                unit_cost=3.00, selling_price=10.00, category='Cables', is_active=True),
        
        # Overstock (current_stock > max_stock)
        Product(name='USB-C Hub', sku='UC-001', description='7-in-1 USB-C Hub Adapter',
                current_stock=150, min_stock=20, max_stock=100, reorder_point=30,
                unit_cost=25.00, selling_price=60.00, category='Electronics', is_active=True),
        
        # Low stock (current_stock < reorder_point)
        Product(name='Monitor Stand', sku='MS-001', description='Adjustable Monitor Stand',
                current_stock=8, min_stock=10, max_stock=60, reorder_point=15,
                unit_cost=40.00, selling_price=100.00, category='Accessories', is_active=True),
        
        # Healthy stock
        Product(name='Keyboard', sku='KB-001', description='Mechanical Gaming Keyboard',
                current_stock=45, min_stock=20, max_stock=100, reorder_point=30,
                unit_cost=50.00, selling_price=120.00, category='Electronics', is_active=True),
    ]
    
    for product in products:
        db.session.add(product)
    
    db.session.commit()
    print(f"✓ Created {len(products)} products")
    
    # Create sample sales data (30 days of data)
    base_date = datetime.utcnow().date() - timedelta(days=30)
    sales_count = 0
    
    for product in products:
        for day_offset in range(30):
            sale_date = base_date + timedelta(days=day_offset)
            # Add 1-5 sales per day per product
            quantity = (day_offset % 5) + 1
            
            sale = SalesData(
                product_id=product.id,
                sale_date=sale_date,
                quantity_sold=quantity,
                revenue=quantity * product.selling_price,
                unit_price=product.selling_price
            )
            db.session.add(sale)
            sales_count += 1
    
    db.session.commit()
    print(f"✓ Created {sales_count} sales records")
    print("✓ Database seeding completed successfully!")
