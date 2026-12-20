import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import './App.css';
import Login from './components/Auth/Login';
import Register from './components/Auth/Register';
import LandingPage from './components/Landing/LandingPage';
import Dashboard from './components/Dashboard/Dashboard';
import ProjectDetails from './components/Project/ProjectDetails';
import CreateProject from './components/Project/CreateProject';
import Navbar from './components/Layout/Navbar';
import LoadingSpinner from './components/Common/LoadingSpinner';
import Profile from './components/Auth/Profile';
import Help from './components/Pages/Help';
import Reports from './components/Pages/Reports';
import { authService } from './services/authService';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    const userData = localStorage.getItem('user');
    if (token && userData) {
      try {
        setUser(JSON.parse(userData));
        authService.setAuthToken(token);
      } catch (error) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
      }
    }
    setLoading(false);
  }, []);

  const handleLogin = (userData, token) => {
    setUser(userData);
    localStorage.setItem('access_token', token);
    localStorage.setItem('user', JSON.stringify(userData));
    authService.setAuthToken(token);
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    authService.setAuthToken(null);
  };

  if (loading) return <LoadingSpinner />;

  return (
    <Router>
      <div className="App">
        {user && <Navbar user={user} onLogout={handleLogout} />}
        <main className={`main-content ${user ? 'with-navbar' : ''}`}>
          <Routes>
            <Route path="/login" element={!user ? <Login onLogin={handleLogin} /> : <Navigate to="/dashboard" replace />} />
            <Route path="/register" element={!user ? <Register onLogin={handleLogin} /> : <Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={user ? <Dashboard user={user} /> : <Navigate to="/" replace />} />
            <Route path="/create-project" element={user ? <CreateProject user={user} /> : <Navigate to="/" replace />} />
            <Route path="/project/:projectId" element={user ? <ProjectDetails user={user} /> : <Navigate to="/" replace />} />
            <Route path="/profile" element={user ? <Profile user={user} onLogout={handleLogout} /> : <Navigate to="/" replace />} />
            <Route path="/reports" element={user ? <Reports /> : <Navigate to="/login" replace />} />
            <Route path="/profile" element={user ? <Profile user={user} onLogout={handleLogout} /> : <Navigate to="/login" replace />} />
            <Route path="/help" element={user ? <Help /> : <Navigate to="/login" replace />} />
            <Route path="/" element={user ? <Navigate to="/dashboard" replace /> : <LandingPage />} />
          </Routes>
        </main>
        <ToastContainer position="top-right" autoClose={5000} />
      </div>
    </Router>
  );
}

export default App;
