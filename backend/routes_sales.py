"""
Sales Data Routes
Endpoints for sales data management and CSV uploads
"""

from flask import Blueprint, request, jsonify
from database import db
from models import Product, SalesData
from datetime import datetime, timedelta
import csv
import io
from werkzeug.utils import secure_filename

# Create blueprint
sales_bp = Blueprint('sales', __name__, url_prefix='/api/sales')


@sales_bp.route('', methods=['GET'])
def get_sales_data():
    """
    Get sales data with optional filters
    Query params: product_id, start_date, end_date, page, per_page
    """
    try:
        query = SalesData.query
        
        # Filter by product
        product_id = request.args.get('product_id', type=int)
        if product_id:
            # Verify product exists
            if not Product.query.get(product_id):
                return jsonify({
                    'status': 'error',
                    'message': f'Product {product_id} not found'
                }), 404
            query = query.filter_by(product_id=product_id)
        
        # Filter by date range
        start_date = request.args.get('start_date')
        if start_date:
            try:
                start = datetime.strptime(start_date, '%Y-%m-%d').date()
                query = query.filter(SalesData.sale_date >= start)
            except ValueError:
                return jsonify({
                    'status': 'error',
                    'message': 'Invalid start_date format. Use YYYY-MM-DD'
                }), 400
        
        end_date = request.args.get('end_date')
        if end_date:
            try:
                end = datetime.strptime(end_date, '%Y-%m-%d').date()
                query = query.filter(SalesData.sale_date <= end)
            except ValueError:
                return jsonify({
                    'status': 'error',
                    'message': 'Invalid end_date format. Use YYYY-MM-DD'
                }), 400
        
        # Sort by date (newest first)
        query = query.order_by(SalesData.sale_date.desc())
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        paginated = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'status': 'success',
            'data': [sale.to_dict() for sale in paginated.items],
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


@sales_bp.route('/<int:sale_id>', methods=['GET'])
def get_sale(sale_id):
    """Get specific sales record"""
    try:
        sale = SalesData.query.get_or_404(sale_id)
        return jsonify({
            'status': 'success',
            'data': sale.to_dict()
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 404


@sales_bp.route('', methods=['POST'])
def create_sales_record():
    """
    Create new sales record
    Required: product_id, sale_date, quantity_sold, revenue
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['product_id', 'sale_date', 'quantity_sold', 'revenue']
        if not all(f in data for f in required):
            return jsonify({
                'status': 'error',
                'message': f'Missing required fields: {required}'
            }), 400
        
        # Verify product exists
        product = Product.query.get(data['product_id'])
        if not product:
            return jsonify({
                'status': 'error',
                'message': f"Product {data['product_id']} not found"
            }), 404
        
        # Parse date
        try:
            sale_date = datetime.strptime(data['sale_date'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({
                'status': 'error',
                'message': 'Invalid date format. Use YYYY-MM-DD'
            }), 400
        
        # Create record
        sale = SalesData(
            product_id=data['product_id'],
            sale_date=sale_date,
            quantity_sold=int(data['quantity_sold']),
            revenue=float(data['revenue']),
            unit_price=data.get('unit_price')
        )
        
        db.session.add(sale)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Sales record created',
            'data': sale.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@sales_bp.route('/upload-csv', methods=['POST'])
def upload_sales_csv():
    """
    Upload and process CSV file with sales data
    Expected columns: sku, sale_date, quantity_sold, revenue
    """
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({
                'status': 'error',
                'message': 'No file provided'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'status': 'error',
                'message': 'No file selected'
            }), 400
        
        # Allowed extensions
        ALLOWED_EXTENSIONS = {'csv', 'txt'}
        if not file.filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS:
            return jsonify({
                'status': 'error',
                'message': 'Only CSV files are allowed'
            }), 400
        
        # Read CSV file
        stream = io.StringIO(file.stream.read().decode('UTF-8'), newline=None)
        csv_reader = csv.DictReader(stream)
        
        if not csv_reader.fieldnames:
            return jsonify({
                'status': 'error',
                'message': 'CSV file is empty'
            }), 400
        
        # Validate required columns
        required_cols = {'sku', 'sale_date', 'quantity_sold', 'revenue'}
        if not required_cols.issubset(set(csv_reader.fieldnames)):
            return jsonify({
                'status': 'error',
                'message': f'CSV must contain columns: {required_cols}',
                'found_columns': list(csv_reader.fieldnames)
            }), 400
        
        # Process rows
        inserted_count = 0
        errors = []
        
        for idx, row in enumerate(csv_reader, start=2):  # Start at 2 (skip header)
            try:
                # Find product by SKU
                product = Product.query.filter_by(sku=row['sku'].strip()).first()
                if not product:
                    errors.append(f"Row {idx}: SKU '{row['sku']}' not found")
                    continue
                
                # Parse date
                sale_date = datetime.strptime(row['sale_date'].strip(), '%Y-%m-%d').date()
                
                # Create sales record
                sale = SalesData(
                    product_id=product.id,
                    sale_date=sale_date,
                    quantity_sold=int(row['quantity_sold']),
                    revenue=float(row['revenue']),
                    unit_price=float(row.get('unit_price', 0)) or None
                )
                
                db.session.add(sale)
                inserted_count += 1
            
            except (ValueError, KeyError) as e:
                errors.append(f"Row {idx}: {str(e)}")
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': f'{inserted_count} records inserted',
            'inserted': inserted_count,
            'errors': errors if errors else None
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@sales_bp.route('/summary', methods=['GET'])
def get_sales_summary():
    """
    Get sales summary statistics
    Query params: start_date, end_date
    """
    try:
        query = SalesData.query
        
        # Date filters
        start_date = request.args.get('start_date')
        if start_date:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(SalesData.sale_date >= start)
        
        end_date = request.args.get('end_date')
        if end_date:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(SalesData.sale_date <= end)
        
        sales = query.all()
        
        total_revenue = sum(s.revenue for s in sales) if sales else 0
        total_quantity = sum(s.quantity_sold for s in sales) if sales else 0
        
        return jsonify({
            'status': 'success',
            'data': {
                'total_revenue': total_revenue,
                'total_quantity': total_quantity,
                'total_records': len(sales),
                'avg_revenue_per_sale': total_revenue / len(sales) if sales else 0,
                'date_range': {
                    'start': start_date or 'N/A',
                    'end': end_date or 'N/A'
                }
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
