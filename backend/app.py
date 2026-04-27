"""
Main Flask Application
AI-Based Smart Inventory Forecasting & Management System
"""

from flask import Flask, jsonify
from flask_cors import CORS
from config import get_config
from database import db, init_db
from datetime import datetime
import os

def create_app(config_name=None):
    """
    Application Factory Function
    Creates and configures Flask app
    """
    # Create Flask app instance
    app = Flask(__name__, instance_relative_config=True)
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app.config.from_object(get_config())
    
    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass
    
    # Initialize CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Initialize database
    init_db(app)
    
    # Register blueprints (API routes)
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register CLI commands
    register_cli_commands(app)
    
    # Register health check
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """API health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'service': 'AI Inventory Forecasting System',
            'version': '1.0.0'
        }), 200
    
    return app


def register_blueprints(app):
    """Register Flask blueprints"""
    try:
        from routes_products import products_bp
        from routes_sales import sales_bp
        from routes_forecast import forecast_bp
        from routes_insights import insights_bp
        
        app.register_blueprint(products_bp)
        app.register_blueprint(sales_bp)
        app.register_blueprint(forecast_bp)
        app.register_blueprint(insights_bp)
        
        print("✓ All blueprints registered successfully!")
    except Exception as e:
        print(f"⚠️ Error registering blueprints: {e}")


def register_error_handlers(app):
    """Register error handlers"""
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'status': 'error',
            'message': 'Bad request',
            'error': str(error)
        }), 400
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'status': 'error',
            'message': 'Resource not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': 'Internal server error',
            'error': str(error)
        }), 500
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'status': 'error',
            'message': 'Forbidden'
        }), 403


def register_cli_commands(app):
    """Register custom CLI commands"""
    
    @app.cli.command()
    def init_db_cmd():
        """Initialize database"""
        from database import init_db
        init_db(app)
        print("✓ Database initialized!")
    
    @app.cli.command()
    def seed_db():
        """Seed database with sample data"""
        from commands import seed_sample_data
        seed_sample_data(app)
    
    @app.cli.command()
    def reset_db_cmd():
        """Reset database (WARNING: Deletes all data)"""
        try:
            if input("⚠️  Are you sure you want to delete all data? (yes/no): ").lower() == 'yes':
                from database import reset_db
                reset_db(app)
        except Exception as e:
            print(f"Error: {e}")


if __name__ == '__main__':
    app = create_app()
    print("\n" + "="*60)
    print("🚀 AI-Based Smart Inventory Forecasting System")
    print("="*60)
    print("Starting Flask server...")
    print("📍 Server running at: http://localhost:5000")
    print("📚 API Documentation: http://localhost:5000/api/docs")
    print("✓ Press CTRL+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
