import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';

const Navbar = ({ user, onLogout }) => {
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const location = useLocation();

  return (
    <nav style={{ position: 'fixed', top: 0, left: 0, right: 0, background: 'white', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)', zIndex: 1000, padding: '0 30px', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
      <Link to="/dashboard" style={{ display: 'flex', alignItems: 'center', gap: '12px', textDecoration: 'none', color: '#1f2937' }}>
        <span style={{ fontSize: '24px' }}>🛰️</span>
        <span style={{ fontSize: '18px', fontWeight: '700' }}>Construction Detector</span>
      </Link>

      <div style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
        <Link to="/dashboard" style={{ textDecoration: 'none', color: location.pathname === '/dashboard' ? '#3b82f6' : '#6b7280', fontWeight: '500', padding: '8px 16px', borderRadius: '6px', transition: 'all 0.2s ease' }}>
          Dashboard
        </Link>
        <Link to="/create-project" style={{ textDecoration: 'none', color: location.pathname === '/create-project' ? '#3b82f6' : '#6b7280', fontWeight: '500', padding: '8px 16px', borderRadius: '6px', transition: 'all 0.2s ease' }}>
          New Project
        </Link>

        <div style={{ position: 'relative' }}>
          <button 
            onClick={() => setDropdownOpen(!dropdownOpen)}
            style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'none', border: 'none', cursor: 'pointer', padding: '8px 12px', borderRadius: '6px', transition: 'all 0.2s ease' }}
          >
            <div style={{ width: '32px', height: '32px', background: 'linear-gradient(135deg, #3b82f6, #1d4ed8)', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', fontWeight: '600', fontSize: '14px' }}>
              {user.username.charAt(0).toUpperCase()}
            </div>
            <span style={{ fontWeight: '600', color: '#1f2937' }}>{user.username}</span>
            <span style={{ fontSize: '12px', color: '#6b7280' }}>▼</span>
          </button>

          {dropdownOpen && (
            <div style={{ position: 'absolute', top: '100%', right: 0, background: 'white', borderRadius: '8px', boxShadow: '0 10px 15px rgba(0, 0, 0, 0.1)', border: '1px solid #e5e7eb', minWidth: '180px', padding: '8px 0', zIndex: 1001 }}>
              <button 
                onClick={() => { onLogout(); setDropdownOpen(false); }}
                style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '12px 16px', textDecoration: 'none', color: '#ef4444', fontSize: '14px', transition: 'all 0.2s ease', border: 'none', background: 'none', width: '100%', textAlign: 'left', cursor: 'pointer' }}
              >
                <span>🚪</span>
                Logout
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
