import axios from 'axios';

// Use relative URL to leverage proxy
const API_BASE_URL = '/api';

class AuthService {
  constructor() {
    this.token = localStorage.getItem('access_token');
    if (this.token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${this.token}`;
    }
    this.setupAxiosInterceptors();
  }

  setupAxiosInterceptors() {
    axios.interceptors.request.use((config) => {
      const token = localStorage.getItem('access_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    }, (error) => {
      return Promise.reject(error);
    });

    // Response interceptor for handling token expiration
    axios.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401 || error.response?.status === 422) {
          // Token is invalid or expired
          this.logout();
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  setAuthToken(token) {
    this.token = token;
    if (token) {
      localStorage.setItem('access_token', token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      localStorage.removeItem('access_token');
      delete axios.defaults.headers.common['Authorization'];
    }
  }

  async register(userData) {
    return await axios.post(`${API_BASE_URL}/auth/register`, userData);
  }

  async login(credentials) {
    try {
      console.log('Attempting login with credentials:', credentials);
      console.log('API URL:', `${API_BASE_URL}/auth/login`);

      const response = await axios.post(`${API_BASE_URL}/auth/login`, credentials);
      console.log('Login response:', response);
      return response;
    } catch (error) {
      console.error('Login error:', error);
      console.error('Error response:', error.response);
      console.error('Error request:', error.request);
      throw error;
    }
  }

  logout() {
    this.setAuthToken(null);
    localStorage.removeItem('user');
  }
}

export const authService = new AuthService();
