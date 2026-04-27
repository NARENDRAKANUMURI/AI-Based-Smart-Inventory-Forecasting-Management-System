import React from 'react';

/**
 * Settings Page
 * System configuration and preferences
 */
function Settings() {
  return (
    <div className="settings-container">
      <h1>⚙️ Settings</h1>
      
      <div className="settings-section">
        <h2>System Configuration</h2>
        <div className="setting-item">
          <label>Forecast Days</label>
          <input type="number" defaultValue="30" min="1" max="365" />
        </div>
        
        <div className="setting-item">
          <label>Confidence Interval</label>
          <select>
            <option value="0.90">90%</option>
            <option value="0.95" selected>95%</option>
            <option value="0.99">99%</option>
          </select>
        </div>
        
        <div className="setting-item">
          <label>Model Type</label>
          <select>
            <option value="linear_regression" selected>Linear Regression</option>
            <option value="arima">ARIMA</option>
            <option value="lstm">LSTM</option>
          </select>
        </div>
      </div>
      
      <div className="settings-section">
        <h2>Alert Settings</h2>
        <div className="setting-item">
          <input type="checkbox" defaultChecked /> Enable low stock alerts
        </div>
        <div className="setting-item">
          <input type="checkbox" defaultChecked /> Enable overstock alerts
        </div>
      </div>
      
      <div className="settings-actions">
        <button className="btn btn-primary">Save Settings</button>
        <button className="btn btn-secondary">Reset to Defaults</button>
      </div>
    </div>
  );
}

export default Settings;
