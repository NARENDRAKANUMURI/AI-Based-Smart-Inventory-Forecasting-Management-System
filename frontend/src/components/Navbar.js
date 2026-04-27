import React from 'react';
import { Link } from 'react-router-dom';

/**
 * Navbar Component
 * Navigation menu
 */
function Navbar() {
  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <h2>🚀 AI Inventory Forecasting</h2>
      </div>
      
      <ul className="navbar-menu">
        <li><Link to="/">Dashboard</Link></li>
        <li><Link to="/products">Products</Link></li>
        <li><Link to="/analytics">Analytics</Link></li>
        <li><Link to="/settings">Settings</Link></li>
      </ul>
    </nav>
  );
}

export default Navbar;
