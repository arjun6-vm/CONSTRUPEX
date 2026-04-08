import React from 'react';

const LoadingSpinner = ({ message = "Loading..." }) => (
  <div className="loading-spinner">
    <div className="spinner"></div>
    <p style={{ marginTop: '16px', color: '#6b7280' }}>{message}</p>
  </div>
);

export default LoadingSpinner;
