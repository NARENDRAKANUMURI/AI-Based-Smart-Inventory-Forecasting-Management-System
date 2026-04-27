/**
 * API Service Module
 * Handles all API calls to the backend
 */

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

// Helper function for API calls
const apiCall = async (endpoint, options = {}) => {
  const url = `${API_BASE_URL}${endpoint}`;
  
  try {
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.statusText}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('API Call Error:', error);
    throw error;
  }
};

// Product APIs
export const productAPI = {
  getAll: (page = 1, perPage = 20, filters = {}) => {
    const params = new URLSearchParams({
      page,
      per_page: perPage,
      ...filters,
    });
    return apiCall(`/products?${params}`);
  },
  
  getById: (productId) => apiCall(`/products/${productId}`),
  
  create: (productData) => apiCall('/products', {
    method: 'POST',
    body: JSON.stringify(productData),
  }),
  
  update: (productId, productData) => apiCall(`/products/${productId}`, {
    method: 'PUT',
    body: JSON.stringify(productData),
  }),
  
  delete: (productId) => apiCall(`/products/${productId}`, {
    method: 'DELETE',
  }),
  
  getStockStatus: () => apiCall('/products/stock-status'),
};

// Sales APIs
export const salesAPI = {
  getAll: (productId = null, startDate = null, endDate = null) => {
    const params = new URLSearchParams();
    if (productId) params.append('product_id', productId);
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    
    return apiCall(`/sales?${params}`);
  },
  
  uploadCSV: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    return fetch(`${API_BASE_URL}/sales/upload-csv`, {
      method: 'POST',
      body: formData,
    }).then(r => r.json());
  },
  
  getSummary: (startDate = null, endDate = null) => {
    const params = new URLSearchParams();
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    
    return apiCall(`/sales/summary?${params}`);
  },
};

// Forecast APIs
export const forecastAPI = {
  demandForecast: (productId, days = 30, model = 'linear_regression') => {
    return apiCall(`/forecast/demand/${productId}?days=${days}&model=${model}`);
  },
  
  getHistory: (productId, model = null, limit = 30) => {
    const params = new URLSearchParams({ limit });
    if (model) params.append('model', model);
    
    return apiCall(`/forecast/history/${productId}?${params}`);
  },
  
  forecastAll: (days = 30, model = 'linear_regression') => {
    return apiCall(`/forecast/all?days=${days}&model=${model}`);
  },
};

// Insights APIs
export const insightsAPI = {
  getTopProducts: (days = 30, limit = 10) => {
    return apiCall(`/insights/top-products?days=${days}&limit=${limit}`);
  },
  
  getDeadStock: (days = 60) => {
    return apiCall(`/insights/dead-stock?days=${days}`);
  },
  
  getInventoryValue: () => apiCall('/insights/inventory-value'),
  
  getSalesTrend: (days = 30, productId = null) => {
    const params = new URLSearchParams({ days });
    if (productId) params.append('product_id', productId);
    
    return apiCall(`/insights/sales-trend?${params}`);
  },
  
  getReorderRecommendation: (productId, leadTime = 7) => {
    return apiCall(`/insights/recommended-reorder/${productId}?lead_time=${leadTime}`);
  },
};

// System APIs
export const systemAPI = {
  healthCheck: () => apiCall('/health'),
};

export default {
  productAPI,
  salesAPI,
  forecastAPI,
  insightsAPI,
  systemAPI,
};
