import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-toastify';
import { authService } from '../../services/authService';
import { IconSatellite } from '../Common/Icons';
import registerBgImg from '../../assets/register-bg.jpg';

const Register = ({ onLogin }) => {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (formData.password !== formData.confirmPassword) {
      toast.error('Passwords do not match');
      return;
    }
    setLoading(true);
    try {
      await authService.register({ username: formData.username, email: formData.email, password: formData.password });
      toast.success('Account created! Signing you in...');
      const loginResponse = await authService.login({ username: formData.username, password: formData.password });
      const { access_token, user } = loginResponse.data;
      onLogin(user, access_token);
    } catch (error) {
      toast.error(error.response?.data?.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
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
          backgroundImage: `linear-gradient(160deg, rgba(6, 13, 26, 0.72) 0%, rgba(15, 32, 56, 0.65) 100%), url(${registerBgImg})`,
          backgroundSize: 'cover',
          backgroundPosition: 'center',
          color: '#FFFFFF',
          padding: '40px 36px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          minHeight: '500px',
        }}>
          <Link to="/" style={{ display: 'inline-flex', alignItems: 'center', gap: '10px', color: '#FFFFFF', textDecoration: 'none', fontSize: '16px', fontWeight: 800, letterSpacing: '0.04em' }}>
            <span style={{ width: '32px', height: '32px', borderRadius: '8px', background: '#1D4ED8', display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
              <IconSatellite size={17} />
            </span>
            <span>CONSTRUPEX</span>
          </Link>

          <div>
            <h2 style={{ fontSize: '28px', fontWeight: 800, color: '#FFFFFF', lineHeight: 1.2, marginBottom: '12px' }}>
              Join Construpex
            </h2>
            <p style={{ fontSize: '15px', color: '#CBD5E1', lineHeight: 1.6 }}>
              Create an account to start analyzing construction activities with satellite imagery.
            </p>
          </div>
        </div>

        <div style={{ padding: '36px', background: '#FFFFFF', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
          <h1 style={{ fontSize: '24px', fontWeight: 800, color: 'var(--color-heading)', marginBottom: '22px' }}>Create Your Account</h1>

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="username">Username</label>
              <input type="text" id="username" name="username" autoComplete="username" value={formData.username} onChange={handleChange} required placeholder="Enter username" />
            </div>

            <div className="form-group">
              <label htmlFor="email">Email (Gmail)</label>
              <input type="email" id="email" name="email" autoComplete="email" value={formData.email} onChange={handleChange} required placeholder="you@gmail.com" />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input type="password" id="password" name="password" autoComplete="new-password" value={formData.password} onChange={handleChange} required placeholder="Create a password" />
            </div>

            <div className="form-group">
              <label htmlFor="confirmPassword">Confirm Password</label>
              <input type="password" id="confirmPassword" name="confirmPassword" autoComplete="new-password" value={formData.confirmPassword} onChange={handleChange} required placeholder="Re-enter password" />
            </div>

            <button type="submit" disabled={loading} className="btn btn-primary btn-lg" style={{ width: '100%', marginTop: '6px' }}>
              {loading ? 'Creating Account...' : 'Create Account'}
            </button>
          </form>

          <div style={{ textAlign: 'center', marginTop: '18px', fontSize: '14px', color: 'var(--color-muted)' }}>
            Already have an account?{' '}
            <Link to="/login" style={{ color: 'var(--color-primary)', textDecoration: 'none', fontWeight: 600 }}>
              Login
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Register;
