import React, { useState, useEffect } from 'react';
import { insightsAPI, forecastAPI, salesAPI } from '../services/api';
import toast from 'react-hot-toast';

/**
 * Analytics Page
 * View insights, trends, and forecasts
 */
function Analytics() {
  const [activeTab, setActiveTab] = useState('trends');
  const [topProducts, setTopProducts] = useState([]);
  const [deadStock, setDeadStock] = useState([]);
  const [salesTrend, setSalesTrend] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchAnalytics();
  }, [activeTab]);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      
      if (activeTab === 'trends') {
        const data = await insightsAPI.getTopProducts(30, 10);
        setTopProducts(data.data?.products || []);
      } else if (activeTab === 'deadstock') {
        const data = await insightsAPI.getDeadStock(60);
        setDeadStock(data.data?.products || []);
      } else if (activeTab === 'sales') {
        const data = await insightsAPI.getSalesTrend(30);
        setSalesTrend(data.data?.trend || []);
      }
    } catch (error) {
      console.error('Error fetching analytics:', error);
      toast.error('Failed to load analytics');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analytics-container">
      <h1>📈 Analytics & Insights</h1>
      
      <div className="tabs">
        <button
          className={`tab ${activeTab === 'trends' ? 'active' : ''}`}
          onClick={() => setActiveTab('trends')}
        >
          Top Selling Products
        </button>
        <button
          className={`tab ${activeTab === 'deadstock' ? 'active' : ''}`}
          onClick={() => setActiveTab('deadstock')}
        >
          Dead Stock
        </button>
        <button
          className={`tab ${activeTab === 'sales' ? 'active' : ''}`}
          onClick={() => setActiveTab('sales')}
        >
          Sales Trends
        </button>
      </div>

      {loading ? (
        <div className="loading">Loading analytics...</div>
      ) : (
        <div className="tab-content">
          {activeTab === 'trends' && (
            <div className="top-products">
              {topProducts.length === 0 ? (
                <p>No data available</p>
              ) : (
                <table>
                  <thead>
                    <tr>
                      <th>Product</th>
                      <th>SKU</th>
                      <th>Quantity Sold</th>
                      <th>Revenue</th>
                      <th>Avg Sale Value</th>
                    </tr>
                  </thead>
                  <tbody>
                    {topProducts.map((product, idx) => (
                      <tr key={idx}>
                        <td>{product.name}</td>
                        <td>{product.sku}</td>
                        <td>{product.total_quantity}</td>
                        <td>${product.total_revenue}</td>
                        <td>${product.avg_sale_value?.toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          )}

          {activeTab === 'deadstock' && (
            <div className="dead-stock">
              {deadStock.length === 0 ? (
                <p>✓ No dead stock found!</p>
              ) : (
                <table>
                  <thead>
                    <tr>
                      <th>Product</th>
                      <th>SKU</th>
                      <th>Current Stock</th>
                      <th>Category</th>
                    </tr>
                  </thead>
                  <tbody>
                    {deadStock.map((product, idx) => (
                      <tr key={idx}>
                        <td>{product.name}</td>
                        <td>{product.sku}</td>
                        <td>{product.current_stock}</td>
                        <td>{product.category || 'N/A'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          )}

          {activeTab === 'sales' && (
            <div className="sales-trend">
              {salesTrend.length === 0 ? (
                <p>No sales data available</p>
              ) : (
                <table>
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Quantity</th>
                      <th>Revenue</th>
                      <th>Transactions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {salesTrend.map((trend, idx) => (
                      <tr key={idx}>
                        <td>{trend.date}</td>
                        <td>{trend.quantity}</td>
                        <td>${trend.revenue?.toFixed(2)}</td>
                        <td>{trend.transactions}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default Analytics;
