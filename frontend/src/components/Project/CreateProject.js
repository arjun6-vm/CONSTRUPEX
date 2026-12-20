import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import { projectService } from '../../services/projectService';
import L from 'leaflet';
import { IconSatellite, IconFileText, IconMapPin, IconArrowRight } from '../Common/Icons';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const CreateProject = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    location_description: '',
    latitude: 40.7128,
    longitude: -74.006,
  });
  const [loading, setLoading] = useState(false);

  const LocationPicker = () => {
    useMapEvents({
      click(e) {
        const { lat, lng } = e.latlng;
        setFormData((prev) => ({ ...prev, latitude: lat, longitude: lng }));
      },
    });
    return null;
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const goReview = () => {
    if (!formData.name.trim()) {
      toast.error('Project name is required');
      return;
    }
    setStep(3);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.name.trim()) {
      toast.error('Project name is required');
      setStep(1);
      return;
    }
    setLoading(true);
    try {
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
    <div className="create-shell">
      <form className="create-card" onSubmit={handleSubmit}>
        <div className="create-intro">
          <span className="brand-mark"><IconSatellite size={16} /></span>
          <div>
            <h1>Create New Detection Project</h1>
            <p>Set up a new project to monitor construction activities in your area of interest.</p>
          </div>
        </div>

        <div className="stepper">
          {[
            { n: 1, label: 'Project Details' },
            { n: 2, label: 'Select Location' },
            { n: 3, label: 'Review & Create' },
          ].map((item, idx) => (
            <React.Fragment key={item.n}>
              {idx > 0 && <span className="step-line" />}
              <button
                type="button"
                className={`step ${step === item.n ? 'active' : ''} ${step > item.n ? 'done' : ''}`}
                onClick={() => {
                  if (item.n === 3) goReview();
                  else setStep(item.n);
                }}
              >
                <i>{item.n}</i>
                {item.label}
              </button>
            </React.Fragment>
          ))}
        </div>

        {step === 3 ? (
          <div className="review-list">
            <div><span>Project Name</span><strong>{formData.name}</strong></div>
            <div><span>Description</span><strong>{formData.description || '—'}</strong></div>
            <div><span>Location</span><strong>{formData.location_description || '—'}</strong></div>
            <div><span>Coordinates</span><strong>{formData.latitude.toFixed(6)}, {formData.longitude.toFixed(6)}</strong></div>
          </div>
        ) : (
          <div className="create-grid">
            <section className="panel">
              <h2 style={{ color: '#C2410C' }}><IconFileText size={16} /> Project Information</h2>
              <label htmlFor="name" style={{ fontSize: '13px', fontWeight: 600 }}>Project Name <span style={{ color: '#EF4444' }}>*</span></label>
              <input className="plain-input" id="name" name="name" value={formData.name} onChange={handleChange} placeholder="Enter project name" required />
              <label htmlFor="description" style={{ fontSize: '13px', fontWeight: 600 }}>Description</label>
              <textarea className="plain-area" id="description" name="description" value={formData.description} onChange={handleChange} placeholder="Describe your project (optional)" />
              <label htmlFor="location_description" style={{ fontSize: '13px', fontWeight: 600 }}>Location Description</label>
              <input className="plain-input" id="location_description" name="location_description" value={formData.location_description} onChange={handleChange} placeholder="e.g., Downtown Manhattan, NYC" style={{ marginBottom: 0 }} />
            </section>

            <section className="panel">
              <h2 style={{ color: '#1D4ED8' }}><IconMapPin size={16} /> Select Project Location</h2>
              <div className="map-frame">
                <MapContainer center={[formData.latitude, formData.longitude]} zoom={12} style={{ height: '100%', width: '100%' }}>
                  <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" attribution="&copy; OpenStreetMap" />
                  <Marker position={[formData.latitude, formData.longitude]} />
                  <LocationPicker />
                </MapContainer>
              </div>
              <div className="coord-line">
                <span><b>Latitude:</b> {formData.latitude.toFixed(6)}</span>
                <span><b>Longitude:</b> {formData.longitude.toFixed(6)}</span>
              </div>
            </section>
          </div>
        )}

        <div className="create-footer">
          {step === 3 ? (
            <button type="button" className="btn btn-secondary" onClick={() => setStep(1)}>Back</button>
          ) : (
            <Link to="/dashboard" className="btn btn-secondary">Cancel</Link>
          )}
          {step === 3 ? (
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Creating...' : 'Create Project'}
            </button>
          ) : (
            <button type="button" className="btn btn-primary" onClick={goReview}>
              Next: Review
              <IconArrowRight size={15} />
            </button>
          )}
        </div>
      </form>
    </div>
  );
};

export default CreateProject;
