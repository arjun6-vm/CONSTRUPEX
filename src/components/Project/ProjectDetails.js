import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { projectService } from '../../services/projectService';
import { imageService } from '../../services/imageService';
import LoadingSpinner from '../Common/LoadingSpinner';

const ProjectDetails = ({ user }) => {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');
  const [processing, setProcessing] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [processedImage, setProcessedImage] = useState(null);
  const [renderedImage, setRenderedImage] = useState(null);
  const [displayOptions, setDisplayOptions] = useState({
    labelMode: 'all',
    confidenceMode: 'show',
    boxMode: 'show',
    censorMode: 'off',
    confidenceThreshold: 0.5
  });
  const processedImageRef = useRef(null);
  const [originalImage, setOriginalImage] = useState(null);

  useEffect(() => {
    fetchProjectDetails();
  }, [projectId]);

  const fetchProjectDetails = async () => {
    try {
      const response = await projectService.getProject(projectId);
      setProject(response.data);
    } catch (error) {
      toast.error('Failed to fetch project details');
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  };

  const handleFileChange = (event) => {
    setSelectedFiles(Array.from(event.target.files));
  };

  const getFileType = (filename) => {
    const ext = filename.split('.').pop().toLowerCase();
    const imageExtensions = ['jpg', 'jpeg', 'png', 'tiff', 'tif', 'geotiff'];
    const kmlExtensions = ['kml', 'kmz'];

    if (imageExtensions.includes(ext)) {
      return 'image';
    } else if (kmlExtensions.includes(ext)) {
      return 'kml';
    } else {
      return null;
    }
  };

  const handleUploadFiles = async () => {
    if (!selectedFiles.length) {
      toast.error('Please select files to upload.');
      return;
    }

    setUploading(true);
    const formData = new FormData();
    selectedFiles.forEach(file => {
      const fileType = getFileType(file.name);
      if (fileType) {
        formData.append('file', file);
        formData.append('file_type', fileType);
      } else {
        toast.error(`Unsupported file type for ${file.name}. Only image and KML files are allowed.`);
      }
    });

    try {
      await projectService.uploadFile(projectId, formData);
      toast.success('Files uploaded successfully!');
      setSelectedFiles([]);
      fetchProjectDetails();
    } catch (error) {
      toast.error('Failed to upload files.');
      console.error('Upload error:', error);
    } finally {
      setUploading(false);
    }
  };

  const handleProcessImages = async () => {
    setProcessing(true);
    try {
      await projectService.processImages(projectId);
      toast.success('Images processed successfully!');
      fetchProjectDetails();
    } catch (error) {
      toast.error('Failed to process images');
    } finally {
      setProcessing(false);
    }
  };
  
  const handleProcessImageWithRoboflow = async () => {
    if (!selectedFiles.length) {
      toast.error('Please select an image to process.');
      return;
    }
    
    const file = selectedFiles[0];
    if (getFileType(file.name) !== 'image') {
      toast.error('Please select a valid image file.');
      return;
    }
    
    setProcessing(true);
    try {
      // Display the original image
      const reader = new FileReader();
      reader.onload = (e) => {
        setOriginalImage(e.target.result);
      };
      reader.readAsDataURL(file);
      
      // Get base64 image data first
      const imageBase64 = await new Promise((resolve) => {
        const imgReader = new FileReader();
        imgReader.onload = (e) => resolve(e.target.result);
        imgReader.readAsDataURL(file);
      });
      
      // Process the image with Roboflow
      const result = await imageService.processImage(file);
      console.log('Roboflow API response:', result);
      
      if (result && result.predictions) {
        // Save the processed image data to the backend
        const dataToSave = {
          ...result,
          filename: file.name,
          image: imageBase64 // Include the base64 image data
        };
        
        // Send the Roboflow data to our backend for saving
        await projectService.processRoboflowImage(projectId, dataToSave);
        
        setProcessedImage(result);
        toast.success('Image processed and saved successfully!');
        fetchProjectDetails(); // Refresh project data to show new results
        setActiveTab('results'); // Switch to results tab to show the saved image
      } else {
        toast.error('No predictions found in the Roboflow response.');
      }
    } catch (error) {
      console.error('Roboflow processing error:', error);
      toast.error('Failed to process image with Roboflow.');
    } finally {
      setProcessing(false);
    }
  };
  
  // Effect to render the processed image with current display options
  useEffect(() => {
    const renderImage = async () => {
      if (processedImage && processedImage.predictions && processedImageRef.current) {
        try {
          const options = {
            drawLabels: displayOptions.labelMode === 'all',
            drawConfidence: displayOptions.confidenceMode === 'show',
            drawBoxes: displayOptions.boxMode === 'show',
            censorPredictions: displayOptions.censorMode === 'on',
            confidenceThreshold: displayOptions.confidenceThreshold
          };
          
          const renderedDataUrl = await imageService.renderPredictions(
            processedImageRef.current,
            processedImage.predictions,
            options
          );
          
          setRenderedImage(renderedDataUrl);
        } catch (error) {
          console.error('Error rendering predictions:', error);
          toast.error('Failed to render predictions on image');
        }
      }
    };
    
    renderImage();
  }, [processedImage, displayOptions]);

  const renderResults = () => {
    if (!project.results || project.results.length === 0) {
      return (
        <div className="p-6 text-center">
          <p className="text-gray-500">No processed images yet. Upload and process images to see results here.</p>
        </div>
      );
    }

    return (
      <div className="p-6">
        <h2 className="text-2xl font-bold mb-4">Processing Results</h2>
        
        {originalImage && (
          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-2">Original Image</h3>
            <img 
              src={originalImage} 
              alt="Original" 
              className="w-full h-auto rounded-md"
            />
          </div>
        )}
        
        {processedImage && (
          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-2">Processed Image</h3>
            <img 
              src={processedImage.image ? `data:image/jpeg;base64,${processedImage.image}` : processedImage.predictions ? processedImage.predictions[0].image : ''} 
              alt="Processed" 
              className="w-full h-auto rounded-md"
            />
            
            {processedImage.predictions && (
              <div className="mt-4">
                <h4 className="font-medium">Detections:</h4>
                <ul className="list-disc pl-5 mt-2">
                  {processedImage.predictions.map((pred, idx) => (
                    <li key={idx}>
                      {pred.class} - Confidence: {(pred.confidence * 100).toFixed(2)}%
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
        
        {/* Display all processed images with project details */}
        <div className="mt-8">
          <h3 className="text-xl font-bold mb-4">All Processed Images</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {project.results.map((result, index) => (
              <div key={index} className="border rounded-lg overflow-hidden shadow-sm">
                <div className="p-4 bg-gray-50 border-b">
                  <h4 className="font-semibold text-lg">Result #{result.id}</h4>
                  <div className="text-sm text-gray-600 mt-1">
                    <p><span className="font-medium">Project:</span> {project.name}</p>
                    <p><span className="font-medium">Location:</span> {project.location_description}</p>
                    <p><span className="font-medium">Created:</span> {new Date(project.created_at).toLocaleString()}</p>
                    <p><span className="font-medium">Processed:</span> {new Date(result.processed_at).toLocaleString()}</p>
                  </div>
                </div>
                <div className="p-4">
                  {result.processed_image_paths ? 
                    result.processed_image_paths.map((imagePath, imgIndex) => (
                      <div key={imgIndex} className="mb-4">
                        <img 
                          src={`http://localhost:5000/api/projects/${project.id}/processed-image/${typeof imagePath === 'string' ? imagePath.split('/').pop() : imagePath}`}
                          alt={`Processed Image ${imgIndex + 1}`}
                          className="w-full h-auto rounded-md"
                          onError={(e) => {
                            console.error('Image failed to load:', e);
                            e.target.src = 'https://via.placeholder.com/400x300?text=Image+Not+Found';
                          }}
                        />
                      </div>
                    )) : 
                    result.processed_image_path && (
                      <div className="mb-4">
                        <img 
                          src={`http://localhost:5000/api/projects/${project.id}/processed-image/${typeof result.processed_image_path === 'string' ? 
                            (result.processed_image_path.includes(',') ? 
                              result.processed_image_path.split(',')[0].split('/').pop() : 
                              result.processed_image_path.split('/').pop()) : 
                            result.processed_image_path}`}
                          alt="Processed Image"
                          className="w-full h-auto rounded-md"
                          onError={(e) => {
                            console.error('Image failed to load:', e);
                            e.target.src = 'https://via.placeholder.com/400x300?text=Image+Not+Found';
                          }}
                        />
                      </div>
                    )
                  }
                  {result.detection_data && result.detection_data.predictions && (
                    <div className="mt-2">
                      <h5 className="font-medium mb-1">Detections:</h5>
                      <ul className="list-disc pl-5">
                        {result.detection_data.predictions.map((pred, predIndex) => (
                          <li key={predIndex} className="text-sm">
                            {pred.class} - Confidence: {(pred.confidence * 100).toFixed(2)}%
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  };
  
  const handleDeleteProject = async () => {
    if (window.confirm('Are you sure you want to delete this project?')) {
      try {
        await projectService.deleteProject(projectId);
        toast.success('Project deleted successfully');
        navigate('/dashboard');
      } catch (error) {
        toast.error('Failed to delete project');
      }
    }
  };

  const renderUploadSection = () => {
    return (
      <div className="p-4">
        <h2 className="text-2xl font-bold mb-4">Upload Files</h2>
        <div className="mb-4">
          <input 
            type="file" 
            multiple 
            onChange={handleFileChange} 
            className="mb-4 p-2 border rounded"
          />
        </div>
        
        <div className="flex flex-wrap gap-4">
          <button
            onClick={handleUploadFiles}
            disabled={uploading || !selectedFiles.length}
            className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 disabled:opacity-50"
          >
            {uploading ? 'Uploading...' : 'Upload Files'}
          </button>
          
          <button
            onClick={handleProcessImageWithRoboflow}
            disabled={processing || !selectedFiles.length}
            className="bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600 disabled:opacity-50"
          >
            {processing ? 'Processing...' : 'Process with Roboflow'}
          </button>
        </div>
      </div>
    );
  };
  
  if (loading) return <LoadingSpinner />;
  if (!project) return <div style={{ textAlign: 'center', padding: '60px 20px' }}><h2>Project not found</h2></div>;

  const imageFiles = project.files.filter(f => f.file_type === 'image');
  const kmlFiles = project.files.filter(f => f.file_type === 'kml');

  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '30px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '30px', padding: '30px', background: 'white', borderRadius: '16px', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)' }}>
        <div>
          <h1 style={{ fontSize: '28px', fontWeight: '700', color: '#1f2937', marginBottom: '8px' }}>🏗️ {project.name}</h1>
          <p style={{ fontSize: '16px', color: '#6b7280', marginBottom: '16px' }}>{project.description || 'No description provided'}</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '16px', fontSize: '14px', color: '#6b7280' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>📍 {project.location_description}</span>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>📅 Created: {new Date(project.created_at).toLocaleDateString()}</span>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>📊 {project.files ? project.files.length : 0} files, {project.results ? project.results.length : 0} analyses</span>
          </div>
        </div>
        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
          <button onClick={() => {
  try {
    toast.info('Generating report...');
    projectService.generateReport(projectId)
      .then(() => toast.success('Report generated successfully!'))
      .catch(error => toast.error('Failed to generate report: ' + (error.message || 'Unknown error')));
  } catch (error) {
    toast.error('Failed to generate report: ' + (error.message || 'Unknown error'));
  }
}} className="btn btn-primary">📄 Generate Report</button>
          <button onClick={() => projectService.exportProjectZip(projectId)} className="btn btn-primary">📦 Export ZIP</button>
          <button onClick={handleDeleteProject} style={{ padding: '10px 16px', background: 'linear-gradient(135deg, #ef4444, #dc2626)', color: 'white', border: 'none', borderRadius: '6px', fontSize: '14px', fontWeight: '600', cursor: 'pointer', transition: 'all 0.2s ease' }}>
            🗑️ Delete Project
          </button>
        </div>
      </div>

      <div style={{ display: 'flex', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)', marginBottom: '30px', overflow: 'hidden' }}>
        {['overview', 'roboflow', 'results', 'map-view'].map(tab => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            style={{ flex: 1, padding: '16px 20px', background: 'none', border: 'none', fontSize: '14px', fontWeight: '600', color: activeTab === tab ? '#3b82f6' : '#6b7280', cursor: 'pointer', transition: 'all 0.2s ease', borderBottom: activeTab === tab ? '3px solid #3b82f6' : '3px solid transparent' }}
          >
            {tab === 'overview' && '📊 Overview'}

            {tab === 'roboflow' && '🤖 Roboflow'}
            {tab === 'results' && `📈 Results (${project.results.length})`}
            {tab === 'map-view' && '🌍 Map View'}
          </button>
        ))}
      </div>

      <div style={{ background: 'white', borderRadius: '16px', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)', minHeight: '400px', padding: '30px' }}>

        {activeTab === 'overview' && (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))', gap: '24px' }}>
            <div style={{ background: '#f8fafc', padding: '24px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '700', color: '#1f2937', marginBottom: '16px' }}>📍 Project Location</h3>
              <p style={{ marginBottom: '8px', color: '#4b5563' }}><strong>Coordinates:</strong> {project.latitude.toFixed(6)}, {project.longitude.toFixed(6)}</p>
              <p style={{ marginBottom: '8px', color: '#4b5563' }}><strong>Description:</strong> {project.location_description || 'No description'}</p>
            </div>
            <div style={{ background: '#f8fafc', padding: '24px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '700', color: '#1f2937', marginBottom: '16px' }}>📁 File Summary</h3>
              <div style={{ display: 'flex', gap: '24px' }}>
                <div style={{ textAlign: 'center' }}>
                  <span style={{ display: 'block', fontSize: '24px', fontWeight: '700', color: '#3b82f6' }}>{imageFiles.length}</span>
                  <span style={{ fontSize: '12px', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Satellite Images</span>
                </div>
                <div style={{ textAlign: 'center' }}>
                  <span style={{ display: 'block', fontSize: '24px', fontWeight: '700', color: '#3b82f6' }}>{kmlFiles.length}</span>
                  <span style={{ fontSize: '12px', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.5px' }}>KML Files</span>
                </div>
              </div>
            </div>
          </div>
        )}



        {activeTab === 'roboflow' && (
          <div>
            <h3 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>🤖 Roboflow Image Processing</h3>
            <div style={{ marginBottom: '40px', padding: '24px', background: '#f8fafc', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
              <h4 style={{ fontSize: '16px', fontWeight: '600', color: '#4b5563', marginBottom: '12px' }}>Upload Image for Processing</h4>
              <input type="file" onChange={handleFileChange} style={{ marginBottom: '16px', display: 'block' }} />
              <button 
                onClick={handleProcessImageWithRoboflow}
                disabled={processing || !selectedFiles.length}
                style={{ background: 'linear-gradient(135deg, #10b981, #059669)', color: 'white', border: 'none', padding: '12px 24px', borderRadius: '8px', fontWeight: '600', cursor: 'pointer', transition: 'all 0.2s ease' }}
              >
                {processing ? 'Processing...' : 'Process with Roboflow'}
              </button>
            </div>
            
            {originalImage && (
              <div style={{ marginTop: '30px' }}>
                <h4 style={{ fontSize: '18px', fontWeight: '700', color: '#1f2937', marginBottom: '16px' }}>Processing Results</h4>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '24px' }}>
                  <div style={{ background: '#fff', border: '1px solid #e5e7eb', borderRadius: '8px', padding: '16px', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
                    <h5 style={{ fontSize: '16px', fontWeight: '600', color: '#4b5563', marginBottom: '12px' }}>Original Image</h5>
                    <img src={originalImage} alt="Original" style={{ width: '100%', borderRadius: '4px' }} />
                  </div>
                  
                  {processedImage && (
                    <div style={{ background: '#fff', border: '1px solid #e5e7eb', borderRadius: '8px', padding: '16px', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
                      <h5 style={{ fontSize: '16px', fontWeight: '600', color: '#4b5563', marginBottom: '12px' }}>Processed Image</h5>
                      
                      <div style={{ marginBottom: '16px' }}>
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', marginBottom: '10px' }}>
                          <div>
                            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '4px' }}>Label Display Mode:</label>
                            <select 
                              value={displayOptions.labelMode} 
                              onChange={(e) => setDisplayOptions({...displayOptions, labelMode: e.target.value})}
                              style={{ padding: '6px 10px', borderRadius: '4px', border: '1px solid #d1d5db' }}
                            >
                              <option value="all">Draw Labels</option>
                              <option value="none">Hide Labels</option>
                            </select>
                          </div>
                          
                          <div>
                            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '4px' }}>Confidence Display:</label>
                            <select 
                              value={displayOptions.confidenceMode} 
                              onChange={(e) => setDisplayOptions({...displayOptions, confidenceMode: e.target.value})}
                              style={{ padding: '6px 10px', borderRadius: '4px', border: '1px solid #d1d5db' }}
                            >
                              <option value="show">Draw Confidence</option>
                              <option value="hide">Hide Confidence</option>
                            </select>
                          </div>
                          
                          <div>
                            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '4px' }}>Box Display:</label>
                            <select 
                              value={displayOptions.boxMode} 
                              onChange={(e) => setDisplayOptions({...displayOptions, boxMode: e.target.value})}
                              style={{ padding: '6px 10px', borderRadius: '4px', border: '1px solid #d1d5db' }}
                            >
                              <option value="show">Draw Boxes</option>
                              <option value="hide">Hide Boxes</option>
                            </select>
                          </div>
                          
                          <div>
                            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '4px' }}>Censor Mode:</label>
                            <select 
                              value={displayOptions.censorMode} 
                              onChange={(e) => setDisplayOptions({...displayOptions, censorMode: e.target.value})}
                              style={{ padding: '6px 10px', borderRadius: '4px', border: '1px solid #d1d5db' }}
                            >
                              <option value="off">No Censoring</option>
                              <option value="on">Censor Predictions</option>
                            </select>
                          </div>
                        </div>
                        
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
                          <label style={{ fontSize: '14px', fontWeight: '500' }}>Confidence Threshold: {displayOptions.confidenceThreshold * 100}%</label>
                          <input 
                            type="range" 
                            min="0" 
                            max="1" 
                            step="0.05"
                            value={displayOptions.confidenceThreshold}
                            onChange={(e) => setDisplayOptions({...displayOptions, confidenceThreshold: parseFloat(e.target.value)})}
                            style={{ width: '200px' }}
                          />
                        </div>
                      </div>
                      
                      <img 
                        ref={processedImageRef}
                        src={renderedImage || originalImage} 
                        alt="Processed" 
                        style={{ width: '100%', borderRadius: '4px' }} 
                      />
                    </div>
                  )}
                </div>
                
                {processedImage && processedImage.predictions && (
                  <div style={{ marginTop: '16px', background: '#f8fafc', padding: '16px', borderRadius: '8px' }}>
                    <h6 style={{ fontSize: '14px', fontWeight: '600', color: '#4b5563', marginBottom: '8px' }}>Detections:</h6>
                    <ul style={{ paddingLeft: '20px' }}>
                      {processedImage.predictions.map((pred, idx) => (
                        <li key={idx} style={{ marginBottom: '4px' }}>
                          {pred.class} - Confidence: {(pred.confidence * 100).toFixed(2)}%
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
            
            {!originalImage && !processedImage && (
              <p>Upload and process an image to see results here.</p>
            )}
          </div>
        )}
        
        {activeTab === 'results' && (
          <div>
            <h3 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>📈 Analysis Results</h3>
            {!project.results || project.results.length === 0 ? (
              <p>No analysis results yet. Process your files to see results here.</p>
            ) : (
              <div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '20px', marginBottom: '30px' }}>
                  {project.results.map(result => {
                    // Check if result has processed_image_paths
                    const hasProcessedImages = result.processed_image_paths && result.processed_image_paths.length > 0;
                    
                    return (
                      <div key={result.id} style={{ background: '#f8fafc', padding: '20px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
                        <h4 style={{ fontSize: '16px', fontWeight: '700', color: '#1f2937', marginBottom: '12px' }}>{result.result_type.replace('_', ' ').toUpperCase()}</h4>
                        <p style={{ color: '#6b7280', marginBottom: '8px' }}>Confidence: {(result.confidence_score * 100).toFixed(1)}%</p>
                        <p style={{ color: '#6b7280', marginBottom: '8px' }}>Processed: {new Date(result.processed_at).toLocaleString()}</p>
                        {hasProcessedImages && (
                          <p style={{ color: '#3b82f6', marginBottom: '8px' }}>
                            {result.processed_image_paths.length} processed image(s) available
                          </p>
                        )}
                      </div>
                    );
                  })}
                </div>
                
                <h4 style={{ fontSize: '18px', fontWeight: '700', color: '#1f2937', marginBottom: '16px' }}>All Processed Images</h4>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '24px' }}>
                  {project.results
                    .filter(result => result.processed_image_paths && result.processed_image_paths.length > 0)
                    .flatMap(result => {
                      return result.processed_image_paths.map((imagePath, idx) => {
                        return {
                          id: `${result.id}-${idx}`,
                          imagePath: imagePath,
                          resultId: result.id,
                          confidence: result.confidence_score,
                          processedAt: result.processed_at,
                          resultType: result.result_type,
                          predictions: result.detection_data && result.detection_data[idx] ? result.detection_data[idx] : []
                        };
                      });
                    })
                    .map(item => (
                      <div key={item.id} style={{ background: '#fff', border: '1px solid #e5e7eb', borderRadius: '8px', padding: '16px', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
                        <h5 style={{ fontSize: '16px', fontWeight: '600', color: '#4b5563', marginBottom: '12px' }}>
                          {item.resultType.replace('_', ' ').toUpperCase()} - {(item.confidence * 100).toFixed(1)}%
                        </h5>
                        <img 
                          src={`/api/projects/${projectId}/processed-image/${item.imagePath}`} 
                          alt="Processed" 
                          style={{ width: '100%', borderRadius: '4px', marginBottom: '12px' }} 
                          onError={(e) => {
                            e.target.onerror = null;
                            e.target.src = 'https://via.placeholder.com/400x300?text=Image+Not+Available';
                          }}
                        />
                        <p style={{ color: '#6b7280', fontSize: '14px', marginBottom: '8px' }}>
                          Processed: {new Date(item.processedAt).toLocaleString()}
                        </p>
                        {item.predictions && item.predictions.length > 0 && (
                          <div style={{ marginTop: '12px' }}>
                            <h6 style={{ fontSize: '14px', fontWeight: '600', color: '#4b5563', marginBottom: '8px' }}>Detections:</h6>
                            <ul style={{ paddingLeft: '20px', fontSize: '14px' }}>
                              {item.predictions.map((pred, idx) => (
                                <li key={idx} style={{ marginBottom: '4px' }}>
                                  {pred.class} - Confidence: {(pred.confidence * 100).toFixed(2)}%
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'map-view' && (
          <div>
            <h3 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>🌍 Map Visualization</h3>
            <p style={{ marginBottom: '20px' }}>View and analyze KML/KMZ files on the map.</p>
            <iframe 
              src="https://kmzview.com/"
              width="100%"
              height="600px"
              title="KMZ Viewer"
              style={{ border: '1px solid #e5e7eb', borderRadius: '8px' }}
              sandbox="allow-scripts allow-same-origin allow-forms"
              allow="geolocation"
            />
          </div>
        )}
      </div>
    </div>
  );
};

export default ProjectDetails;
