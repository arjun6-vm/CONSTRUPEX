import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-toastify';
import { authService } from '../../services/authService';
import { IconSatellite, IconCheckCircle } from '../Common/Icons';
import loginBgImg from '../../assets/login-bg.jpg';

const Login = ({ onLogin }) => {
  const [formData, setFormData] = useState({ username: '', password: '' });
  const [loading, setLoading] = useState(false);
  const [forgotOpen, setForgotOpen] = useState(false);
  const [otpSent, setOtpSent] = useState(false);
  const [generatedOtp, setGeneratedOtp] = useState('');
  const [resetData, setResetData] = useState({ email: '', otp: '', newPassword: '' });

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSendOtp = () => {
    if (!resetData.email.trim()) {
      toast.error('Please enter your Gmail / email address');
      return;
    }
    const code = String(Math.floor(100000 + Math.random() * 900000));
    setGeneratedOtp(code);
    setOtpSent(true);
    toast.info(`OTP sent to ${resetData.email} (Demo OTP: ${code})`);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await authService.login(formData);
      const { access_token, user } = response.data;
      onLogin(user, access_token);
      toast.success('Login successful!');
    } catch (error) {
      toast.error(error.response?.data?.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  const handleForgotSubmit = (e) => {
    e.preventDefault();
    if (!otpSent || resetData.otp.trim() !== generatedOtp) {
      toast.error('Invalid OTP code');
      return;
    }
    toast.success('OTP verified! You can now sign in with your new password.');
    setForgotOpen(false);
    setOtpSent(false);
    setResetData({ email: '', otp: '', newPassword: '' });
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--color-bg)', padding: '24px' }}>
      <div className="card" style={{
        maxWidth: '920px',
        width: '100%',
        overflow: 'hidden',
        boxShadow: 'var(--shadow-lg)',
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
      }}>
        <div style={{
          backgroundImage: `linear-gradient(160deg, rgba(6, 13, 26, 0.72) 0%, rgba(15, 32, 56, 0.65) 100%), url(${loginBgImg})`,
          backgroundSize: 'cover',
          backgroundPosition: 'center',
          color: '#FFFFFF',
          padding: '40px 36px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          minHeight: '460px',
        }}>
          <Link to="/" style={{ display: 'inline-flex', alignItems: 'center', gap: '10px', color: '#FFFFFF', textDecoration: 'none', fontSize: '16px', fontWeight: 800, letterSpacing: '0.04em' }}>
            <span style={{ width: '32px', height: '32px', borderRadius: '8px', background: '#1D4ED8', display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
              <IconSatellite size={17} />
            </span>
            <span>CONSTRUPEX</span>
          </Link>

          <div>
            <h2 style={{ fontSize: '28px', fontWeight: 800, color: '#FFFFFF', lineHeight: 1.2, marginBottom: '22px' }}>
              Your Geospatial Construction Analyst
            </h2>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '14px', fontSize: '14px', color: '#CBD5E1' }}>
              <li style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span style={{ color: '#38BDF8' }}><IconCheckCircle size={17} /></span>
                <span>Satellite imagery analysis</span>
              </li>
              <li style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span style={{ color: '#38BDF8' }}><IconCheckCircle size={17} /></span>
                <span>AI based site detection</span>
              </li>
              <li style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span style={{ color: '#38BDF8' }}><IconCheckCircle size={17} /></span>
                <span>Change detection &amp; reporting</span>
              </li>
            </ul>
          </div>
        </div>

        <div style={{ padding: '44px 36px', background: '#FFFFFF', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
          <h1 style={{ fontSize: '26px', fontWeight: 800, color: 'var(--color-heading)', marginBottom: '6px' }}>Welcome Back</h1>
          <p style={{ fontSize: '14px', color: 'var(--color-muted)', marginBottom: '28px' }}>Sign in to continue to Construpex</p>

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="username">Username</label>
              <input
                type="text"
                id="username"
                name="username"
                autoComplete="username"
                value={formData.username}
                onChange={handleChange}
                required
                placeholder="Enter your username"
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                type="password"
                id="password"
                name="password"
                autoComplete="current-password"
                value={formData.password}
                onChange={handleChange}
                required
                placeholder="Enter your password"
              />
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '12px' }}>
              <button
                type="button"
                onClick={() => setForgotOpen(true)}
                style={{ background: 'none', border: 'none', color: 'var(--color-primary)', fontSize: '13px', fontWeight: 600, cursor: 'pointer', padding: 0 }}
              >
                Forgot password?
              </button>
            </div>

            <button type="submit" disabled={loading} className="btn btn-primary btn-lg" style={{ width: '100%', marginTop: '4px' }}>
              {loading ? 'Logging in...' : 'Login'}
            </button>
          </form>

          <div style={{ textAlign: 'center', marginTop: '22px', fontSize: '14px', color: 'var(--color-muted)' }}>
            Don&apos;t have an account?{' '}
            <Link to="/register" style={{ color: 'var(--color-primary)', textDecoration: 'none', fontWeight: 600 }}>
              Create one
            </Link>
          </div>
        </div>
      </div>

      {forgotOpen && (
        <div className="modal-backdrop" role="dialog" aria-modal="true">
          <div className="modal-panel">
            <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '8px' }}>Reset Password via Email OTP</h3>
            <p style={{ fontSize: '13px', color: 'var(--color-muted)', marginBottom: '18px' }}>
              Enter your Gmail address to receive a 6-digit OTP.
            </p>
            <form onSubmit={handleForgotSubmit}>
              <div className="form-group">
                <label htmlFor="fp-email">Gmail / Email</label>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <input
                    id="fp-email"
                    type="email"
                    value={resetData.email}
                    onChange={(e) => setResetData({ ...resetData, email: e.target.value })}
                    required
                    placeholder="you@gmail.com"
                  />
                  <button type="button" className="btn btn-secondary btn-sm" onClick={handleSendOtp} style={{ whiteSpace: 'nowrap' }}>
                    {otpSent ? 'Resend OTP' : 'Send OTP'}
                  </button>
                </div>
              </div>

              {otpSent && (
                <>
                  <div className="form-group">
                    <label htmlFor="fp-otp">6-Digit OTP</label>
                    <input
                      id="fp-otp"
                      type="text"
                      value={resetData.otp}
                      onChange={(e) => setResetData({ ...resetData, otp: e.target.value })}
                      required
                      placeholder="Enter OTP"
                    />
                  </div>
                  <div className="form-group">
                    <label htmlFor="fp-newpw">New Password</label>
                    <input
                      id="fp-newpw"
                      type="password"
                      value={resetData.newPassword}
                      onChange={(e) => setResetData({ ...resetData, newPassword: e.target.value })}
                      required
                      placeholder="Enter new password"
                    />
                  </div>
                </>
              )}

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setForgotOpen(false)}>Cancel</button>
                {otpSent && <button type="submit" className="btn btn-primary">Reset Password</button>}
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Login;
