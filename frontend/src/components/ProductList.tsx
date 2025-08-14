import React, { useState, useEffect } from 'react';
import { getProducts } from '../services/api.ts';
import { Product } from '../types/index.ts';

const ProductList: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        const response = await getProducts();
        setProducts(response.products || []);
      } catch (error) {
        console.error('Error fetching products:', error);
        // Fallback to mock data
        setProducts([
          {
            id: 1,
            title: 'Oakley Holbrook',
            vendor: 'Oakley',
            product_type: 'Sunglasses',
            status: 'active',
            shape_id: '106688',
            created_at: '2024-01-15T10:30:00Z',
            updated_at: '2024-01-15T10:30:00Z',
            variants: [
              {
                id: 1,
                sku: 'OO9208-0558',
                title: 'Black',
                price: '159.99',
                inventory_quantity: 45,
                color_code: 'bl'
              },
              {
                id: 2,
                sku: 'OO9208-0559',
                title: 'Navy',
                price: '159.99',
                inventory_quantity: 32,
                color_code: 'nov'
              }
            ]
          }
        ]);
      } finally {
        setLoading(false);
      }
    };

    fetchProducts();
  }, []);

  const filteredProducts = products.filter(product =>
    product.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
    product.vendor.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getStatusBadgeClass = (status: string) => {
    switch (status) {
      case 'active':
        return 'status-active';
      case 'draft':
        return 'status-draft';
      case 'archived':
        return 'status-archived';
      default:
        return 'status-draft';
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div>
      <div className="products-header">
        <h1 className="products-title">Products</h1>
        <button className="add-button">
          <span style={{ marginRight: '8px' }}>➕</span>
          Add Product
        </button>
      </div>

      <div style={{ marginBottom: '24px' }}>
        <input
          type="text"
          placeholder="Search products..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          style={{
            width: '100%',
            maxWidth: '400px',
            padding: '12px 16px',
            border: '1px solid #d1d5db',
            borderRadius: '8px',
            fontSize: '14px'
          }}
        />
      </div>

      <div className="products-grid">
        {filteredProducts.map((product) => (
          <div key={product.id} className="product-card">
            <div className="product-header">
              <div className="product-info">
                <div className="product-icon">📦</div>
                <div>
                  <div className="product-title">{product.title}</div>
                  <div className="product-vendor">{product.vendor}</div>
                </div>
              </div>
              <span className={`status-badge ${getStatusBadgeClass(product.status)}`}>
                {product.status}
              </span>
            </div>

            <div className="product-details">
              <div className="product-detail">
                <strong>Type:</strong> {product.product_type}
              </div>
              {product.shape_id && (
                <div className="product-detail">
                  <strong>Shape ID:</strong> {product.shape_id}
                </div>
              )}
              {product.created_at && (
                <div className="product-detail">
                  <strong>Created:</strong> {new Date(product.created_at).toLocaleDateString()}
                </div>
              )}
              {product.updated_at && (
                <div className="product-detail">
                  <strong>Updated:</strong> {new Date(product.updated_at).toLocaleDateString()}
                </div>
              )}
            </div>

            <div className="variants-section">
              <div className="variants-title">Variants ({product.variants.length})</div>
              {product.variants.map((variant) => (
                <div key={variant.id} className="variant-item">
                  <div>
                    <span className="variant-sku">{variant.sku}</span>
                    {variant.color_code && (
                      <span style={{ marginLeft: '8px', fontSize: '12px', color: '#6b7280' }}>
                        ({variant.color_code})
                      </span>
                    )}
                  </div>
                  <div>
                    <span className="variant-price">${variant.price}</span>
                    <span className="variant-inventory" style={{ marginLeft: '12px' }}>
                      ({variant.inventory_quantity} in stock)
                    </span>
                  </div>
                </div>
              ))}
            </div>

            <div className="product-actions">
              <button className="view-button">
                <span style={{ marginRight: '4px' }}>👁️</span>
                View Details
              </button>
              <div className="action-buttons">
                <button className="action-button" title="Edit">
                  ✏️
                </button>
                <button className="action-button" title="Duplicate">
                  📋
                </button>
                <button className="action-button delete" title="Delete">
                  🗑️
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {filteredProducts.length === 0 && (
        <div style={{ textAlign: 'center', padding: '48px', color: '#6b7280' }}>
          <div style={{ fontSize: '48px', marginBottom: '16px' }}>📦</div>
          <h3 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '8px', color: '#111827' }}>
            No products found
          </h3>
          <p>Try adjusting your search terms or add a new product.</p>
        </div>
      )}
    </div>
  );
};

export default ProductList;
