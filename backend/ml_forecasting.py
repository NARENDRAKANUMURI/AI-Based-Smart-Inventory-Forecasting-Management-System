"""
Machine Learning Forecasting Module
Linear Regression, ARIMA, and LSTM models for demand forecasting
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import joblib
import os
import warnings

warnings.filterwarnings('ignore')


class DemandForecaster:
    """Base forecaster class with common methods"""
    
    def __init__(self, product_id):
        self.product_id = product_id
        self.model = None
        self.scaler = None
        self.metrics = {}
    
    @staticmethod
    def prepare_data(sales_data):
        """
        Prepare sales data for modeling
        
        Args:
            sales_data: List of SalesData objects
        
        Returns:
            dates: List of dates
            quantities: List of quantities sold
        """
        dates = []
        quantities = []
        
        for sale in sorted(sales_data, key=lambda s: s.sale_date):
            dates.append(sale.sale_date)
            quantities.append(sale.quantity_sold)
        
        return dates, quantities
    
    @staticmethod
    def fill_missing_dates(dates, quantities):
        """
        Fill missing dates with 0 quantity (for days with no sales)
        Creates continuous time series
        """
        date_range = pd.date_range(start=dates[0], end=dates[-1], freq='D')
        date_qty_dict = dict(zip(dates, quantities))
        
        filled_dates = []
        filled_quantities = []
        
        for date in date_range:
            filled_dates.append(date.date())
            filled_quantities.append(date_qty_dict.get(date.date(), 0))
        
        return filled_dates, filled_quantities
    
    def evaluate(self, y_true, y_pred):
        """Calculate model evaluation metrics"""
        self.metrics['r2_score'] = r2_score(y_true, y_pred)
        self.metrics['mae'] = mean_absolute_error(y_true, y_pred)
        self.metrics['rmse'] = np.sqrt(mean_squared_error(y_true, y_pred))
        
        return self.metrics


class LinearRegressionForecaster(DemandForecaster):
    """Linear Regression based forecaster"""
    
    def train(self, sales_data):
        """
        Train linear regression model
        
        Args:
            sales_data: List of SalesData objects
        
        Returns:
            self
        """
        dates, quantities = self.prepare_data(sales_data)
        dates, quantities = self.fill_missing_dates(dates, quantities)
        
        # Convert dates to numeric features
        X = np.array([(d - dates[0]).days for d in dates]).reshape(-1, 1)
        y = np.array(quantities)
        
        # Train model
        self.model = LinearRegression()
        self.model.fit(X, y)
        
        # Evaluate on training data
        predictions = self.model.predict(X)
        self.evaluate(y, predictions)
        
        return self
    
    def predict(self, forecast_days):
        """
        Predict demand for future days
        
        Args:
            forecast_days: Number of days to forecast
        
        Returns:
            List of predictions with confidence intervals
        """
        if self.model is None:
            raise ValueError("Model must be trained first")
        
        predictions = []
        
        # Assuming training started from day 0
        for i in range(1, forecast_days + 1):
            pred_qty = self.model.predict([[i]])[0]
            pred_qty = max(0, pred_qty)  # Ensure non-negative
            
            # Simple confidence interval (±20% of prediction)
            confidence_lower = pred_qty * 0.8
            confidence_upper = pred_qty * 1.2
            
            predictions.append({
                'date': (datetime.utcnow().date() + timedelta(days=i)),
                'predicted_quantity': round(pred_qty, 2),
                'confidence_lower': round(confidence_lower, 2),
                'confidence_upper': round(confidence_upper, 2),
                'accuracy': self.metrics.get('r2_score', 0)
            })
        
        return predictions


class ARIMAForecaster(DemandForecaster):
    """ARIMA (AutoRegressive Integrated Moving Average) forecaster"""
    
    def __init__(self, product_id, order=(1, 1, 1)):
        super().__init__(product_id)
        self.order = order
        self.arima_model = None
        
        try:
            from statsmodels.tsa.arima.model import ARIMA
            self.ARIMA = ARIMA
        except ImportError:
            print("⚠️ statsmodels not installed. Install with: pip install statsmodels")
            self.ARIMA = None
    
    def train(self, sales_data):
        """Train ARIMA model"""
        if self.ARIMA is None:
            raise ImportError("statsmodels is required for ARIMA")
        
        dates, quantities = self.prepare_data(sales_data)
        dates, quantities = self.fill_missing_dates(dates, quantities)
        
        y = np.array(quantities)
        
        try:
            self.arima_model = self.ARIMA(y, order=self.order)
            self.arima_model = self.arima_model.fit()
            
            # Get in-sample predictions for evaluation
            predictions = self.arima_model.fittedvalues
            self.evaluate(y[-len(predictions):], predictions)
        
        except Exception as e:
            print(f"⚠️ ARIMA training error: {e}")
            # Fallback to linear regression
            self.model = LinearRegression()
        
        return self
    
    def predict(self, forecast_days):
        """Predict using ARIMA"""
        if self.arima_model is None:
            raise ValueError("Model must be trained first")
        
        try:
            forecast = self.arima_model.get_forecast(steps=forecast_days)
            predictions_values = forecast.predicted_mean
            confidence_int = forecast.conf_int(alpha=0.05)  # 95% confidence
            
            predictions = []
            for i in range(forecast_days):
                pred_qty = max(0, predictions_values.iloc[i])
                lower = max(0, confidence_int.iloc[i, 0])
                upper = confidence_int.iloc[i, 1]
                
                predictions.append({
                    'date': (datetime.utcnow().date() + timedelta(days=i+1)),
                    'predicted_quantity': round(pred_qty, 2),
                    'confidence_lower': round(lower, 2),
                    'confidence_upper': round(upper, 2),
                    'accuracy': self.metrics.get('r2_score', 0)
                })
            
            return predictions
        
        except Exception as e:
            print(f"⚠️ ARIMA prediction error: {e}")
            return []


def predict_demand(product_id, sales_data, forecast_days=30, model_type='linear_regression'):
    """
    Generate demand forecast
    
    Args:
        product_id: Product ID
        sales_data: List of SalesData objects
        forecast_days: Days to forecast
        model_type: 'linear_regression', 'arima'
    
    Returns:
        List of predictions
    """
    
    if model_type == 'linear_regression':
        forecaster = LinearRegressionForecaster(product_id)
        forecaster.train(sales_data)
        predictions = forecaster.predict(forecast_days)
    
    elif model_type == 'arima':
        try:
            forecaster = ARIMAForecaster(product_id)
            forecaster.train(sales_data)
            predictions = forecaster.predict(forecast_days)
        except Exception as e:
            print(f"⚠️ ARIMA failed, falling back to Linear Regression: {e}")
            forecaster = LinearRegressionForecaster(product_id)
            forecaster.train(sales_data)
            predictions = forecaster.predict(forecast_days)
    
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    return predictions


def generate_forecast_summary(forecasts):
    """
    Generate summary statistics from forecasts
    """
    if not forecasts:
        return {}
    
    quantities = [f['predicted_quantity'] for f in forecasts]
    
    return {
        'total_predicted': sum(quantities),
        'average_daily': np.mean(quantities),
        'max_day_quantity': max(quantities),
        'min_day_quantity': min(quantities),
        'std_deviation': np.std(quantities)
    }
