import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  IconSatellite,
  IconFolder,
  IconPlus,
  IconFileText,
  IconLogOut,
  IconMenu,
  IconX,
  IconActivity,
} from '../Common/Icons';

const Navbar = ({ user, onLogout }) => {
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();

  const linkStyle = (active) => ({
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    padding: '10px 14px',
    borderRadius: '8px',
    textDecoration: 'none',
    fontSize: '14px',
    fontWeight: 600,
    color: active ? '#FFFFFF' : '#94A3B8',
    backgroundColor: active ? 'var(--color-primary)' : 'transparent',
    transition: 'all 0.15s ease',
  });

  return (
    <>
      <aside className="sidebar-desktop" style={{
        position: 'fixed',
        top: 0,
        left: 0,
        bottom: 0,
        width: '240px',
        background: 'var(--color-navy)',
        color: '#FFFFFF',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        padding: '20px 14px',
        zIndex: 1000,
        borderRight: '1px solid #1E293B',
      }}>
        <div>
          <Link to="/dashboard" style={{ display: 'flex', alignItems: 'center', gap: '10px', textDecoration: 'none', color: '#FFFFFF', fontWeight: 800, fontSize: '17px', letterSpacing: '0.03em', padding: '4px 10px 24px' }}>
            <span style={{ width: '32px', height: '32px', borderRadius: '8px', background: 'var(--color-primary)', display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
              <IconSatellite size={17} />
            </span>
            <span>CONSTRUPEX</span>
          </Link>

          <nav style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            <Link to="/dashboard" style={linkStyle(location.pathname === '/dashboard')}>
              <IconActivity size={17} />
              <span>Dashboard</span>
            </Link>
            <Link to="/create-project" style={linkStyle(location.pathname === '/create-project')}>
              <IconPlus size={17} />
              <span>Create Project</span>
            </Link>
            <Link to="/dashboard" style={linkStyle(location.pathname.startsWith('/project/'))}>
              <IconFolder size={17} />
              <span>Projects</span>
            </Link>
            <Link to="/profile" style={linkStyle(location.pathname === '/profile')}>
              <IconFileText size={17} />
              <span>Profile</span>
            </Link>
          </nav>
        </div>
      </aside>

      <header className="sidebar-mobile-header" style={{
        display: 'none',
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        height: '56px',
        background: 'var(--color-navy)',
        color: '#FFFFFF',
        padding: '0 16px',
        alignItems: 'center',
        justifyContent: 'space-between',
        zIndex: 1000,
      }}>
        <Link to="/dashboard" style={{ display: 'flex', alignItems: 'center', gap: '8px', textDecoration: 'none', color: '#FFFFFF', fontWeight: 800, fontSize: '16px' }}>
          <IconSatellite size={18} />
          <span>CONSTRUPEX</span>
        </Link>
        <button type="button" onClick={() => setMobileOpen(!mobileOpen)} style={{ background: 'none', border: 'none', color: '#FFFFFF', cursor: 'pointer' }}>
          {mobileOpen ? <IconX size={22} /> : <IconMenu size={22} />}
        </button>
      </header>

      {mobileOpen && (
        <div style={{ position: 'fixed', top: '56px', left: 0, right: 0, background: 'var(--color-navy)', padding: '12px 16px', zIndex: 999, display: 'flex', flexDirection: 'column', gap: '6px', borderBottom: '1px solid #1E293B' }}>
          <Link to="/dashboard" onClick={() => setMobileOpen(false)} style={linkStyle(location.pathname === '/dashboard')}>Dashboard</Link>
          <Link to="/create-project" onClick={() => setMobileOpen(false)} style={linkStyle(location.pathname === '/create-project')}>Create Project</Link>
          <Link to="/profile" onClick={() => setMobileOpen(false)} style={linkStyle(location.pathname === '/profile')}>Profile</Link>
          <button type="button" onClick={() => { onLogout(); setMobileOpen(false); }} style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '10px 14px', color: '#FCA5A5', background: 'none', border: 'none', textAlign: 'left', fontWeight: 600, cursor: 'pointer' }}>
            <IconLogOut size={15} />
            Sign Out ({user.username})
          </button>
        </div>
      )}
    </>
  );
};

export default Navbar;
