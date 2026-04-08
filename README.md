# CONSTRUPEX: Advanced Spatial Analysis & Construction Auditing

**CONSTRUPEX** is a high-performance Geospatial AI platform designed for automated construction auditing, land-use classification, and temporal change detection. By integrating state-of-the-art Computer Vision with GIS processing, it provides robust, georeferenced insights for urban planning and legal compliance.

## 🚀 Key Features

*   **KML Boundary Uploads**: Define precise audit zones using standard KML files.
*   **AI-Driven Satellite Segmentation**: High-precision land-use classification (Buildings, Roads, Water, Crops, Forest) powered by **Roboflow**.
*   **Spatial Boundary Masking**: AI analysis is strictly confined to KML-defined polygons, eliminating false positives and ensuring focused audits.
*   **Temporal Change Detection**: Compare historical and current satellite imagery to identify new constructions, removals, and land-use shifts.
*   **Intelligent PDF Report Generation**: Automated generation of comprehensive audit reports with data-rich tables and visual findings.

---

## 🛠️ Installation & Setup

### Prerequisites
*   **Node.js**: v18.0+
*   **Python**: v3.10+
*   **Database**: PostgreSQL with **PostGIS** extension

### 1. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm start
```

---

## 🚦 How to Run the Audit
1. Access the dashboard at `http://localhost:3000`.
2. Upload a **KML file** to define your target area.
3. Upload satellite imagery for the "Before" and "After" states.
4. Run the **AI Analysis** to generate segmentation masks and change detection results.
5. Review the georeferenced findings and export the **Final Audit Report (PDF)**.

---
© 2026 CONSTRUPEX Spatial Systems
