import React from 'react';

const topics = [
  { title: 'Create a project', body: 'Name the site, drop a pin on the map, and review the coordinates before creating the workspace.' },
  { title: 'Satellite segmentation', body: 'Open a project, go to Segmentation, and upload a satellite image. The model outlines buildings, roads, water, and land cover.' },
  { title: 'Change detection', body: 'Upload a before image and an after image of the same area, then compare them to measure new construction.' },
  { title: 'Reports', body: 'Generate a PDF report from the project header or the Reports page after an analysis has been saved.' },
];

const Help = () => (
  <div className="page">
    <div className="page-head">
      <div>
        <h1>Help &amp; Support</h1>
        <p>How to monitor construction activity with Construpex</p>
      </div>
    </div>
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '14px' }}>
      {topics.map((topic) => (
        <article key={topic.title} className="page-card">
          <h2 style={{ fontSize: '16px', marginBottom: '8px' }}>{topic.title}</h2>
          <p style={{ color: '#475569', fontSize: '14px' }}>{topic.body}</p>
        </article>
      ))}
    </div>
  </div>
);

export default Help;
