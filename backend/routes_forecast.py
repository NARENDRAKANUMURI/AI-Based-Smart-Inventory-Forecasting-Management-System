"""
Forecasting Routes
Demand prediction and forecast endpoints
"""

from flask import Blueprint, request, jsonify
from database import db
from models import Product, SalesData, Forecast
from datetime import datetime, timedelta
from ml_forecasting import predict_demand

# Create blueprint
forecast_bp = Blueprint('forecast', __name__, url_prefix='/api/forecast')


@forecast_bp.route('/demand/<int:product_id>', methods=['GET'])
def forecast_demand(product_id):
    """
    Forecast demand for a product
    Query params: days=30, model='linear_regression'
    """
    try:
        # Verify product exists
        product = Product.query.get_or_404(product_id)
        
        # Get parameters
        days = request.args.get('days', 30, type=int)
        model_type = request.args.get('model', 'linear_regression')
        
        # Validate days
        if days < 1 or days > 365:
            return jsonify({
                'status': 'error',
                'message': 'Days must be between 1 and 365'
            }), 400
        
        # Get historical sales data
        sales = SalesData.query.filter_by(product_id=product_id)\
            .order_by(SalesData.sale_date).all()
        
        if len(sales) < 14:
            return jsonify({
                'status': 'error',
                'message': 'Insufficient data for forecasting. Need at least 14 days of sales history'
            }), 400
        
        # Generate forecast
        try:
            forecast_data = predict_demand(
                product_id=product_id,
                sales_data=sales,
                forecast_days=days,
                model_type=model_type
            )
            
            # Save forecast to database
            today = datetime.utcnow().date()
            for pred in forecast_data:
                existing = Forecast.query.filter_by(
                    product_id=product_id,
                    forecast_date=pred['date'],
                    model_type=model_type
                ).first()
                
                if not existing:
                    forecast = Forecast(
                        product_id=product_id,
                        forecast_date=pred['date'],
                        predicted_quantity=pred['predicted_quantity'],
                        confidence_lower=pred.get('confidence_lower'),
                        confidence_upper=pred.get('confidence_upper'),
                        model_type=model_type,
                        accuracy_score=pred.get('accuracy')
                    )
                    db.session.add(forecast)
            
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'data': {
                    'product_id': product_id,
                    'product_name': product.name,
                    'model_type': model_type,
                    'forecast_days': days,
                    'forecasts': forecast_data
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Forecasting error: {str(e)}'
            }), 500
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 404


@forecast_bp.route('/history/<int:product_id>', methods=['GET'])
def get_forecast_history(product_id):
    """Get historical forecasts for a product"""
    try:
        product = Product.query.get_or_404(product_id)
        
        # Query filters
        model_type = request.args.get('model', None)
        limit = request.args.get('limit', 30, type=int)
        
        query = Forecast.query.filter_by(product_id=product_id)
        
        if model_type:
            query = query.filter_by(model_type=model_type)
        
        forecasts = query.order_by(Forecast.forecast_date.desc())\
            .limit(limit).all()
        
        return jsonify({
            'status': 'success',
            'data': {
                'product_id': product_id,
                'product_name': product.name,
                'count': len(forecasts),
                'forecasts': [f.to_dict() for f in forecasts]
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 404


@forecast_bp.route('/all', methods=['GET'])
def forecast_all_products():
    """
    Generate forecasts for all active products
    Query params: days=30, model='linear_regression'
    """
    try:
        days = request.args.get('days', 30, type=int)
        model_type = request.args.get('model', 'linear_regression')
        
        products = Product.query.filter_by(is_active=True).all()
        
        results = {
            'success': [],
            'failed': []
        }
        
        for product in products:
            try:
                sales = SalesData.query.filter_by(product_id=product.id)\
                    .order_by(SalesData.sale_date).all()
                
                if len(sales) < 14:
                    results['failed'].append({
                        'product_id': product.id,
                        'reason': 'Insufficient data (< 14 days)'
                    })
                    continue
                
                forecast_data = predict_demand(
                    product_id=product.id,
                    sales_data=sales,
                    forecast_days=days,
                    model_type=model_type
                )
                
                results['success'].append({
                    'product_id': product.id,
                    'product_name': product.name,
                    'forecast_count': len(forecast_data)
                })
            
            except Exception as e:
                results['failed'].append({
                    'product_id': product.id,
                    'reason': str(e)
                })
        
        return jsonify({
            'status': 'success',
            'data': results,
            'summary': {
                'total_products': len(products),
                'successful': len(results['success']),
                'failed': len(results['failed'])
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
