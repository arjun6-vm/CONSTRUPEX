# Construpex

**Construpex** is a full-stack geospatial intelligence platform for monitoring, analyzing, and reporting construction activities using satellite imagery, KML/GIS boundaries, and AI/computer vision.

## Features

- **Public Landing Page (`/`)**: Overview of Construpex capabilities, 4-step workflow, and quick access to Sign Up and Login.
- **Authentication (`/login`, `/register`, `/profile`)**:
  - JWT-based registration and login.
  - Email/Gmail OTP password reset flow and profile management.
- **Dashboard (`/dashboard`)**: KPI summary cards, project search, status badges, and project management.
- **Create Project (`/create-project`)**: Interactive Leaflet OpenStreetMap coordinate picker and project metadata form.
- **Project Workspace (`/project/:projectId`)**:
  - **Overview**: Site metadata, coordinates, and file summary.
  - **Segmentation**: Satellite image upload and AI segmentation analysis.
  - **Results**: Structured detection outputs.
  - **Map View**: Esri World Imagery satellite tiles and KML boundary overlays.
  - **Change Detection**: Before/after satellite image comparison.
  - **Exports**: Automated PDF report generation and ZIP project export.

## Tech Stack

- **Frontend**: React 18, React Router, Leaflet / React Leaflet, Axios, React Toastify
- **Backend**: Flask 2.3, Flask-JWT-Extended, Flask-SQLAlchemy, GeoAlchemy2, OpenCV, PyTorch, Ultralytics, ReportLab
- **Database**: PostgreSQL + PostGIS (with SQLite fallback for local development)

## Local Development

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## Docker Deployment

```bash
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:5000`
