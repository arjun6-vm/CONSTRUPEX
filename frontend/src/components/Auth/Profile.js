import React, { useState } from 'react';
import { toast } from 'react-toastify';
import { IconCheckCircle, IconLogOut } from '../Common/Icons';

const Profile = ({ user, onLogout }) => {
  const [username, setUsername] = useState(user.username || '');
  const [email, setEmail] = useState(user.email || '');
  const [otpSent, setOtpSent] = useState(false);
  const [generatedOtp, setGeneratedOtp] = useState('');
  const [otp, setOtp] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');

  const handleSaveProfile = (e) => {
    e.preventDefault();
    if (!username.trim() || !email.trim()) {
      toast.error('Username and Email are required');
      return;
    }
    const updatedUser = { ...user, username: username.trim(), email: email.trim() };
    localStorage.setItem('user', JSON.stringify(updatedUser));
    toast.success('Profile updated!');
  };

  const handleSendOtp = () => {
    if (!email.trim()) {
      toast.error('Please save your Gmail / email address first');
      return;
    }
    const code = String(Math.floor(100000 + Math.random() * 900000));
    setGeneratedOtp(code);
    setOtpSent(true);
    toast.info(`OTP sent to ${email} (Demo OTP: ${code})`);
  };

  const handlePasswordChange = (e) => {
    e.preventDefault();
    if (!otpSent || otp.trim() !== generatedOtp) {
      toast.error('Invalid OTP code');
      return;
    }
    if (newPassword !== confirmPassword) {
      toast.error('New passwords do not match');
      return;
    }
    setOtp('');
    setNewPassword('');
    setConfirmPassword('');
    setOtpSent(false);
    toast.success('OTP verified and password updated!');
  };

  return (
    <div className="container" style={{ paddingTop: '32px', paddingBottom: '48px', maxWidth: '820px' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '16px', marginBottom: '28px' }}>
        <div>
          <h1 style={{ fontSize: '28px', fontWeight: 800, letterSpacing: '-0.02em', marginBottom: '6px' }}>Account Profile</h1>
          <p style={{ fontSize: '15px', color: 'var(--color-body)' }}>Manage your account details and update your password via Gmail OTP.</p>
        </div>
        {onLogout && (
          <button type="button" onClick={onLogout} className="btn btn-danger">
            <IconLogOut size={16} />
            Sign Out
          </button>
        )}
      </div>

      <div className="card" style={{ padding: '24px', marginBottom: '24px' }}>
        <h2 style={{ fontSize: '17px', fontWeight: 700, marginBottom: '16px' }}>User Details</h2>
        <form onSubmit={handleSaveProfile} style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '16px', alignItems: 'flex-end' }}>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label htmlFor="profile-username">Username *</label>
            <input
              type="text"
              id="profile-username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label htmlFor="profile-email">Gmail / Email *</label>
            <input
              type="email"
              id="profile-email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              placeholder="you@gmail.com"
            />
          </div>
          <div>
            <button type="submit" className="btn btn-primary">Save Profile</button>
          </div>
        </form>
      </div>

      <div className="card" style={{ padding: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '18px', flexWrap: 'wrap', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <IconCheckCircle size={18} />
            <h2 style={{ fontSize: '17px', fontWeight: 700, margin: 0 }}>Change Password (Email OTP)</h2>
          </div>
          <button type="button" onClick={handleSendOtp} className="btn btn-secondary btn-sm">
            {otpSent ? 'Resend OTP' : 'Send OTP to Email'}
          </button>
        </div>

        <form onSubmit={handlePasswordChange}>
          <div className="form-group">
            <label htmlFor="profile-otp">6-Digit OTP</label>
            <input
              type="text"
              id="profile-otp"
              value={otp}
              onChange={(e) => setOtp(e.target.value)}
              required
              placeholder="Click Send OTP to Email first"
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '16px' }}>
            <div className="form-group">
              <label htmlFor="newPassword">New Password</label>
              <input
                type="password"
                id="newPassword"
                autoComplete="new-password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
                placeholder="Enter new password"
              />
            </div>

            <div className="form-group">
              <label htmlFor="confirmPassword">Confirm New Password</label>
              <input
                type="password"
                id="confirmPassword"
                autoComplete="new-password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
                placeholder="Confirm new password"
              />
            </div>
          </div>

          <button type="submit" className="btn btn-primary">
            Update Password
          </button>
        </form>
      </div>
    </div>
  );
};

export default Profile;
