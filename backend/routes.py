"""
Routes Module
Centralizes all blueprint imports
"""

from routes_products import products_bp
from routes_sales import sales_bp
from routes_forecast import forecast_bp
from routes_insights import insights_bp

__all__ = ['products_bp', 'sales_bp', 'forecast_bp', 'insights_bp']
