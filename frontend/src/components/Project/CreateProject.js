import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import { projectService } from '../../services/projectService';
import L from 'leaflet';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const CreateProject = ({ user }) => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    name: '', description: '', location_description: '', latitude: 40.7128, longitude: -74.0060
  });
  const [loading, setLoading] = useState(false);

  const LocationPicker = () => {
    useMapEvents({
      click(e) {
        const { lat, lng } = e.latlng;
        setFormData(prev => ({ ...prev, latitude: lat, longitude: lng }));
      },
    });
    return null;
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      console.log('Sending project data:', formData);
      const response = await projectService.createProject(formData);
      toast.success('Project created successfully!');
      navigate(`/project/${response.data.id}`);
    } catch (error) {
      toast.error(error.response?.data?.message || 'Failed to create project');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: '900px', margin: '0 auto', padding: '30px' }}>
      <div style={{ textAlign: 'center', marginBottom: '40px' }}>
        <h1 style={{ fontSize: '32px', fontWeight: '700', color: '#1f2937', marginBottom: '12px' }}>🏗️ Create New Detection Project</h1>
        <p style={{ fontSize: '16px', color: '#6b7280', maxWidth: '600px', margin: '0 auto', lineHeight: '1.6' }}>
          Set up a new project to monitor construction activities in your area of interest
        </p>
      </div>

      <form onSubmit={handleSubmit} style={{ background: 'white', borderRadius: '16px', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)', overflow: 'hidden' }}>
        <div style={{ padding: '30px', borderBottom: '1px solid #e5e7eb' }}>
          <h2 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>📋 Project Information</h2>

          <div className="form-group">
            <label htmlFor="name">Project Name *</label>
            <input type="text" id="name" name="name" value={formData.name} onChange={handleChange} required placeholder="Enter project name" />
          </div>

          <div className="form-group">
            <label htmlFor="description">Description</label>
            <textarea id="description" name="description" value={formData.description} onChange={handleChange} rows="3" placeholder="Describe your project (optional)" />
          </div>

          <div className="form-group">
            <label htmlFor="location_description">Location Description</label>
            <input type="text" id="location_description" name="location_description" value={formData.location_description} onChange={handleChange} placeholder="e.g., Downtown Manhattan, NYC" />
          </div>
        </div>

        <div style={{ padding: '30px' }}>
          <h2 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>📍 Location Selection</h2>
          <p style={{ color: '#6b7280', marginBottom: '20px' }}>Click on the map to select your area of interest</p>

          <div style={{ display: 'flex', gap: '20px', marginBottom: '20px', padding: '16px', background: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <label style={{ fontSize: '12px', fontWeight: '600', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Latitude:</label>
              <span style={{ fontSize: '14px', fontWeight: '600', color: '#1f2937', fontFamily: 'Courier New, monospace' }}>{formData.latitude.toFixed(6)}</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <label style={{ fontSize: '12px', fontWeight: '600', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Longitude:</label>
              <span style={{ fontSize: '14px', fontWeight: '600', color: '#1f2937', fontFamily: 'Courier New, monospace' }}>{formData.longitude.toFixed(6)}</span>
            </div>
          </div>

          <div style={{ borderRadius: '8px', overflow: 'hidden', border: '1px solid #e2e8f0' }}>
            <MapContainer center={[formData.latitude, formData.longitude]} zoom={10} style={{ height: '400px', width: '100%' }}>
              <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" attribution='&copy; OpenStreetMap contributors' />
              <Marker position={[formData.latitude, formData.longitude]} />
              <LocationPicker />
            </MapContainer>
          </div>
        </div>

        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '16px', padding: '30px', background: '#f8fafc' }}>
          <button type="button" onClick={() => navigate('/dashboard')} style={{ padding: '12px 24px', background: 'white', color: '#6b7280', border: '1px solid #d1d5db', borderRadius: '8px', fontWeight: '600', cursor: 'pointer', transition: 'all 0.2s ease' }}>
            Cancel
          </button>
          <button type="submit" disabled={loading} style={{ padding: '12px 24px', background: 'linear-gradient(135deg, #10b981, #059669)', color: 'white', border: 'none', borderRadius: '8px', fontWeight: '600', cursor: 'pointer', transition: 'all 0.2s ease' }}>
            {loading ? 'Creating...' : 'Create Project'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default CreateProject;
