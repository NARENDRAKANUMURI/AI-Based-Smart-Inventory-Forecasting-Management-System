"""
Product Routes
CRUD endpoints for product management
"""

from flask import Blueprint, request, jsonify
from database import db
from models import Product
from sqlalchemy import and_, or_

# Create blueprint
products_bp = Blueprint('products', __name__, url_prefix='/api/products')


@products_bp.route('', methods=['GET'])
def get_products():
    """
    Get all products with optional filtering
    Query params: category, is_active, search
    """
    try:
        query = Product.query
        
        # Filter by category
        category = request.args.get('category')
        if category:
            query = query.filter_by(category=category)
        
        # Filter by active status
        is_active = request.args.get('is_active')
        if is_active is not None:
            query = query.filter_by(is_active=is_active.lower() == 'true')
        
        # Search by name or SKU
        search = request.args.get('search')
        if search:
            query = query.filter(or_(
                Product.name.ilike(f'%{search}%'),
                Product.sku.ilike(f'%{search}%')
            ))
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        paginated = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'status': 'success',
            'data': [product.to_dict() for product in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@products_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get specific product by ID"""
    try:
        product = Product.query.get_or_404(product_id)
        return jsonify({
            'status': 'success',
            'data': product.to_dict()
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 404


@products_bp.route('', methods=['POST'])
def create_product():
    """
    Create new product
    Required fields: name, sku, unit_cost, selling_price
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'sku', 'unit_cost', 'selling_price']
        if not all(field in data for field in required_fields):
            return jsonify({
                'status': 'error',
                'message': f'Missing required fields: {required_fields}'
            }), 400
        
        # Check if SKU already exists
        if Product.query.filter_by(sku=data['sku']).first():
            return jsonify({
                'status': 'error',
                'message': f"SKU '{data['sku']}' already exists"
            }), 409
        
        # Create new product
        product = Product(
            name=data['name'],
            sku=data['sku'],
            description=data.get('description'),
            current_stock=data.get('current_stock', 0),
            min_stock=data.get('min_stock', 10),
            max_stock=data.get('max_stock', 100),
            reorder_point=data.get('reorder_point', 20),
            unit_cost=float(data['unit_cost']),
            selling_price=float(data['selling_price']),
            category=data.get('category'),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(product)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Product created successfully',
            'data': product.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@products_bp.route('/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """Update product details"""
    try:
        product = Product.query.get_or_404(product_id)
        data = request.get_json()
        
        # Update allowed fields
        allowed_fields = [
            'name', 'description', 'current_stock', 'min_stock', 
            'max_stock', 'reorder_point', 'unit_cost', 'selling_price', 
            'category', 'is_active'
        ]
        
        for field in allowed_fields:
            if field in data:
                setattr(product, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Product updated successfully',
            'data': product.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@products_bp.route('/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete product"""
    try:
        product = Product.query.get_or_404(product_id)
        
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Product deleted successfully'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@products_bp.route('/stock-status', methods=['GET'])
def get_stock_status():
    """
    Get stock status summary
    Returns: low_stock, overstock, healthy_stock counts
    """
    try:
        products = Product.query.filter_by(is_active=True).all()
        
        status = {
            'low_stock': [p.to_dict() for p in products if Product.is_low_stock(p)],
            'overstock': [p.to_dict() for p in products if Product.is_overstock(p)],
            'healthy': len(products) - len([p for p in products if Product.is_low_stock(p) or Product.is_overstock(p)])
        }
        
        return jsonify({
            'status': 'success',
            'data': status
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
