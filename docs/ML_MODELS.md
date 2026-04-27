# Machine Learning Models

## Overview

This system implements three different demand forecasting models, each with distinct advantages and use cases.

---

## 1. Linear Regression (Default)

### Model Explanation

Linear Regression fits a straight line through historical sales data to predict future demand.

**Mathematical Formula:**
$$y = mx + b$$

Where:
- $y$ = predicted demand
- $m$ = slope (rate of change)
- $x$ = time (days)
- $b$ = y-intercept

### Advantages
- ✅ Fast computation
- ✅ Interpretable results
- ✅ Low memory footprint
- ✅ Works with limited data (>7 days)
- ✅ Good baseline model

### Disadvantages
- ❌ Cannot capture seasonal patterns
- ❌ Assumes linear relationship
- ❌ Poor for products with trends

### Best For
- Electronics with steady demand
- Basic products without seasonality
- MVP/proof of concept

### Accuracy Range
**R² Score: 0.60 - 0.75**

### Example
```
If daily sales are: [10, 12, 14, 16, 18, 20]
Linear Regression predicts: [22, 24, 26, 28, 30]
```

### Implementation
```python
from sklearn.linear_model import LinearRegression
model = LinearRegression()
model.fit(X_train, y_train)
predictions = model.predict(X_future)
```

---

## 2. ARIMA (AutoRegressive Integrated Moving Average)

### Model Explanation

ARIMA combines three components:
- **AR (AutoRegressive)**: Uses past values to predict future
- **I (Integrated)**: Makes data stationary (removes trends)
- **MA (Moving Average)**: Accounts for past errors

**ARIMA(p, d, q)** where:
- $p$ = AR order (lag count)
- $d$ = Differencing (1 for trend removal)
- $q$ = MA order (error terms)

### Advantages
- ✅ Captures trends and seasonality
- ✅ Handles non-stationary data
- ✅ Good for time series with patterns
- ✅ 70-85% typical accuracy
- ✅ Industry standard for forecasting

### Disadvantages
- ❌ Needs at least 30+ data points
- ❌ Slower than Linear Regression
- ❌ Parameter tuning required
- ❌ Less interpretable

### Best For
- Seasonal products (ice cream, heating oil)
- Products with trends
- Retail items with yearly patterns
- Production forecasting

### Accuracy Range
**R² Score: 0.70 - 0.85**

### Example
```
Winter heating oil sales:
Trend: Increases in November-March
ARIMA captures: Both trend + seasonal spike
Predictions: Higher accuracy than Linear Regression
```

### Implementation
```python
from statsmodels.tsa.arima.model import ARIMA
model = ARIMA(data, order=(1, 1, 1))
model_fit = model.fit()
forecast = model_fit.get_forecast(steps=30)
```

### Parameter Selection
```python
# Auto-select parameters
import pmdarima as pm
auto_arima = pm.auto_arima(data, seasonal=True)
# Output: ARIMA(2, 1, 2)
```

---

## 3. LSTM (Long Short-Term Memory)

### Model Explanation

LSTM is a recurrent neural network (RNN) that learns long-term dependencies.

**How it works:**
1. **Input Gate**: Decides what information to remember
2. **Forget Gate**: Decides what to forget
3. **Cell State**: Memory of the network
4. **Output Gate**: Decides what to output

### Advantages
- ✅ Captures complex patterns
- ✅ 75-90%+ accuracy possible
- ✅ Handles multiple features
- ✅ Learning capacity
- ✅ Multivariate forecasting

### Disadvantages
- ❌ Requires significant data (100+ points)
- ❌ Slow training
- ❌ Requires GPU for fast execution
- ❌ Black box (hard to interpret)
- ❌ Risk of overfitting

### Best For
- High-volume products with complex patterns
- When accuracy is critical
- Enterprise-level systems
- Products with external factors

### Accuracy Range
**R² Score: 0.75 - 0.90+**

### Example Architecture
```
Input (30 days past sales)
    ↓
LSTM Layer 1 (128 units)
    ↓
Dropout (0.2)
    ↓
LSTM Layer 2 (64 units)
    ↓
Dropout (0.2)
    ↓
Dense (30 units) → Output (30 days forecast)
```

### Implementation
```python
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

model = Sequential([
    LSTM(128, return_sequences=True, input_shape=(30, 1)),
    Dropout(0.2),
    LSTM(64, return_sequences=False),
    Dropout(0.2),
    Dense(30)
])

model.compile(optimizer='adam', loss='mse')
model.fit(X_train, y_train, epochs=50, batch_size=16)
predictions = model.predict(X_test)
```

---

## Model Comparison

| Feature | Linear | ARIMA | LSTM |
|---------|--------|-------|------|
| **Speed** | ⚡⚡⚡ Fast | ⚡⚡ Medium | ⚡ Slow |
| **Accuracy** | 60-75% | 70-85% | 75-90%+ |
| **Min Data** | 7 days | 30 days | 100+ days |
| **Seasonality** | ❌ No | ✅ Yes | ✅ Yes |
| **Complexity** | Low | Medium | High |
| **Interpretable** | ✅ High | ✅ Medium | ❌ Low |
| **Production Ready** | ✅ Yes | ✅ Yes | ⚠️ Complex |

---

## Model Selection Algorithm

```python
def select_model(product_id, sales_data):
    data_points = len(sales_data)
    
    # Insufficient data
    if data_points < 14:
        return "error: insufficient data"
    
    # Check for seasonality
    seasonal_pattern = detect_seasonality(sales_data)
    
    # Choose model
    if data_points < 30:
        return "linear_regression"
    elif seasonal_pattern and data_points < 100:
        return "arima"
    elif data_points >= 100 and has_gpu():
        return "lstm"
    else:
        return "arima"  # Default for production
```

---

## Confidence Intervals

Confidence intervals provide uncertainty bounds for predictions.

### 95% Confidence Interval (Recommended)
```
Predicted: 100 units
CI: [80, 120]
Meaning: 95% probability demand is between 80-120 units
```

### Why Use Them?
- Safety stock calculation: Use upper bound
- Min inventory: Use lower bound
- Risk quantification

### Calculation Methods
- **Linear Regression**: ±1.96 * std_error
- **ARIMA**: Built-in confidence intervals
- **LSTM**: Ensemble methods or bayesian approximation

---

## Model Performance Metrics

### R² Score (Coefficient of Determination)
- Range: 0 to 1
- **0.8+**: Excellent
- **0.6-0.8**: Good
- **<0.6**: Poor

### RMSE (Root Mean Square Error)
- Measures average prediction error
- Lower is better
- Same units as predictions (units)

### MAE (Mean Absolute Error)
- Average absolute difference
- More robust to outliers
- Same units as predictions

### MAPE (Mean Absolute Percentage Error)
- Percentage error
- Good for comparing across products
- Target: <15% is excellent

---

## Training & Evaluation

### Data Splitting
```
Total Data: 90 days
Train: 60 days (67%)
Test: 30 days (33%)
```

### Cross-Validation
```python
from sklearn.model_selection import TimeSeriesSplit

tscv = TimeSeriesSplit(n_splits=5)
for train_idx, test_idx in tscv.split(data):
    # Train on train_idx, test on test_idx
```

### Hyperparameter Tuning
```python
# Grid search for ARIMA
from itertools import product

p_range = range(0, 3)
d_range = range(0, 2)
q_range = range(0, 3)

best_aic = float('inf')
best_params = None

for p, d, q in product(p_range, d_range, q_range):
    model = ARIMA(data, order=(p, d, q))
    results = model.fit()
    if results.aic < best_aic:
        best_aic = results.aic
        best_params = (p, d, q)
```

---

## Advanced Techniques

### Ensemble Methods
Combine predictions from multiple models:
```python
linear_pred = linear_model.predict(X)
arima_pred = arima_model.forecast(30)
lstm_pred = lstm_model.predict(X)

# Average ensemble
final_pred = (linear_pred + arima_pred + lstm_pred) / 3
```

### Transfer Learning (LSTM)
- Pre-train on high-volume products
- Fine-tune on low-volume products
- Reduces required data

### Anomaly Detection
```python
# Detect unusual sales patterns
z_score = (value - mean) / std_dev
if abs(z_score) > 3:  # Outlier
    flag_as_anomaly()
```

---

## Monitoring Model Performance

### Over Time
```python
# Monthly accuracy check
current_accuracy = evaluate_model(recent_data)
if current_accuracy < threshold:
    trigger_retraining()
```

### Drift Detection
```python
# Check if data distribution changed
from scipy.stats import ks_2samp

stat, p_value = ks_2samp(historical_dist, recent_dist)
if p_value < 0.05:  # Significant change
    retrain_model()
```

---

## Retraining Strategy

### When to Retrain?
- Weekly or monthly schedule
- When accuracy drops
- When new data available
- When detecting data drift

### Retraining Process
```python
# Archive old model
save_model(current_model, 'models/v1.pkl')

# Train new model
new_model = train_model(all_data)

# A/B test
accuracy_new = evaluate(new_model)
accuracy_old = evaluate(current_model)

if accuracy_new > accuracy_old:
    deploy(new_model)
else:
    keep(current_model)
```

---

## Best Practices

1. **Start Simple**: Begin with Linear Regression
2. **Validate**: Always use holdout test set
3. **Monitor**: Track accuracy over time
4. **Retrain**: Update models regularly
5. **Ensemble**: Combine models for better predictions
6. **Document**: Record model versions and performance
7. **Alert**: Notify on significant accuracy drops

---

## Troubleshooting

### Model Predicts Same Value
- Check data normalization
- Verify feature scaling
- Examine training data quality

### Very High/Low Predictions
- Check for outliers in training data
- Verify data type conversion
- Examine feature engineering

### Poor Accuracy
- Increase data collection period
- Try different model
- Check for data quality issues
- Verify proper train/test split

---

## Resources

- [scikit-learn Documentation](https://scikit-learn.org/)
- [Statsmodels ARIMA](https://www.statsmodels.org/stable/tsa.html)
- [TensorFlow LSTM](https://www.tensorflow.org/)
- [Time Series Forecasting Guide](https://machinelearningmastery.com/)
