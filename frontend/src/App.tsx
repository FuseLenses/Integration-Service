import React, { useState } from 'react';
import Sidebar from './components/Sidebar.tsx';
import Dashboard from './components/Dashboard.tsx';
import ProductList from './components/ProductList.tsx';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return <Dashboard />;
      case 'products':
        return <ProductList />;
      case 'flows':
        return (
          <div style={{ padding: '24px' }}>
            <h1 style={{ fontSize: '32px', fontWeight: 'bold', marginBottom: '16px', color: '#111827' }}>Flows</h1>
            <p style={{ color: '#6b7280' }}>Integration flow management coming soon...</p>
          </div>
        );
      case 'mappings':
        return (
          <div style={{ padding: '24px' }}>
            <h1 style={{ fontSize: '32px', fontWeight: 'bold', marginBottom: '16px', color: '#111827' }}>Mappings</h1>
            <p style={{ color: '#6b7280' }}>Data mapping rules coming soon...</p>
          </div>
        );
      case 'analytics':
        return (
          <div style={{ padding: '24px' }}>
            <h1 style={{ fontSize: '32px', fontWeight: 'bold', marginBottom: '16px', color: '#111827' }}>Analytics</h1>
            <p style={{ color: '#6b7280' }}>Analytics dashboard coming soon...</p>
          </div>
        );
      case 'logs':
        return (
          <div style={{ padding: '24px' }}>
            <h1 style={{ fontSize: '32px', fontWeight: 'bold', marginBottom: '16px', color: '#111827' }}>Logs</h1>
            <p style={{ color: '#6b7280' }}>Integration logs coming soon...</p>
          </div>
        );
      case 'users':
        return (
          <div style={{ padding: '24px' }}>
            <h1 style={{ fontSize: '32px', fontWeight: 'bold', marginBottom: '16px', color: '#111827' }}>Users</h1>
            <p style={{ color: '#6b7280' }}>User management coming soon...</p>
          </div>
        );
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="app">
      <Sidebar activeTab={activeTab} onTabChange={setActiveTab} />
      <div className="main-content">
        {renderContent()}
      </div>
    </div>
  );
}

export default App;
