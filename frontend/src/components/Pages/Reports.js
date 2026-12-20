import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-toastify';
import { projectService } from '../../services/projectService';
import LoadingSpinner from '../Common/LoadingSpinner';
import { IconFileText } from '../Common/Icons';

const Reports = () => {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);

  useEffect(() => {
    projectService.getProjects()
      .then((response) => setProjects(response.data))
      .catch(() => toast.error('Failed to load projects'))
      .finally(() => setLoading(false));
  }, []);

  const generate = async (projectId) => {
    setBusyId(projectId);
    try {
      toast.info('Generating report...');
      await projectService.generateReport(projectId);
      toast.success('Report downloaded');
    } catch (error) {
      toast.error('Failed to generate report');
    } finally {
      setBusyId(null);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Reports</h1>
          <p>Download PDF analysis reports for your projects</p>
        </div>
      </div>
      {projects.length === 0 ? (
        <div className="empty-panel">
          <div className="empty-glyph"><IconFileText size={26} /></div>
          <h3>No reports yet</h3>
          <p>Create a project and run an analysis before generating a report.</p>
          <Link to="/create-project" className="btn btn-primary">New Project</Link>
        </div>
      ) : (
        <div className="page-card" style={{ padding: 0 }}>
          {projects.map((project) => (
            <div key={project.id} style={{ display: 'flex', justifyContent: 'space-between', gap: '12px', alignItems: 'center', padding: '16px 18px', borderBottom: '1px solid #E8EEF5' }}>
              <div>
                <div style={{ fontWeight: 700, color: '#0F172A' }}>{project.name}</div>
                <div style={{ fontSize: '13px', color: '#64748B' }}>{project.result_count || 0} analyses · {project.location_description || 'No location label'}</div>
              </div>
              <button type="button" className="btn btn-primary btn-sm" disabled={busyId === project.id} onClick={() => generate(project.id)}>
                {busyId === project.id ? 'Generating...' : 'Generate Report'}
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default Reports;
