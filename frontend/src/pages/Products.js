import React, { useState, useEffect } from 'react';
import { productAPI, salesAPI } from '../services/api';
import toast from 'react-hot-toast';

/**
 * Products Page
 * Manage product inventory
 */
function Products() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    sku: '',
    category: '',
    current_stock: 0,
    min_stock: 10,
    max_stock: 100,
    unit_cost: 0,
    selling_price: 0,
  });

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      setLoading(true);
      const response = await productAPI.getAll(1, 100);
      setProducts(response.data || []);
    } catch (error) {
      console.error('Error fetching products:', error);
      toast.error('Failed to load products');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: isNaN(value) ? value : parseFloat(value),
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      if (editingId) {
        await productAPI.update(editingId, formData);
        toast.success('Product updated successfully');
      } else {
        await productAPI.create(formData);
        toast.success('Product created successfully');
      }
      
      setShowModal(false);
      setFormData({
        name: '',
        sku: '',
        category: '',
        current_stock: 0,
        min_stock: 10,
        max_stock: 100,
        unit_cost: 0,
        selling_price: 0,
      });
      setEditingId(null);
      
      fetchProducts();
    } catch (error) {
      console.error('Error saving product:', error);
      toast.error('Failed to save product');
    }
  };

  const handleDelete = async (productId) => {
    if (window.confirm('Are you sure you want to delete this product?')) {
      try {
        await productAPI.delete(productId);
        toast.success('Product deleted successfully');
        fetchProducts();
      } catch (error) {
        console.error('Error deleting product:', error);
        toast.error('Failed to delete product');
      }
    }
  };

  if (loading) {
    return <div className="products-loader">Loading products...</div>;
  }

  return (
    <div className="products-container">
      <div className="products-header">
        <h1>📦 Product Management</h1>
        <button className="btn btn-primary" onClick={() => setShowModal(true)}>
          + Add Product
        </button>
      </div>

      {products.length === 0 ? (
        <div className="empty-state">
          <p>No products found. Create your first product to get started!</p>
        </div>
      ) : (
        <div className="products-table">
          <table>
            <thead>
              <tr>
                <th>SKU</th>
                <th>Name</th>
                <th>Category</th>
                <th>Stock</th>
                <th>Min/Max</th>
                <th>Unit Cost</th>
                <th>Selling Price</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {products.map(product => (
                <tr key={product.id}>
                  <td>{product.sku}</td>
                  <td>{product.name}</td>
                  <td>{product.category || 'N/A'}</td>
                  <td>{product.current_stock}</td>
                  <td>{product.min_stock}/{product.max_stock}</td>
                  <td>${product.unit_cost}</td>
                  <td>${product.selling_price}</td>
                  <td>
                    <button className="btn-edit" onClick={() => {
                      setEditingId(product.id);
                      setFormData(product);
                      setShowModal(true);
                    }}>Edit</button>
                    <button className="btn-delete" onClick={() => handleDelete(product.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {showModal && (
        <div className="modal">
          <div className="modal-content">
            <div className="modal-header">
              <h2>{editingId ? 'Edit Product' : 'Add New Product'}</h2>
              <button className="close-btn" onClick={() => setShowModal(false)}>&times;</button>
            </div>
            
            <form onSubmit={handleSubmit}>
              <div className="form-grid">
                <div className="form-group">
                  <label>Product Name *</label>
                  <input type="text" name="name" value={formData.name} onChange={handleInputChange} required />
                </div>
                
                <div className="form-group">
                  <label>SKU *</label>
                  <input type="text" name="sku" value={formData.sku} onChange={handleInputChange} required />
                </div>
                
                <div className="form-group">
                  <label>Category</label>
                  <input type="text" name="category" value={formData.category} onChange={handleInputChange} />
                </div>
                
                <div className="form-group">
                  <label>Current Stock</label>
                  <input type="number" name="current_stock" value={formData.current_stock} onChange={handleInputChange} />
                </div>
                
                <div className="form-group">
                  <label>Min Stock</label>
                  <input type="number" name="min_stock" value={formData.min_stock} onChange={handleInputChange} />
                </div>
                
                <div className="form-group">
                  <label>Max Stock</label>
                  <input type="number" name="max_stock" value={formData.max_stock} onChange={handleInputChange} />
                </div>
                
                <div className="form-group">
                  <label>Unit Cost *</label>
                  <input type="number" name="unit_cost" value={formData.unit_cost} onChange={handleInputChange} required step="0.01" />
                </div>
                
                <div className="form-group">
                  <label>Selling Price *</label>
                  <input type="number" name="selling_price" value={formData.selling_price} onChange={handleInputChange} required step="0.01" />
                </div>
              </div>
              
              <div className="form-actions">
                <button type="submit" className="btn btn-primary">
                  {editingId ? 'Update' : 'Create'}
                </button>
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Products;
