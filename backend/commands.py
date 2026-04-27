"""
Database Commands
Seed and utility functions for database management
"""

from database import db
from models import Product, SalesData
import csv
from datetime import datetime


def seed_sample_data(app):
    """
    Seed database with sample products and sales data
    """
    with app.app_context():
        # Check if already seeded
        if Product.query.first():
            print("✓ Database already contains products. Skipping seed.")
            return
        
        print("🌱 Seeding database with sample data...")
        
        # Load sample products
        products_map = {}
        try:
            with open('data/sample_products.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    product = Product(
                        name=row['name'],
                        sku=row['sku'],
                        description=row.get('description', ''),
                        current_stock=int(row['current_stock']),
                        min_stock=int(row['min_stock']),
                        max_stock=int(row['max_stock']),
                        reorder_point=int(row['reorder_point']),
                        unit_cost=float(row['unit_cost']),
                        selling_price=float(row['selling_price']),
                        category=row.get('category'),
                        is_active=row.get('is_active', 'True').lower() == 'true'
                    )
                    db.session.add(product)
                    db.session.flush()
                    products_map[row['sku']] = product.id
            
            db.session.commit()
            print(f"✓ Loaded {len(products_map)} products")
        
        except Exception as e:
            print(f"⚠️ Error loading products: {e}")
            db.session.rollback()
            return
        
        # Load sample sales data
        sales_count = 0
        try:
            with open('data/sample_sales_data.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    sku = row['sku'].strip()
                    if sku in products_map:
                        sale = SalesData(
                            product_id=products_map[sku],
                            sale_date=datetime.strptime(row['sale_date'], '%Y-%m-%d').date(),
                            quantity_sold=int(row['quantity_sold']),
                            revenue=float(row['revenue']),
                            unit_price=float(row.get('unit_price', 0)) or None
                        )
                        db.session.add(sale)
                        sales_count += 1
            
            db.session.commit()
            print(f"✓ Loaded {sales_count} sales records")
            print("✓ Database seeding completed successfully!")
        
        except Exception as e:
            print(f"⚠️ Error loading sales data: {e}")
            db.session.rollback()
