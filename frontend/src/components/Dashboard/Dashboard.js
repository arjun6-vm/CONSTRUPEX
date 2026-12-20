import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-toastify';
import { projectService } from '../../services/projectService';
import LoadingSpinner from '../Common/LoadingSpinner';
import ConfirmModal from '../Common/ConfirmModal';
import {
  IconPlus,
  IconFolder,
  IconLayers,
  IconSearch,
  IconActivity,
  IconMapPin,
  IconCalendar,
  IconArrowRight,
  IconSatellite,
  IconMore,
  IconClock,
} from '../Common/Icons';

const parseUtcDate = (dateString) => {
  if (!dateString) return new Date();
  const utcStr = dateString.endsWith('Z') || dateString.includes('+') ? dateString : `${dateString}Z`;
  return new Date(utcStr);
};

const satelliteThumb = (lat, lng) => {
  const dLat = 0.012;
  const dLng = 0.016;
  const bbox = `${lng - dLng},${lat - dLat},${lng + dLng},${lat + dLat}`;
  return `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=${encodeURIComponent(bbox)}&bboxSR=4326&imageSR=4326&size=420,320&format=jpg&f=image`;
};

const Dashboard = ({ user }) => {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [deleteTarget, setDeleteTarget] = useState(null);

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

  const confirmDelete = async () => {
    if (!deleteTarget) return;
    try {
      await projectService.deleteProject(deleteTarget.id);
      toast.success('Project deleted successfully');
      setDeleteTarget(null);
      fetchProjects();
    } catch (error) {
      toast.error('Failed to delete project');
    }
  };

  if (loading) return <LoadingSpinner />;

  const statusOf = (project) => {
    if (project.result_count > 0) return 'analyzed';
    if (project.file_count > 0) return 'files';
    return 'empty';
  };

  const filteredProjects = projects.filter((p) => {
    const q = searchQuery.trim().toLowerCase();
    const matchesQuery = !q || [p.name, p.description, p.location_description].some((v) => (v || '').toLowerCase().includes(q));
    const matchesStatus = statusFilter === 'all' || statusOf(p) === statusFilter;
    return matchesQuery && matchesStatus;
  });

  const recent = projects.filter((p) => parseUtcDate(p.updated_at || p.created_at) > new Date(Date.now() - 30 * 24 * 60 * 60 * 1000)).length;

  const stats = [
    { title: 'Total Projects', value: projects.length, icon: <IconFolder size={20} />, color: '#2563EB', bg: '#EFF6FF' },
    { title: 'Files Uploaded', value: projects.reduce((sum, p) => sum + (p.file_count || 0), 0), icon: <IconLayers size={20} />, color: '#EA580C', bg: '#FFF7ED' },
    { title: 'Analyses Completed', value: projects.reduce((sum, p) => sum + (p.result_count || 0), 0), icon: <IconActivity size={20} />, color: '#0F766E', bg: '#F0FDFA' },
    { title: 'Recent Activity', value: recent, icon: <IconClock size={20} />, color: '#7C3AED', bg: '#F5F3FF' },
  ];

  const badgeFor = (project) => {
    const status = statusOf(project);
    if (status === 'analyzed') return { text: 'Analyzed', cls: 'badge-success' };
    if (status === 'files') return { text: 'Files uploaded', cls: 'badge-warning' };
    return { text: 'Empty Project', cls: 'badge-neutral' };
  };

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Welcome back, {user.username}! 👋</h1>
          <p>Monitor and analyze construction activities with AI</p>
        </div>
        <Link to="/create-project" className="btn btn-primary">
          <IconPlus size={16} />
          New Project
        </Link>
      </div>

      <div className="dash-stats">
        {stats.map((stat) => (
          <div key={stat.title} className="stat-card">
            <div>
              <span>{stat.title}</span>
              <strong>{stat.value}</strong>
            </div>
            <div className="stat-icon" style={{ background: stat.bg, color: stat.color }}>{stat.icon}</div>
          </div>
        ))}
      </div>

      <div className="section-head" id="projects">
        <h2>Your Projects</h2>
        <div className="tools">
          <div className="search-wrap">
            <IconSearch size={15} />
            <input className="search-box" value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} placeholder="Search projects..." />
          </div>
          <select className="filter-box" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} aria-label="Filter projects">
            <option value="all">All Projects</option>
            <option value="empty">Empty</option>
            <option value="files">With files</option>
            <option value="analyzed">Analyzed</option>
          </select>
        </div>
      </div>

      {projects.length === 0 ? (
        <div className="empty-panel">
          <div className="empty-glyph"><IconSatellite size={28} /></div>
          <h3>No projects yet</h3>
          <p>Create a site project to upload satellite imagery and run AI analysis.</p>
          <Link to="/create-project" className="btn btn-primary"><IconPlus size={16} /> Create Your First Project</Link>
        </div>
      ) : filteredProjects.length === 0 ? (
        <div className="empty-panel"><p>No projects match your search.</p></div>
      ) : (
        filteredProjects.map((project) => {
          const badge = badgeFor(project);
          return (
            <article key={project.id} className="project-card">
              <img className="thumb" alt="" src={satelliteThumb(project.latitude, project.longitude)} />
              <div className="project-body">
                <div className="project-top">
                  <div style={{ minWidth: 0 }}>
                    <h3>{project.name}</h3>
                    <p>{project.description || 'No description provided'}</p>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span className={`badge ${badge.cls}`}>{badge.text}</span>
                    <button type="button" className="icon-btn" aria-label={`Delete ${project.name}`} onClick={() => setDeleteTarget(project)}>
                      <IconMore size={16} />
                    </button>
                  </div>
                </div>
                <div className="meta-row">
                  <span><IconMapPin size={14} /> {project.location_description || `${Number(project.latitude).toFixed(4)}, ${Number(project.longitude).toFixed(4)}`}</span>
                  <span><IconCalendar size={14} /> Created: {parseUtcDate(project.created_at).toLocaleDateString('en-GB')}</span>
                </div>
                <div>
                  <Link to={`/project/${project.id}`} className="btn btn-primary btn-sm">
                    View Project
                    <IconArrowRight size={14} />
                  </Link>
                </div>
              </div>
            </article>
          );
        })
      )}

      <ConfirmModal
        open={!!deleteTarget}
        title="Delete Project"
        message={`Are you sure you want to delete "${deleteTarget?.name}"? This action cannot be undone.`}
        confirmText="Delete Project"
        danger
        onConfirm={confirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
};

export default Dashboard;
