import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { insightsAPI, productAPI, forecastAPI } from '../services/api';
import toast from 'react-hot-toast';

/**
 * Dashboard Component
 * Main dashboard with key metrics and alerts
 */
function Dashboard() {
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    totalProducts: 0,
    lowStockCount: 0,
    overstockCount: 0,
    healthyCount: 0,
    totalInventoryValue: 0,
  });
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isGenerating, setIsGenerating] = useState(false);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      
      // Fetch stock status
      const stockStatus = await productAPI.getStockStatus();
      
      // Fetch inventory value
      const inventoryValue = await insightsAPI.getInventoryValue();
      
      setStats({
        totalProducts: (stockStatus.data?.low_stock?.length || 0) + 
                      (stockStatus.data?.overstock?.length || 0) + 
                      (stockStatus.data?.healthy || 0),
        lowStockCount: stockStatus.data?.low_stock?.length || 0,
        overstockCount: stockStatus.data?.overstock?.length || 0,
        healthyCount: stockStatus.data?.healthy || 0,
        totalInventoryValue: inventoryValue.data?.total_inventory_value || 0,
      });
      
      // Prepare alerts
      const alertsList = [];
      if (stockStatus.data?.low_stock?.length > 0) {
        alertsList.push({
          type: 'warning',
          title: 'Low Stock Alert',
          count: stockStatus.data.low_stock.length,
          message: `${stockStatus.data.low_stock.length} products are running low on stock`,
        });
      }
      if (stockStatus.data?.overstock?.length > 0) {
        alertsList.push({
          type: 'info',
          title: 'Overstock Alert',
          count: stockStatus.data.overstock.length,
          message: `${stockStatus.data.overstock.length} products are overstocked`,
        });
      }
      
      setAlerts(alertsList);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateForecast = async () => {
    try {
      setIsGenerating(true);
      toast.loading('Generating forecast...');
      
      // Generate forecast for all products
      const result = await forecastAPI.forecastAll(30, 'linear_regression');
      
      toast.dismiss();
      toast.success('Forecast generated successfully!');
      
      // Navigate to analytics to view the forecast
      setTimeout(() => {
        navigate('/analytics');
      }, 1000);
    } catch (error) {
      console.error('Error generating forecast:', error);
      toast.dismiss();
      toast.error('Failed to generate forecast');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleUploadSalesData = () => {
    // Navigate to products page where users can upload data
    navigate('/products');
    toast.success('Navigate to Products page to upload sales data');
  };

  const handleViewAnalytics = () => {
    navigate('/analytics');
  };

  if (loading) {
    return <div className="dashboard-loader">Loading dashboard...</div>;
  }

  return (
    <div className="dashboard-container">
      <h1>📊 Dashboard</h1>
      
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">📦</div>
          <div className="stat-content">
            <div className="stat-value">{stats.totalProducts}</div>
            <div className="stat-label">Total Products</div>
          </div>
        </div>
        
        <div className="stat-card warning">
          <div className="stat-icon">⚠️</div>
          <div className="stat-content">
            <div className="stat-value">{stats.lowStockCount}</div>
            <div className="stat-label">Low Stock</div>
          </div>
        </div>
        
        <div className="stat-card info">
          <div className="stat-icon">ℹ️</div>
          <div className="stat-content">
            <div className="stat-value">{stats.overstockCount}</div>
            <div className="stat-label">Overstock</div>
          </div>
        </div>
        
        <div className="stat-card success">
          <div className="stat-icon">✓</div>
          <div className="stat-content">
            <div className="stat-value">${stats.totalInventoryValue.toFixed(2)}</div>
            <div className="stat-label">Inventory Value</div>
          </div>
        </div>
      </div>
      
      {alerts.length > 0 && (
        <div className="alerts-section">
          <h2>🔔 Active Alerts</h2>
          <div className="alerts-list">
            {alerts.map((alert, idx) => (
              <div key={idx} className={`alert alert-${alert.type}`}>
                <div className="alert-title">{alert.title}</div>
                <div className="alert-message">{alert.message}</div>
              </div>
            ))}
          </div>
        </div>
      )}
      
      <div className="quick-actions">
        <h2>⚡ Quick Actions</h2>
        <button 
          className="btn btn-primary" 
          onClick={handleGenerateForecast}
          disabled={isGenerating}
        >
          {isGenerating ? 'Generating...' : 'Generate Forecast'}
        </button>
        <button 
          className="btn btn-secondary" 
          onClick={handleUploadSalesData}
        >
          Upload Sales Data
        </button>
        <button 
          className="btn btn-secondary" 
          onClick={handleViewAnalytics}
        >
          View Analytics
        </button>
      </div>
    </div>
  );
}

export default Dashboard;
