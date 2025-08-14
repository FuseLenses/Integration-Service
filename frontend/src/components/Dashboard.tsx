import React, { useState, useEffect } from 'react';
import { getProducts } from '../services/api.ts';

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState({
    totalProducts: 0,
    totalVariants: 0,
    totalInventory: 0,
    activeFlows: 0
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await getProducts();
        const products = response.products || [];
        
        // Calculate real statistics from the API data
        const totalVariants = products.reduce((sum, product) => sum + product.variants.length, 0);
        const totalInventory = products.reduce((sum, product) => 
          sum + product.variants.reduce((vSum, variant) => vSum + variant.inventory_quantity, 0), 0
        );
        
        setStats({
          totalProducts: products.length,
          totalVariants,
          totalInventory,
          activeFlows: 3 // Mock data for now
        });
      } catch (error) {
        console.error('Error fetching stats:', error);
        // Fallback to mock data
        setStats({
          totalProducts: 5,
          totalVariants: 15,
          totalInventory: 456,
          activeFlows: 3
        });
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div>
      <div className="dashboard-header">
        <h1 className="dashboard-title">Dashboard</h1>
        <p className="dashboard-subtitle">Multi-channel integration overview</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-header">
            <div className="stat-icon" style={{ backgroundColor: '#3b82f6' }}>
              📦
            </div>
            <div>
              <div className="stat-title">Total Products</div>
              <div className="stat-value">{stats.totalProducts}</div>
            </div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <div className="stat-icon" style={{ backgroundColor: '#10b981' }}>
              🔄
            </div>
            <div>
              <div className="stat-title">Total Variants</div>
              <div className="stat-value">{stats.totalVariants}</div>
            </div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <div className="stat-icon" style={{ backgroundColor: '#f59e0b' }}>
              📊
            </div>
            <div>
              <div className="stat-title">Total Inventory</div>
              <div className="stat-value">{stats.totalInventory}</div>
            </div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <div className="stat-icon" style={{ backgroundColor: '#8b5cf6' }}>
              ⚡
            </div>
            <div>
              <div className="stat-title">Active Flows</div>
              <div className="stat-value">{stats.activeFlows}</div>
            </div>
          </div>
        </div>
      </div>

      <div className="stat-card">
        <h3 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '16px', color: '#111827' }}>
          Quick Actions
        </h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px' }}>
          <button className="add-button">
            <span style={{ marginRight: '8px' }}>➕</span>
            Add Product
          </button>
          <button className="add-button" style={{ backgroundColor: '#10b981' }}>
            <span style={{ marginRight: '8px' }}>🔄</span>
            Start Sync
          </button>
          <button className="add-button" style={{ backgroundColor: '#f59e0b' }}>
            <span style={{ marginRight: '8px' }}>📊</span>
            View Reports
          </button>
        </div>
      </div>

      <div className="stat-card" style={{ marginTop: '24px' }}>
        <h3 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '16px', color: '#111827' }}>
          Recent Activity
        </h3>
        <div style={{ color: '#6b7280', fontSize: '14px' }}>
          <div style={{ padding: '12px 0', borderBottom: '1px solid #e5e7eb' }}>
            <strong style={{ color: '#111827' }}>Product Sync Completed</strong> - 3 minutes ago
          </div>
          <div style={{ padding: '12px 0', borderBottom: '1px solid #e5e7eb' }}>
            <strong style={{ color: '#111827' }}>New Product Added</strong> - 15 minutes ago
          </div>
          <div style={{ padding: '12px 0', borderBottom: '1px solid #e5e7eb' }}>
            <strong style={{ color: '#111827' }}>Inventory Updated</strong> - 1 hour ago
          </div>
          <div style={{ padding: '12px 0' }}>
            <strong style={{ color: '#111827' }}>Flow Configuration Changed</strong> - 2 hours ago
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
