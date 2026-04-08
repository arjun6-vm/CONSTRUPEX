import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

class ProjectService {
  async getProjects() {
    return await axios.get(`${API_BASE_URL}/projects`);
  }

  async getProject(projectId) {
    return await axios.get(`${API_BASE_URL}/projects/${projectId}`);
  }

  async createProject(projectData) {
    return await axios.post(`${API_BASE_URL}/projects`, projectData);
  }

  async deleteProject(projectId) {
    return await axios.delete(`${API_BASE_URL}/projects/${projectId}`);
  }

  async uploadFile(projectId, formData) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  }

  async processImages(projectId) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/process-images`);
  }

  async processRoboflowImage(projectId, roboflowData) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/process-images`, roboflowData);
  }

  async submitFeedback(projectId, resultId, data) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/results/${resultId}/feedback`, data);
  }

  async runChangeDetection(projectId, data) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/change-detection`, data);
  }

  async viewKML(projectId, fileId) {
    return await axios.get(`${API_BASE_URL}/projects/${projectId}/kml/${fileId}/view`);
  }

  async predictFromKML(projectId, fileId) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/kml/${fileId}/predict`);
  }

  async generateReport(projectId) {
    try {
      const response = await axios.post(`${API_BASE_URL}/projects/${projectId}/generate-report`,
        { report_type: 'pdf' }, { responseType: 'blob' });

      // Check if the response is a blob (PDF) or an error message (JSON)
      const contentType = response.headers['content-type'];
      if (contentType && contentType.includes('application/pdf')) {
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `project_report_${projectId}.pdf`);
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
        return response;
      } else {
        // If not a PDF, it might be an error response
        throw new Error('Failed to generate PDF report');
      }
    } catch (error) {
      console.error('Error generating report:', error);
      throw error;
    }
  }

  async exportProjectZip(projectId) {
    const response = await axios.post(`${API_BASE_URL}/projects/${projectId}/export-zip`,
      {}, { responseType: 'blob' });

    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `project_${projectId}_export.zip`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
    return response;
  }

  async getProcessedImage(projectId, filename) {
    return await axios.get(`${API_BASE_URL}/projects/${projectId}/processed-image/${filename}`, {
      responseType: 'blob'
    });
  }

  async triggerModelReload() {
    return await axios.post(`${API_BASE_URL}/admin/reload-model`);
  }

  async backendInference(projectId, fileId) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/images/${fileId}/detect`);
  }

  async runManualChangeDetection(projectId, formData) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/change-detection-upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  }

  async segmentImage(projectId, data) {
    return await axios.post(`${API_BASE_URL}/projects/${projectId}/segment`, data);
  }
}

export const projectService = new ProjectService();
