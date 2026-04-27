"""
Insights & Analytics Routes
Business intelligence endpoints
"""

from flask import Blueprint, request, jsonify
from database import db
from models import Product, SalesData
from datetime import datetime, timedelta
from sqlalchemy import func

# Create blueprint
insights_bp = Blueprint('insights', __name__, url_prefix='/api/insights')


@insights_bp.route('/top-products', methods=['GET'])
def get_top_products():
    """
    Get top-selling products
    Query params: days=30, limit=10
    """
    try:
        days = request.args.get('days', 30, type=int)
        limit = request.args.get('limit', 10, type=int)
        
        # Calculate date range
        start_date = datetime.utcnow().date() - timedelta(days=days)
        
        # Query top products by quantity
        top_products = db.session.query(
            Product.id,
            Product.name,
            Product.sku,
            func.sum(SalesData.quantity_sold).label('total_quantity'),
            func.sum(SalesData.revenue).label('total_revenue'),
            func.count(SalesData.id).label('sale_count')
        ).join(SalesData).filter(
            SalesData.sale_date >= start_date
        ).group_by(Product.id).order_by(
            func.sum(SalesData.quantity_sold).desc()
        ).limit(limit).all()
        
        data = [{
            'product_id': p[0],
            'name': p[1],
            'sku': p[2],
            'total_quantity': p[3],
            'total_revenue': p[4],
            'sale_count': p[5],
            'avg_sale_value': p[4] / p[5] if p[5] > 0 else 0
        } for p in top_products]
        
        return jsonify({
            'status': 'success',
            'data': {
                'period_days': days,
                'products': data
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@insights_bp.route('/dead-stock', methods=['GET'])
def get_dead_stock():
    """
    Get products with no sales in recent period
    Query params: days=60
    """
    try:
        days = request.args.get('days', 60, type=int)
        start_date = datetime.utcnow().date() - timedelta(days=days)
        
        # Get all active products
        all_products = Product.query.filter_by(is_active=True).all()
        
        # Get products with recent sales
        products_with_sales = db.session.query(Product.id).join(
            SalesData
        ).filter(SalesData.sale_date >= start_date).distinct().all()
        
        sold_ids = set(p[0] for p in products_with_sales)
        
        # Dead stock = no sales in period but stock exists
        dead_stock = [
            p.to_dict() for p in all_products 
            if p.id not in sold_ids and p.current_stock > 0
        ]
        
        return jsonify({
            'status': 'success',
            'data': {
                'period_days': days,
                'dead_stock_count': len(dead_stock),
                'products': dead_stock
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@insights_bp.route('/inventory-value', methods=['GET'])
def get_inventory_value():
    """Calculate total inventory value and breakdown by category"""
    try:
        products = Product.query.filter_by(is_active=True).all()
        
        total_value = sum(p.current_stock * p.unit_cost for p in products)
        
        # Breakdown by category
        by_category = {}
        for p in products:
            cat = p.category or 'Uncategorized'
            if cat not in by_category:
                by_category[cat] = {
                    'value': 0,
                    'quantity': 0,
                    'product_count': 0
                }
            by_category[cat]['value'] += p.current_stock * p.unit_cost
            by_category[cat]['quantity'] += p.current_stock
            by_category[cat]['product_count'] += 1
        
        return jsonify({
            'status': 'success',
            'data': {
                'total_inventory_value': total_value,
                'total_quantity': sum(p.current_stock for p in products),
                'product_count': len(products),
                'by_category': by_category
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@insights_bp.route('/sales-trend', methods=['GET'])
def get_sales_trend():
    """
    Get daily sales trend
    Query params: days=30, product_id (optional)
    """
    try:
        days = request.args.get('days', 30, type=int)
        product_id = request.args.get('product_id', type=int)
        
        start_date = datetime.utcnow().date() - timedelta(days=days)
        
        query = SalesData.query.filter(
            SalesData.sale_date >= start_date
        )
        
        if product_id:
            if not Product.query.get(product_id):
                return jsonify({
                    'status': 'error',
                    'message': f'Product {product_id} not found'
                }), 404
            query = query.filter_by(product_id=product_id)
        
        # Group by date
        daily_sales = db.session.query(
            SalesData.sale_date,
            func.sum(SalesData.quantity_sold).label('quantity'),
            func.sum(SalesData.revenue).label('revenue'),
            func.count(SalesData.id).label('transactions')
        ).filter(SalesData.sale_date >= start_date)
        
        if product_id:
            daily_sales = daily_sales.filter_by(product_id=product_id)
        
        daily_sales = daily_sales.group_by(
            SalesData.sale_date
        ).order_by(SalesData.sale_date).all()
        
        data = [{
            'date': str(s[0]),
            'quantity': s[1],
            'revenue': s[2],
            'transactions': s[3]
        } for s in daily_sales]
        
        return jsonify({
            'status': 'success',
            'data': {
                'period_days': days,
                'product_id': product_id,
                'trend': data
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@insights_bp.route('/recommended-reorder/<int:product_id>', methods=['GET'])
def get_reorder_recommendation(product_id):
    """
    Get recommended reorder quantity
    Based on: average demand, lead time, safety stock
    """
    try:
        product = Product.query.get_or_404(product_id)
        
        # Get last 30 days average daily sales
        start_date = datetime.utcnow().date() - timedelta(days=30)
        sales = SalesData.query.filter_by(product_id=product_id)\
            .filter(SalesData.sale_date >= start_date).all()
        
        if not sales:
            return jsonify({
                'status': 'error',
                'message': 'Insufficient sales data'
            }), 400
        
        avg_daily_demand = sum(s.quantity_sold for s in sales) / 30
        
        # Assume lead time of 7 days (configurable)
        lead_time = request.args.get('lead_time', 7, type=int)
        
        # Reorder point = (avg daily demand × lead time) + safety stock
        reorder_point = (avg_daily_demand * lead_time) + (avg_daily_demand * 5)
        
        # Economic order quantity (EOQ) approximation
        # EOQ = sqrt((2DS) / H)
        # D = annual demand, S = order cost, H = holding cost
        annual_demand = avg_daily_demand * 365
        order_cost = 50  # Approximate
        holding_cost = product.unit_cost * 0.2  # 20% of product cost
        
        eoq = ((2 * annual_demand * order_cost) / holding_cost) ** 0.5 if holding_cost > 0 else 0
        
        return jsonify({
            'status': 'success',
            'data': {
                'product_id': product_id,
                'product_name': product.name,
                'current_stock': product.current_stock,
                'avg_daily_demand': avg_daily_demand,
                'recommended_reorder_point': int(reorder_point),
                'recommended_order_quantity': int(eoq),
                'lead_time_days': lead_time,
                'is_low_stock': Product.is_low_stock(product)
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 404
