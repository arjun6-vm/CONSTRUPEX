import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-toastify';
import { projectService } from '../../services/projectService';
import LoadingSpinner from '../Common/LoadingSpinner';

const parseUtcDate = (dateString) => {
  if (!dateString) return new Date();
  const utcStr = dateString.endsWith('Z') || dateString.includes('+') ? dateString : `${dateString}Z`;
  return new Date(utcStr);
};

const Dashboard = ({ user }) => {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProjects();
  }, []);

  const fetchProjects = async () => {
    try {
      const response = await projectService.getProjects();
      setProjects(response.data);
    } catch (error) {
      toast.error('Failed to fetch projects');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteProject = async (projectId) => {
    if (window.confirm('Are you sure you want to delete this project?')) {
      try {
        await projectService.deleteProject(projectId);
        toast.success('Project deleted successfully');
        fetchProjects();
      } catch (error) {
        toast.error('Failed to delete project');
      }
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div style={{ padding: '30px', maxWidth: '1200px', margin: '0 auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '40px', paddingBottom: '20px', borderBottom: '1px solid #e5e7eb' }}>
        <div>
          <h1 style={{ fontSize: '32px', fontWeight: '700', color: '#1f2937', marginBottom: '8px' }}>Welcome back, {user.username}! 👋</h1>
          <p style={{ fontSize: '16px', color: '#6b7280' }}>Monitor and analyze construction activities using satellite imagery</p>
        </div>
        <Link to="/create-project" style={{ background: 'linear-gradient(135deg, #10b981, #059669)', color: 'white', padding: '12px 24px', borderRadius: '8px', textDecoration: 'none', fontWeight: '600', transition: 'all 0.2s ease', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '18px', fontWeight: '700' }}>+</span> New Project
        </Link>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '20px', marginBottom: '40px' }}>
        {[
          { title: 'Total Projects', value: projects.length, icon: '📊', color: 'blue' },
          { title: 'Files Uploaded', value: projects.reduce((sum, project) => sum + project.file_count, 0), icon: '📁', color: 'green' },
          { title: 'Analyses Completed', value: projects.reduce((sum, project) => sum + project.result_count, 0), icon: '🔍', color: 'purple' },
          { title: 'Recent Activity', value: projects.filter(p => parseUtcDate(p.updated_at) > new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)).length, icon: '⚡', color: 'orange' }
        ].map((stat, idx) => (
          <div key={idx} style={{ background: 'white', padding: '24px', borderRadius: '16px', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)', transition: 'all 0.3s ease' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div>
                <h3 style={{ fontSize: '14px', fontWeight: '600', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.5px', margin: '0 0 8px 0' }}>{stat.title}</h3>
                <p style={{ fontSize: '32px', fontWeight: '700', color: '#1f2937', margin: 0, lineHeight: '1.2' }}>{stat.value}</p>
              </div>
              <div style={{ fontSize: '32px', opacity: '0.8' }}>{stat.icon}</div>
            </div>
          </div>
        ))}
      </div>

      <div style={{ marginBottom: '40px' }}>
        <div style={{ marginBottom: '24px' }}>
          <h2 style={{ fontSize: '24px', fontWeight: '700', color: '#1f2937', marginBottom: '8px' }}>Your Projects</h2>
          <p style={{ color: '#6b7280', fontSize: '16px' }}>Manage and monitor your construction detection projects</p>
        </div>

        {projects.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '60px 20px', background: 'white', borderRadius: '16px', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)' }}>
            <div style={{ fontSize: '64px', marginBottom: '20px' }}>🏗️</div>
            <h3 style={{ fontSize: '24px', fontWeight: '700', color: '#1f2937', marginBottom: '12px' }}>No Projects Yet</h3>
            <p style={{ fontSize: '16px', color: '#6b7280', marginBottom: '24px' }}>Create your first project to start monitoring construction activities</p>
            <Link to="/create-project" style={{ background: 'linear-gradient(135deg, #3b82f6, #1d4ed8)', color: 'white', padding: '12px 24px', borderRadius: '8px', textDecoration: 'none', fontWeight: '600', transition: 'all 0.2s ease' }}>
              Create Your First Project
            </Link>
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: '24px' }}>
            {projects.map(project => (
              <div key={project.id} style={{ background: 'white', borderRadius: '16px', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)', overflow: 'hidden', transition: 'all 0.3s ease', border: '1px solid #f3f4f6' }}>
                <div style={{ padding: '20px', borderBottom: '1px solid #f3f4f6' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <div style={{ flex: 1 }}>
                      <h3 style={{ fontSize: '18px', fontWeight: '700', color: '#1f2937', marginBottom: '8px', lineHeight: '1.2' }}>{project.name}</h3>
                      <p style={{ fontSize: '14px', color: '#6b7280', lineHeight: '1.4', margin: 0 }}>{project.description || 'No description provided'}</p>
                    </div>
                    <div style={{
                      backgroundColor: project.result_count > 0 ? '#10b981' : project.file_count > 0 ? '#f59e0b' : '#6b7280',
                      color: 'white', padding: '4px 8px', borderRadius: '12px', fontSize: '12px', fontWeight: '600', marginLeft: '16px'
                    }}>
                      {project.result_count > 0 ? 'Analyzed' : project.file_count > 0 ? 'Files uploaded' : 'Empty project'}
                    </div>
                  </div>
                </div>

                <div style={{ padding: '16px 20px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '14px', color: '#6b7280' }}>
                    <span>📍</span>
                    <span>{project.location_description || `${project.latitude.toFixed(4)}, ${project.longitude.toFixed(4)}`}</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '14px', color: '#6b7280' }}>
                    <span>📅</span>
                    <span>Created {parseUtcDate(project.created_at).toLocaleDateString()}</span>
                  </div>
                </div>

                <div style={{ padding: '16px 20px', display: 'flex', justifyContent: 'space-around', background: '#f8fafc', borderTop: '1px solid #f3f4f6', borderBottom: '1px solid #f3f4f6' }}>
                  {[
                    { value: project.image_files, label: 'Images' },
                    { value: project.kml_files, label: 'KML Files' },
                    { value: project.result_count, label: 'Analyses' }
                  ].map((stat, idx) => (
                    <div key={idx} style={{ textAlign: 'center' }}>
                      <div style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', lineHeight: '1.2' }}>{stat.value}</div>
                      <div style={{ fontSize: '12px', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.5px', marginTop: '4px' }}>{stat.label}</div>
                    </div>
                  ))}
                </div>

                <div style={{ padding: '16px 20px', display: 'flex', gap: '12px', alignItems: 'center' }}>
                  <Link
                    to={`/project/${project.id}`}
                    style={{ flex: 1, padding: '8px 16px', background: 'linear-gradient(135deg, #3b82f6, #1d4ed8)', color: 'white', textDecoration: 'none', borderRadius: '6px', fontSize: '14px', fontWeight: '600', textAlign: 'center', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px' }}
                  >
                    <span>👁️</span>
                    View Project
                  </Link>
                  <button
                    onClick={() => handleDeleteProject(project.id)}
                    style={{ padding: '8px 12px', background: '#fef2f2', color: '#ef4444', border: '1px solid #fecaca', borderRadius: '6px', cursor: 'pointer', fontSize: '14px', fontWeight: '600', display: 'flex', alignItems: 'center', gap: '6px' }}
                    title="Delete project"
                  >
                    <span>🗑️</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
