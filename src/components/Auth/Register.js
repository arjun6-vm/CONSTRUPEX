import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-toastify';
import { authService } from '../../services/authService';

const Register = ({ onLogin }) => {
  const [formData, setFormData] = useState({ username: '', email: '', password: '', confirmPassword: '' });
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
      toast.success('Registration successful! Please login.');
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
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '20px' }}>
      <div style={{ background: 'white', borderRadius: '16px', boxShadow: '0 20px 25px rgba(0, 0, 0, 0.1)', maxWidth: '450px', width: '100%', overflow: 'hidden' }}>
        <div style={{ background: 'linear-gradient(135deg, #3b82f6, #1d4ed8)', color: 'white', textAlign: 'center', padding: '40px 30px' }}>
          <h1 style={{ fontSize: '28px', fontWeight: '700', marginBottom: '8px' }}>🛰️ Construction Detector</h1>
          <h2 style={{ fontSize: '20px', fontWeight: '500', marginBottom: '12px', opacity: '0.9' }}>Create Your Account</h2>
          <p style={{ fontSize: '14px', opacity: '0.8', lineHeight: '1.5' }}>Join us to monitor construction activities with AI technology</p>
        </div>

        <form onSubmit={handleSubmit} style={{ padding: '40px 30px' }}>
          {['username', 'email', 'password', 'confirmPassword'].map(field => (
            <div key={field} className="form-group">
              <label htmlFor={field}>{field === 'confirmPassword' ? 'Confirm Password' : field.charAt(0).toUpperCase() + field.slice(1)}</label>
              <input
                type={field.includes('password') ? 'password' : field === 'email' ? 'email' : 'text'}
                id={field}
                name={field}
                value={formData[field]}
                onChange={handleChange}
                required
                placeholder={`Enter your ${field === 'confirmPassword' ? 'password confirmation' : field}`}
              />
            </div>
          ))}

          <button
            type="submit"
            disabled={loading}
            style={{ width: '100%', padding: '16px', background: 'linear-gradient(135deg, #3b82f6, #1d4ed8)', color: 'white', border: 'none', borderRadius: '8px', fontSize: '16px', fontWeight: '600', cursor: 'pointer', transition: 'all 0.2s ease', marginTop: '10px' }}
          >
            {loading ? 'Creating Account...' : 'Register'}
          </button>
        </form>

        <div style={{ textAlign: 'center', padding: '20px 30px 30px', color: '#6b7280' }}>
          <p>
            Already have an account?{' '}
            <Link to="/login" style={{ color: '#3b82f6', textDecoration: 'none', fontWeight: '600' }}>
              Login here
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Register;
