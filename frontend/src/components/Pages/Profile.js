import React from 'react';
import { IconUser } from '../Common/Icons';

const Profile = ({ user, onLogout }) => {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Profile</h1>
          <p>Your Construpex workspace account</p>
        </div>
      </div>
      <div className="page-card" style={{ maxWidth: '560px', display: 'flex', gap: '16px', alignItems: 'center' }}>
        <div style={{ width: '56px', height: '56px', borderRadius: '50%', background: '#1D4ED8', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: '22px' }}>
          {(user.username || '?').charAt(0).toUpperCase()}
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontWeight: 800, fontSize: '18px', color: '#0F172A' }}>{user.username}</div>
          <div style={{ color: '#64748B', fontSize: '14px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <IconUser size={14} /> {user.email || 'Workspace member'}
          </div>
        </div>
        <button type="button" className="btn btn-danger" onClick={onLogout}>Sign Out</button>
      </div>
    </div>
  );
};

export default Profile;
