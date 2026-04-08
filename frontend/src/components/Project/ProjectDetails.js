import React, { useState, useEffect, useRef, useMemo, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { MapContainer, TileLayer, WMSTileLayer, LayersControl, GeoJSON, useMap } from 'react-leaflet';
import { kml } from '@tmcw/togeojson';
import * as L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { projectService } from '../../services/projectService';
import { imageService } from '../../services/imageService';
import LoadingSpinner from '../Common/LoadingSpinner';

// Top-level subcomponent to handle programmatic Leaflet bounds updating
const MapBoundsUpdater = ({ kmls, project }) => {
  const map = useMap();
  useEffect(() => {
    // Invalidate size when map component mounts to fix tile loading/sizing issues in tabs
    setTimeout(() => {
      map.invalidateSize();
    }, 100);

    if (kmls && kmls.length > 0) {
      try {
        const bounds = L.geoJSON(kmls[0].data).getBounds();
        for (let i = 1; i < kmls.length; i++) {
          bounds.extend(L.geoJSON(kmls[i].data).getBounds());
        }
        if (bounds.isValid()) {
          map.flyToBounds(bounds, { padding: [50, 50], duration: 1.5 });
          return;
        }
      } catch (e) {
        console.error("Failed to fit bounds:", e);
      }
    }

    // Fallback to project coordinates
    if (project && project.latitude && project.longitude) {
      map.setView([project.latitude, project.longitude], 15);
    }
  }, [kmls, map, project]);
  return null;
};

// Class-specific colors for segmentation overlay polygons
const SEG_CLASS_COLORS = {
  'water':       { fill: 'rgba(59, 130, 246, 0.35)',  stroke: 'rgba(59, 130, 246, 0.8)'  },
  'road':        { fill: 'rgba(100, 116, 139, 0.35)', stroke: 'rgba(100, 116, 139, 0.8)' },
  'building':    { fill: 'rgba(239, 68, 68, 0.35)',   stroke: 'rgba(239, 68, 68, 0.8)'   },
  'crop land':   { fill: 'rgba(34, 197, 94, 0.35)',   stroke: 'rgba(34, 197, 94, 0.8)'   },
  'empty land':  { fill: 'rgba(234, 179, 8, 0.35)',   stroke: 'rgba(234, 179, 8, 0.8)'   },
  'forest land': { fill: 'rgba(21, 128, 61, 0.35)',   stroke: 'rgba(21, 128, 61, 0.8)'   },
};
const getSegColor = (cls) => {
  const c = (cls || '').toLowerCase();
  if (c.includes('build') || c.includes('struct')) return { fill: 'rgba(239, 68, 68, 0.35)', stroke: 'rgba(239, 68, 68, 0.8)' }; // Red
  if (c.includes('road') || c.includes('street')) return { fill: 'rgba(100, 116, 139, 0.35)', stroke: 'rgba(100, 116, 139, 0.8)' }; // Gray
  if (c.includes('empty') || c.includes('barren')) return { fill: 'rgba(210, 180, 140, 0.35)', stroke: 'rgba(210, 180, 140, 0.8)' }; // Tan
  if (c.includes('forest') || c.includes('tree')) return { fill: 'rgba(21, 128, 61, 0.35)', stroke: 'rgba(21, 128, 61, 0.8)' }; // Dark Green
  if (c.includes('water') || c.includes('lake')) return { fill: 'rgba(59, 130, 246, 0.35)', stroke: 'rgba(59, 130, 246, 0.8)' }; // Blue
  if (c.includes('crop') || c.includes('farm')) return { fill: 'rgba(34, 197, 94, 0.35)', stroke: 'rgba(34, 197, 94, 0.8)' }; // Light Green
  return SEG_CLASS_COLORS[c] || { fill: 'rgba(0,255,0,0.25)', stroke: 'rgba(0,255,0,0.7)' };
};

// Interactive Segmentation Overlay with Glassmorphism Pills
const SegmentationOverlay = ({ segResult, projectId }) => {
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [hoveredIndex, setHoveredIndex] = useState(null);
  const [hoverPos, setHoverPos] = useState({ x: 0, y: 0 });
  const [imageSize, setImageSize] = useState({ width: 0, height: 0 });
  const containerRef = useRef(null);

  const handleImageLoad = (e) => {
    setImageSize({
      width: e.target.naturalWidth,
      height: e.target.naturalHeight
    });
  };

  const toggleFullscreen = () => {
    setIsFullscreen(!isFullscreen);
  };

  if (!segResult || !segResult.processed_image_path) return null;

  const resList = Array.isArray(segResult.segmentation_result) ? segResult.segmentation_result : [segResult.segmentation_result];
  const allPredictions = [];
  resList.forEach(item => {
    const list = (item.predictions && item.predictions.predictions) || [];
    allPredictions.push(...list);
  });

  allPredictions.sort((a, b) => {
    try {
      const getArea = (pred) => {
        if (pred.width != null && pred.height != null) return pred.width * pred.height;
        if (pred.points && pred.points.length > 0) {
          let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
          pred.points.forEach(p => {
            if (p.x < minX) minX = p.x;
            if (p.x > maxX) maxX = p.x;
            if (p.y < minY) minY = p.y;
            if (p.y > maxY) maxY = p.y;
          });
          return (maxX - minX) * (maxY - minY);
        }
        return 0; // Safely push invalid polygon coordinates to the bottom
      };
      
      // Returning Descending Order: Largest area first, rendering them at the bottom.
      return getArea(b) - getArea(a);
    } catch (err) {
      console.warn("Prediction sorting failed, continuing rendering.", err);
      return 0;
    }
  });

  const handleMouseEnter = (idx, points) => {
    setHoveredIndex(idx);
    if (points && points.length > 0) {
      // Find top-most point for pill anchoring
      let minY = points[0].y;
      let avgX = 0;
      points.forEach(p => {
        if (p.y < minY) minY = p.y;
        avgX += p.x;
      });
      avgX /= points.length;
      
      // Convert image pixel coordinates to percentage
      setHoverPos({
        x: (avgX / imageSize.width) * 100,
        y: (minY / imageSize.height) * 100
      });
    }
  };

  const overlayContent = (
    <>
      <img 
        src={`/api/projects/${projectId}/processed-image/${segResult.processed_image_path}`} 
        alt="Segmentation"
        onLoad={handleImageLoad}
        style={{ width: '100%', height: 'auto', display: 'block', maxHeight: isFullscreen ? '90vh' : 'none', objectFit: 'contain' }}
      />
      {imageSize.width > 0 && (
        <svg 
          viewBox={`0 0 ${imageSize.width} ${imageSize.height}`}
          style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', pointerEvents: 'none' }}
        >
          {allPredictions.map((pred, idx) => {
            const points = pred.points || pred.polygon || [];
            if (points.length < 3) return null;
            const pointsStr = points.map(p => `${p.x},${p.y}`).join(' ');
            const colors = getSegColor(pred.class);
            return (
              <polygon
                key={idx}
                points={pointsStr}
                fill={hoveredIndex === idx ? colors.stroke : colors.fill}
                stroke={colors.stroke}
                strokeWidth="1.5"
                style={{ pointerEvents: 'auto', cursor: 'crosshair', transition: 'fill 0.15s ease' }}
                onMouseEnter={() => handleMouseEnter(idx, points)}
                onMouseLeave={() => setHoveredIndex(null)}
              />
            );
          })}
        </svg>
      )}
      
      {hoveredIndex !== null && allPredictions[hoveredIndex] && (
        <div style={{
          position: 'absolute',
          left: `${hoverPos.x}%`,
          top: `${hoverPos.y}%`,
          transform: 'translate(-50%, -130%)',
          pointerEvents: 'none',
          zIndex: 1050,
          transition: 'all 0.15s ease-out'
        }}>
          <div className="glass-pill-tooltip" style={{ padding: '8px 16px', fontSize: isFullscreen ? '14px' : '12px' }}>
            <span style={{ fontWeight: 700 }}>{allPredictions[hoveredIndex].class}</span>
            <span style={{ opacity: 0.7, fontSize: isFullscreen ? '12px' : '10px', borderLeft: '1px solid rgba(255,255,255,0.2)', paddingLeft: '8px' }}>
              {Math.round(allPredictions[hoveredIndex].confidence * 100)}%
            </span>
          </div>
          <div style={{ width: '1px', height: '10px', background: 'rgba(255,255,255,0.4)', margin: '0 auto' }}></div>
        </div>
      )}

      <button 
        onClick={toggleFullscreen}
        style={{
          position: 'absolute', bottom: '20px', right: '20px',
          background: 'rgba(15, 23, 42, 0.7)', backdropFilter: 'blur(10px)',
          border: '1px solid rgba(255, 255, 255, 0.2)', color: 'white',
          padding: '10px 18px', borderRadius: '10px', cursor: 'pointer',
          fontSize: '13px', fontWeight: '600', transition: 'all 0.2s ease',
          boxShadow: '0 4px 12px rgba(0,0,0,0.3)', pointerEvents: 'auto'
        }}
        onMouseEnter={(e) => e.target.style.background = 'rgba(15, 23, 42, 0.9)'}
        onMouseLeave={(e) => e.target.style.background = 'rgba(15, 23, 42, 0.7)'}
      >
        {isFullscreen ? '✖ Close Fullscreen' : '⛶ Fullscreen'}
      </button>
    </>
  );

  if (isFullscreen) {
    return (
      <div style={{
        position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh',
        background: 'rgba(0, 0, 0, 0.95)', zIndex: 9999,
        display: 'flex', alignItems: 'center', justifyContent: 'center', backdropFilter: 'blur(5px)'
      }}>
        <div style={{ position: 'relative', maxWidth: '95vw', maxHeight: '95vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ position: 'relative' }}>
            {overlayContent}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div 
      ref={containerRef}
      style={{ position: 'relative', width: '100%', maxWidth: '900px', borderRadius: '12px', overflow: 'hidden', border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)' }}
    >
      {overlayContent}
    </div>
  );
};

const parseUtcDate = (dateString) => {
  if (!dateString) return new Date();
  const utcStr = dateString.endsWith('Z') || dateString.includes('+') ? dateString : `${dateString}Z`;
  return new Date(utcStr);
};

const isPointInPolygon = (point, polygon) => {
  try {
    let x = point[0], y = point[1];
    let inside = false;
    for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
      let xi = polygon[i][0], yi = polygon[i][1];
      let xj = polygon[j][0], yj = polygon[j][1];
      
      // Ray-casting spatial verification
      let intersect = ((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / (yj - yi) + xi);
      if (intersect) inside = !inside;
    }
    return inside;
  } catch (err) {
    console.warn("Spatial point-in-polygon check failed:", err);
    return false; // Safely discard the clipping target on error
  }
};

const filterDetectionsByBoundary = (apiDetections, kmlPolygonCoords) => {
  return apiDetections.filter(detection => {
    try {
      // Extrapolate center mathematically from the bounding box if X/Y root isn't explicitly provided
      const centerX = detection.x || (detection.bbox && detection.bbox[0] + detection.bbox[2] / 2);
      const centerY = detection.y || (detection.bbox && detection.bbox[1] + detection.bbox[3] / 2);
      
      if (centerX == null || centerY == null) return false;
    
      // Strictly process true spatial location clipping
      return isPointInPolygon([centerX, centerY], kmlPolygonCoords);
    } catch (err) {
      console.warn("Detection discarding failed for item:", err);
      return false; // Discard safely
    }
  });
};

const KmlGeoJsonWrapper = ({ kmlItem, analysisItems, activeKmlTypes, getKmlFeatureCategory }) => {
  const geoJsonRef = useRef(null);

  // Sync visibility imperatively to prevent remounting and tooltip loss
  useEffect(() => {
    if (geoJsonRef.current) {
      try {
        geoJsonRef.current.eachLayer((layer) => {
          const feature = layer.feature;
          const category = getKmlFeatureCategory(feature, analysisItems);
          const isVisible = activeKmlTypes[category] !== false;
          
          if (typeof layer.setStyle === 'function') {
            // Native Leaflet style mutation: Hides without breaking Map React nodes or destroying tooltips.
            layer.setStyle({
              opacity: isVisible ? 1 : 0,
              fillOpacity: isVisible ? 0.4 : 0
            });
            
            // Fault-tolerant pointer removal to prevent ghosts
            const domElement = layer.getElement ? layer.getElement() : null;
            if (domElement) domElement.style.pointerEvents = isVisible ? 'auto' : 'none';
          }
        });
      } catch (err) {
        console.warn("KML layer opacity toggle cycle errored and exited gracefully.", err);
      }
    }
  }, [activeKmlTypes, analysisItems, getKmlFeatureCategory]);

  return (
    <GeoJSON
      ref={geoJsonRef}
      key={`kml-layer-${kmlItem.id}`} // Static key so it never remounts
      data={kmlItem.data}
      style={(feature) => {
        const category = getKmlFeatureCategory(feature, analysisItems);
        const featureName = feature.properties?.name || 'Unnamed';

        let match = null;
        if (typeof feature.properties?.appIndex === 'number' && analysisItems[feature.properties.appIndex]) {
          match = analysisItems[feature.properties.appIndex];
        } else {
          const featureNameCompare = (featureName || 'Unnamed').toLowerCase();
          match = analysisItems.find(item => {
            const itemName = (item.name || item.placemark_name || 'Unnamed').toLowerCase();
            return itemName === featureNameCompare || itemName === 'unknown';
          });
        }

        let statusColor = null;
        if (match) {
          const status = (match.status || match.legal_status || '').toLowerCase();
          if (status.includes('illegal')) statusColor = '#ef4444'; 
          if (status.includes('legal')) statusColor = '#22c55e'; 
          if (status.includes('inspection')) statusColor = '#f59e0b'; 
        }

        if (category === 'forest') return { color: statusColor || '#22c55e', weight: 2, fillColor: statusColor || '#22c55e', fillOpacity: 0.4 };
        if (category === 'water') return { color: statusColor || '#0ea5e9', weight: 2, fillColor: statusColor || '#0ea5e9', fillOpacity: 0.5 };
        if (category === 'building') return { color: statusColor || '#eab308', weight: 2, fillColor: statusColor || '#eab308', fillOpacity: 0.6 };
        if (category === 'road') return { color: statusColor || '#64748b', weight: 2, fillColor: statusColor || '#64748b', fillOpacity: 0.5 };
        if (category === 'crop') return { color: statusColor || '#84cc16', weight: 2, fillColor: statusColor || '#84cc16', fillOpacity: 0.4 };
        if (category === 'empty') return { color: statusColor || '#a8a29e', weight: 2, fillColor: statusColor || '#a8a29e', fillOpacity: 0.3 };

        const isArea = category === 'area' || category === 'boundary';
        let baseColor = category === 'boundary' ? '#ff0000' : '#3b82f6'; // Bright Red for boundaries

        return {
          color: statusColor || baseColor,
          weight: category === 'boundary' ? 4 : 2, // Thicker for boundaries
          opacity: 1,
          dashArray: category === 'boundary' ? '5, 10' : null, // Dashed for distinct boundaries
          fillColor: statusColor || baseColor,
          fillOpacity: isArea ? (category === 'boundary' ? 0.1 : 0.2) : 0
        };
      }}
      onEachFeature={(feature, layer) => {
        if (feature.properties && feature.properties.name) {
          const featureName = feature.properties.name;
          const match = analysisItems.find(item => item.placemark_name === featureName);
          let popupContent = `<b>${featureName}</b><br/>${feature.properties.description || ''}`;

          if (match) {
            popupContent += `<br/><hr style="margin: 4px 0"/><div style="color: ${match.status === 'Illegal' ? 'red' : match.status === 'Legal' ? 'green' : 'orange'}"><b>AI Status:</b> ${match.status}</div>`;
          }
          layer.bindPopup(popupContent);

          let tooltipHtml = `<span>${featureName}</span>`;
          if (match) {
            let statusIcon = match.status === 'Illegal' ? '🔴' : match.status === 'Legal' ? '🟢' : '🟡';
            tooltipHtml = `<span style="font-size: 12px;">${statusIcon}</span><span>${featureName}</span><span style="opacity: 0.8; font-size: 10px; margin-left: 6px; border-left: 1px solid rgba(255,255,255,0.2); padding-left: 8px;">${match.status}</span>`;
          }

          layer.bindTooltip(tooltipHtml, {
            permanent: false,
            sticky: true,
            className: 'glass-pill-tooltip',
            direction: 'top',
            offset: [0, -10]
          });
        }
      }}
    />
  );
};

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
    confidenceThreshold: 0.15 // Standardized to match backend calibration
  });
  const processedImageRef = useRef(null);
  const [originalImage, setOriginalImage] = useState(null);
  const [kmlData, setKmlData] = useState([]);
  const [kmlPreviews, setKmlPreviews] = useState([]); // Task 1: Store local KML previews for selection

  // Undo/History state for feedback actions
  const [feedbackHistory, setFeedbackHistory] = useState([]);

  // Feature filtering state for KML elements (Semantic Categories)
  const [activeKmlTypes, setActiveKmlTypes] = useState({
    boundary: true,
    area: true,
    building: true,
    forest: true,
    water: true,
    road: true,
    crop: true,
    empty: true
  });

  // Helper function to semantically categorize KML features
  const getKmlFeatureCategory = (feature, analysisItems = []) => {
    // 1:1 Explicit Mapping by Index (Perfect for unnamed features)
    if (analysisItems && analysisItems.length > 0 && typeof feature.properties?.appIndex === 'number') {
      const match = analysisItems[feature.properties.appIndex];
      if (match && (match.category || match.class)) {
        return match.category || match.class;
      }
    }

    const name = (feature.properties?.name || 'Unnamed').toLowerCase();

    // Check if AI explicitly categorized it (Fallback by name)
    if (analysisItems && analysisItems.length > 0) {
      const match = analysisItems.find(item => {
        const itemName = (item.name || item.placemark_name || 'Unnamed').toLowerCase();
        return itemName === name || itemName === 'unknown';
      });
      if (match && (match.category || match.class)) {
        return match.category || match.class;
      }
    }
    const desc = (feature.properties?.description || '').toLowerCase();
    const type = feature.geometry.type;

    const searchableText = `${name} ${desc}`;

    if (searchableText.includes('boundary') || searchableText.includes('border') || searchableText.includes('limit')) {
      return 'boundary';
    }
    if (searchableText.includes('building') || searchableText.includes('structure') || searchableText.includes('house') || searchableText.includes('shed')) {
      return 'building';
    }
    if (searchableText.includes('forest') || searchableText.includes('tree') || searchableText.includes('green') || searchableText.includes('park') || searchableText.includes('wood')) {
      return 'forest';
    }
    if (searchableText.includes('water') || searchableText.includes('lake') || searchableText.includes('river') || searchableText.includes('pond')) {
      return 'water';
    }
    if (searchableText.includes('road') || searchableText.includes('street') || searchableText.includes('path') || searchableText.includes('highway')) {
      return 'road';
    }
    if (searchableText.includes('crop') || searchableText.includes('field') || searchableText.includes('farm') || searchableText.includes('land-use')) {
      return 'crop';
    }
    if (searchableText.includes('empty') || searchableText.includes('barren') || searchableText.includes('waste') || searchableText.includes('land') || searchableText.includes('site')) {
      return 'empty';
    }

    // Default categories based on geometry if no semantic match
    if (type === 'Polygon' || type === 'MultiPolygon') {
      return 'area';
    }

    // Default fallback
    return 'area';
  };



  useEffect(() => {
    fetchProjectDetails();
  }, [projectId]);

  // Clear current results when ID changes to avoid stale images
  useEffect(() => {
    setProcessedImage(null);
    setRenderedImage(null);
    setOriginalImage(null);
  }, [projectId]);

  const fetchProjectDetails = async () => {
    try {
      const response = await projectService.getProject(projectId);
      setProject(response.data);

      // Load KML data for all associated KML files
      const kmlFiles = response.data.files?.filter(f => f.file_type === 'kml') || [];
      const loadedKmls = [];
      for (const file of kmlFiles) {
        try {
          const kmlResponse = await projectService.viewKML(projectId, file.id);
          const parser = new DOMParser();
          const kmlDoc = parser.parseFromString(kmlResponse.data, 'text/xml');
          const geoJsonData = kml(kmlDoc);
          if (geoJsonData && geoJsonData.features) {
            geoJsonData.features.forEach((f, idx) => {
              if (!f.properties) f.properties = {};
              f.properties.appIndex = idx;
            });
          }
          loadedKmls.push({ id: file.id, name: file.filename, data: geoJsonData });
        } catch (err) {
          console.error(`Failed to load KML ${file.filename}:`, err);
        }
      }
      setKmlData(loadedKmls);
    } catch (error) {
      toast.error('Failed to fetch project details');
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  };

  const handleFileChange = (event) => {
    const files = Array.from(event.target.files);
    setSelectedFiles(files);
    
    // Task 1: Instant KML Preview (Fix for "boundaries not detecting")
    const kmlFiles = files.filter(f => f.name.toLowerCase().endsWith('.kml'));
    if (kmlFiles.length > 0) {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const content = e.target.result;
          const kmlDom = new DOMParser().parseFromString(content, 'text/xml');
          const geoJson = kml(kmlDom);
          setKmlPreviews([{ id: 'preview-1', name: kmlFiles[0].name, data: geoJson }]);
          toast.info(`Previewing boundary from ${kmlFiles[0].name}`);
        } catch (err) {
          console.error("Preview error:", err);
        }
      };
      reader.readAsText(kmlFiles[0]);
    } else {
      setKmlPreviews([]);
    }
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

  const getRiskColor = (score) => {
    if (score >= 60) return 'text-red-600';
    if (score >= 30) return 'text-yellow-600';
    return 'text-green-600';
  };

  const getRiskLabel = (score) => {
    if (score >= 60) return 'HIGH RISK';
    if (score >= 30) return 'MEDIUM RISK';
    return 'LOW RISK';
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
      // Clear previous results so the ref picks up the NEW originalImage
      setRenderedImage(null);
      setProcessedImage(null);

      // 1. Display the original image preview
      const reader = new FileReader();
      reader.onload = (e) => {
        setOriginalImage(e.target.result);
      };
      reader.readAsDataURL(file);

      // 2. Get base64 image data
      const imageBase64 = await new Promise((resolve) => {
        const imgReader = new FileReader();
        imgReader.onload = (e) => resolve(e.target.result);
        imgReader.readAsDataURL(file);
      });

      // 3. Trigger a SINGLE backend call that performs inference AND saves the result
      // We send the image and filename. The backend will handle the rest.
      const dataToSave = {
        image: imageBase64,
        filename: file.name
      };

      const response = await projectService.processRoboflowImage(projectId, dataToSave);

      // The backend returns the results structure
      if (response.data && response.data.results) {
        const result = response.data.results.detections[0];
        setProcessedImage(result);
        toast.success('Image processed and saved successfully!');
        fetchProjectDetails(); // Refresh project data to show new results
        setActiveTab('results'); // Switch to results tab
      } else {
        toast.error('Processing failed: No results returned from backend.');
      }
    } catch (error) {
      console.error('Processing error:', error);
      toast.error('Failed to process image.');
    } finally {
      setProcessing(false);
    }
  };

  // Change Detection State & Handlers
  const [cdFile1, setCdFile1] = useState(null);
  const [cdFile2, setCdFile2] = useState(null);
  const [cdPreview1, setCdPreview1] = useState(null);
  const [cdPreview2, setCdPreview2] = useState(null);
  const [changeDetectionResult, setChangeDetectionResult] = useState(null);
  const [isDetectingChange, setIsDetectingChange] = useState(false);
  const [cdError, setCdError] = useState(null);
  const [cdFeedbackHistory, setCdFeedbackHistory] = useState({});

  // Segmentation State & Handlers
  const [segFile, setSegFile] = useState(null);
  const [segResult, setSegResult] = useState(null);
  const [isSegmenting, setIsSegmenting] = useState(false);
  const [segPreview, setSegPreview] = useState(null);

  const handleRunSegmentation = async () => {
    if (!segFile) {
      toast.error('Please select an image for segmentation.');
      return;
    }
    setIsSegmenting(true);
    try {
      // Preview
      const reader = new FileReader();
      reader.onload = (e) => setSegPreview(e.target.result);
      reader.readAsDataURL(segFile);

      // Get base64
      const imageBase64 = await new Promise((resolve) => {
        const r = new FileReader();
        r.onload = (e) => resolve(e.target.result);
        r.readAsDataURL(segFile);
      });

      const response = await projectService.segmentImage(projectId, {
        image: imageBase64,
        filename: segFile.name
      });

      if (response.data && response.data.results) {
        setSegResult(response.data.results);
        toast.success('Segmentation completed successfully!');
        fetchProjectDetails();
      } else {
        toast.error('Segmentation failed: No results returned.');
      }
    } catch (error) {
      console.error('Segmentation error:', error);
      toast.error('Failed to run segmentation: ' + (error.response?.data?.message || error.message));
    } finally {
      setIsSegmenting(false);
    }
  };

  // Generate previews when files are selected
  useEffect(() => {
    if (cdFile1) {
      const url = URL.createObjectURL(cdFile1);
      setCdPreview1(url);
      return () => URL.revokeObjectURL(url);
    } else {
      setCdPreview1(null);
    }
  }, [cdFile1]);

  useEffect(() => {
    if (cdFile2) {
      const url = URL.createObjectURL(cdFile2);
      setCdPreview2(url);
      return () => URL.revokeObjectURL(url);
    } else {
      setCdPreview2(null);
    }
  }, [cdFile2]);

  const handleManualChangeDetection = async () => {
    if (!cdFile1 || !cdFile2) {
      toast.error('Please select both Before and After images for comparison.');
      return;
    }

    try {
      setIsDetectingChange(true);
      setCdError(null);
      setChangeDetectionResult(null);
      const formData = new FormData();
      formData.append('image1', cdFile1);
      formData.append('image2', cdFile2);

      const response = await projectService.runManualChangeDetection(projectId, formData);
      setChangeDetectionResult(response.data.result);
      toast.success('Change detection completed successfully!');
    } catch (error) {
      console.error('Change detection error:', error);
      const errorMsg = error.response?.data?.message || error.message || 'Unknown error';
      const isValidationError = error.response?.data?.validation_failed;
      setCdError({ message: errorMsg, isValidation: isValidationError });
      toast.error(errorMsg);
    } finally {
      setIsDetectingChange(false);
    }
  };

  const [analyzingKml, setAnalyzingKml] = useState(false);

  const handleAnalyzeKml = async (fileId) => {
    setAnalyzingKml(true);
    try {
      const response = await projectService.predictFromKML(projectId, fileId);
      toast.success('KML analyzed successfully! View results below the map.');
      fetchProjectDetails();
    } catch (error) {
      console.error('Error analyzing KML:', error);
      const errorMsg = error.response?.data?.message || error.message || 'Unknown error during KML analysis';
      toast.error(errorMsg);
    } finally {
      setAnalyzingKml(false);
    }
  };

  // Check if KML analytical results exist
  const getKmlResults = () => {
    if (!project || !project.results) return null;
    return project.results.filter(r => r.result_type === 'kml_prediction').sort((a, b) => parseUtcDate(b.processed_at) - parseUtcDate(a.processed_at));
  };

  const handleFeedback = async (resultId, imageIndex, detectionIndex, status) => {
    try {
      // Push current project state to history before modifying
      setFeedbackHistory(prev => [...prev, { resultId, imageIndex, detectionIndex, previousProject: JSON.parse(JSON.stringify(project)) }]);

      await projectService.submitFeedback(projectId, resultId, {
        item_index: detectionIndex,
        image_index: imageIndex,
        status: status
      });
      toast.success(`Detection marked as ${status}`);
      fetchProjectDetails(); // Refresh to show verification status
    } catch (error) {
      console.error('Feedback error:', error);
      toast.error('Failed to submit feedback');
    }
  };

  const handleUndoFeedback = async () => {
    if (feedbackHistory.length === 0) {
      toast.info('Nothing to undo.');
      return;
    }
    const lastAction = feedbackHistory[feedbackHistory.length - 1];
    try {
      // Re-submit as 'pending' to effectively undo
      await projectService.submitFeedback(projectId, lastAction.resultId, {
        item_index: lastAction.detectionIndex,
        image_index: lastAction.imageIndex,
        status: 'pending'
      });
      setFeedbackHistory(prev => prev.slice(0, -1));
      toast.success('Last feedback action undone.');
      fetchProjectDetails();
    } catch (error) {
      console.error('Undo error:', error);
      toast.error('Failed to undo feedback.');
    }
  };

  // Effect to render the processed image with current display options
  useEffect(() => {

    const renderImage = async () => {
      if (processedImage && processedImage.predictions && originalImage) {
        try {
          const options = {
            drawLabels: displayOptions.labelMode === 'all',
            drawConfidence: displayOptions.confidenceMode === 'show',
            drawBoxes: displayOptions.boxMode === 'show',
            censorPredictions: displayOptions.censorMode === 'on',
            confidenceThreshold: displayOptions.confidenceThreshold
          };

          const renderedDataUrl = await imageService.renderPredictions(
            originalImage,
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
  }, [processedImage, displayOptions, originalImage]);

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
            <img
              src={processedImage.processed_image ?
                `http://localhost:5000/api/projects/${projectId}/processed-image/${processedImage.processed_image}` :
                (processedImage.image ? `data:image/jpeg;base64,${processedImage.image}` : '')}
              alt="Processed"
              className="w-full h-auto rounded-md shadow-lg border"
              onError={(e) => {
                console.error('Immediate image failed to load:', e);
                if (!e.target.src.includes('placeholder')) {
                  e.target.src = 'https://via.placeholder.com/800x600?text=Processing+Complete+ (View Below)';
                }
              }}
            />

            {processedImage.predictions && (
              <div className="mt-4">
                <h4 className="font-medium">Detections:</h4>
                <ul className="list-disc pl-5 mt-2">
                  {processedImage.predictions.map((pred, idx) => (
                    <li key={idx}>
                      <strong>{pred.class.charAt(0).toUpperCase() + pred.class.slice(1)}</strong> — Confidence: {(pred.confidence * 100).toFixed(0)}%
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
                    <p><span className="font-medium">Created:</span> {parseUtcDate(project.created_at).toLocaleString()}</p>
                    <p><span className="font-medium">Processed:</span> {parseUtcDate(result.processed_at).toLocaleString()}</p>
                  </div>
                </div>
                <div className="p-4">
                  {result.result_type === 'change_detection' ? (
                    <div style={{ marginBottom: '16px' }}>
                      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginBottom: '12px' }}>
                        <div>
                          <span style={{ fontSize: '10px', textTransform: 'uppercase', color: '#6b7280', fontWeight: 'bold', display: 'block', marginBottom: '4px' }}>Before Snapshot</span>
                          <img
                            src={`http://localhost:5000/api/projects/${project.id}/processed-image/${result.detection_data?.before_image_path || result.processed_image_paths?.[0]}`}
                            alt="Before"
                            style={{ width: '100%', height: '160px', objectFit: 'cover', borderRadius: '6px', border: '1px solid #e2e8f0' }}
                            onError={(e) => { e.target.src = 'https://via.placeholder.com/400x300?text=Before+Snapshot'; }}
                          />
                        </div>
                        <div>
                          <span style={{ fontSize: '10px', textTransform: 'uppercase', color: '#2563eb', fontWeight: 'bold', display: 'block', marginBottom: '4px' }}>After (AI Change Masks)</span>
                          <img
                            src={`http://localhost:5000/api/projects/${project.id}/processed-image/${result.detection_data?.change_map_path || result.processed_image_path}`}
                            alt="After Change Detection"
                            style={{ width: '100%', height: '160px', objectFit: 'cover', borderRadius: '6px', border: '2px solid #dbeafe' }}
                            onError={(e) => { e.target.src = 'https://via.placeholder.com/400x300?text=After+Snapshot'; }}
                          />
                        </div>
                      </div>
                      <div style={{ display: 'flex', gap: '12px', background: '#f8fafc', padding: '10px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                        <div style={{ flex: 1 }}>
                          <span style={{ fontSize: '10px', color: '#64748b', fontWeight: 'bold', textTransform: 'uppercase' }}>Impact Score</span>
                          <p style={{ fontSize: '18px', fontWeight: '800', color: '#2563eb' }}>{result.detection_data?.change_score || result.confidence_score}%</p>
                        </div>
                        <div style={{ flex: 1 }}>
                          <span style={{ fontSize: '10px', color: '#64748b', fontWeight: 'bold', textTransform: 'uppercase' }}>Changed Area</span>
                          <p style={{ fontSize: '18px', fontWeight: '800', color: '#1e293b' }}>{result.detection_data?.change_area_sqm || 0} <small style={{ fontWeight: '400', fontSize: '10px' }}>sq.m</small></p>
                        </div>
                        <div style={{ flex: 1 }}>
                          <span style={{ fontSize: '10px', color: '#64748b', fontWeight: 'bold', textTransform: 'uppercase' }}>Detections</span>
                          <p style={{ fontSize: '18px', fontWeight: '800', color: '#1e293b' }}>{result.detection_data?.change_count || 0}</p>
                        </div>
                      </div>
                    </div>
                  ) : result.processed_image_paths ? (
                    result.processed_image_paths.map((imagePath, imgIndex) => (
                      <div key={imgIndex} className="mb-4">
                        <img
                          src={`http://localhost:5000/api/projects/${project.id}/processed-image/${typeof imagePath === 'string' ? imagePath.split('/').pop() : imagePath}`}
                          alt={`Processed Image ${imgIndex + 1}`}
                          className="w-full h-auto rounded-md border"
                          onError={(e) => { e.target.src = 'https://via.placeholder.com/400x300?text=Image+Not+Found'; }}
                        />
                      </div>
                    ))
                  ) : result.processed_image_path && (
                    <div className="mb-4">
                      <img
                        src={`http://localhost:5000/api/projects/${project.id}/processed-image/${typeof result.processed_image_path === 'string' ?
                          (result.processed_image_path.includes(',') ?
                            result.processed_image_path.split(',')[0].split('/').pop() :
                            result.processed_image_path.split('/').pop()) :
                          result.processed_image_path}`}
                        alt="Processed Image"
                        className="w-full h-auto rounded-md border"
                        onError={(e) => { e.target.src = 'https://via.placeholder.com/400x300?text=Image+Not+Found'; }}
                      />
                    </div>
                  )}
                  {result.detection_data && result.detection_data.predictions && result.result_type !== 'kml_prediction' && (
                    <div className="mt-2">
                      <h5 className="font-medium mb-1">Detections:</h5>
                      <ul className="list-disc pl-5">
                        {result.detection_data.predictions.map((pred, predIndex) => (
                          <li key={predIndex} className="text-sm">
                            <strong>{pred.class.charAt(0).toUpperCase() + pred.class.slice(1)}</strong> — Confidence: {(pred.confidence * 100).toFixed(0)}%
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  {result.result_type === 'kml_prediction' && result.detection_data?.analysis_results && (
                    <div style={{ marginTop: '16px', padding: '12px', background: '#eff6ff', borderRadius: '8px', border: '1px solid #bfdbfe', display: 'flex', alignItems: 'flex-start', gap: '12px' }}>
                      <span style={{ fontSize: '24px' }}>📍</span>
                      <div>
                        <h5 style={{ fontWeight: '700', color: '#1e3a8a', marginBottom: '4px' }}>KML Compliance Profile</h5>
                        <p style={{ fontSize: '14px', color: '#1e40af' }}>
                          <strong>{result.detection_data.placemarks_analyzed || 0}</strong> structural objects successfully mapped and verified within your active KML constraints.
                        </p>
                      </div>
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
    const hasOnlyKmlFiles = selectedFiles.length > 0 && selectedFiles.every(f => f.name.toLowerCase().endsWith('.kml') || f.name.toLowerCase().endsWith('.kmz'));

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

          {!hasOnlyKmlFiles && (
            <button
              onClick={() => setActiveTab('segmentation')}
              className="bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600 transition-colors"
            >
              Go to Segmentation
            </button>
          )}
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
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>📅 Created: {parseUtcDate(project.created_at).toLocaleDateString()}</span>
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>📊 {project.files ? project.files.length : 0} files, {project.results ? project.results.length : 0} analyses</span>
          </div>
        </div>
        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
          <button onClick={() => {
            try {
              toast.info('Triggering model training...');
              projectService.triggerModelReload()
                .then(() => toast.success('Training started in background! Model will hot-reload when done.'))
                .catch(error => toast.error('Failed to trigger training: ' + error.message));
            } catch (error) {
              toast.error('Error: ' + error.message);
            }
          }} style={{ background: 'linear-gradient(135deg, #8b5cf6, #7c3aed)', color: 'white', border: 'none', borderRadius: '6px', padding: '10px 16px', fontWeight: '600', cursor: 'pointer' }}>
            🧠 Train Model
          </button>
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
        {['overview', 'segmentation', 'results', 'map-view', 'change-detection'].map(tab => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            style={{ flex: 1, padding: '16px 20px', background: 'none', border: 'none', fontSize: '14px', fontWeight: '600', color: activeTab === tab ? '#3b82f6' : '#6b7280', cursor: 'pointer', transition: 'all 0.2s ease', borderBottom: activeTab === tab ? '3px solid #3b82f6' : '3px solid transparent' }}
          >
            {tab === 'overview' && '📊 Overview'}
            {tab === 'results' && `📈 Results (${project.results.length})`}
            {tab === 'map-view' && '🌍 Map View'}
            {tab === 'segmentation' && '🛰️ Segmentation'}
            {tab === 'change-detection' && '🔄 Change Detection'}
          </button>
        ))}
      </div>

      <div style={{ background: 'white', borderRadius: '16px', boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)', minHeight: '400px', padding: '30px' }}>

        {activeTab === 'overview' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>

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
          </div>
        )}

        {activeTab === 'segmentation' && (
          <div>
            <h3 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>🛰️ Satellite Segmentation</h3>
            <p className="text-gray-600 mb-6">Process high-resolution satellite imagery using Roboflow Computer Vision models.</p>
            
            <div style={{ marginBottom: '40px', padding: '24px', background: '#f8fafc', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
              <h4 style={{ fontSize: '16px', fontWeight: '600', color: '#4b5563', marginBottom: '12px' }}>Upload Image for AI Analysis</h4>
              <input type="file" onChange={(e) => setSegFile(e.target.files[0])} style={{ marginBottom: '16px', display: 'block' }} />
              <button
                onClick={handleRunSegmentation}
                disabled={isSegmenting || !segFile}
                style={{ background: 'linear-gradient(135deg, #10b981, #059669)', color: 'white', border: 'none', padding: '12px 24px', borderRadius: '8px', fontWeight: '600', cursor: 'pointer', transition: 'all 0.2s ease', display: 'flex', alignItems: 'center', gap: '8px' }}
              >
                {isSegmenting ? 'Processing...' : '🛰️ Run Segmentation Analysis'}
              </button>
            </div>

            {segResult && (
              <div style={{ marginTop: '30px' }}>
                <h4 style={{ fontSize: '18px', fontWeight: '700', color: '#1f2937', marginBottom: '16px' }}>AI Model Output</h4>
                <SegmentationOverlay segResult={segResult} projectId={projectId} />
              </div>
            )}
          </div>
        )}

        {activeTab === 'results' && (
          <div>
            <h3 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>📈 Analysis Results</h3>
            {/* Undo Button for Feedback */}
            {feedbackHistory.length > 0 && (
              <button
                onClick={handleUndoFeedback}
                style={{
                  marginBottom: '16px', padding: '8px 16px', background: '#fef3c7', color: '#92400e',
                  border: '1px solid #fbbf24', borderRadius: '8px', fontSize: '13px', fontWeight: '600',
                  cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '6px', transition: 'all 0.2s'
                }}
              >
                ↩️ Undo Last Feedback ({feedbackHistory.length})
              </button>
            )}
            {!project.results || project.results.length === 0 ? (
              <p>No analysis results yet. Process your files to see results here.</p>
            ) : (
              <div>
                <div style={{ marginBottom: '30px' }}>
                  <h4 style={{ fontSize: '18px', fontWeight: '700', color: '#1f2937', marginBottom: '16px' }}>
                    All Processed Images & Analyses
                  </h4>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '24px' }}>
                    {/* UNIFIED RESULTS LOOP (Replaces individual KML/Segmentation loops) */}
                    {project.results
                      .filter(result => result.processed_image_paths && result.processed_image_paths.length > 0)
                      .flatMap(result => {
                        return result.processed_image_paths.map((imagePath, idx) => {
                          let predictions = [];
                          if (result.detection_data && result.detection_data.detections && result.detection_data.detections[idx]) {
                            predictions = result.detection_data.detections[idx].constructions || [];
                          } else if (result.detection_data && result.detection_data.analysis_results) {
                            predictions = result.detection_data.analysis_results || [];
                          } else if (result.detection_data && Array.isArray(result.detection_data)) {
                            predictions = result.detection_data[idx] || [];
                          }

                          // Task 1: Strict Spatial Clipping (Frontend Interception)
                          if (result.result_type === 'kml_prediction' && kmlData.length > 0) {
                            try {
                              // Find ANY valid polygon to use as a mask if no explicit boundary is named
                              const boundaryFeature = kmlData[0].data.features.find(f => 
                                getKmlFeatureCategory(f) === 'boundary' || 
                                (f.geometry?.type === 'Polygon' || f.geometry?.type === 'MultiPolygon')
                              );
                              
                              if (boundaryFeature && boundaryFeature.geometry) {
                                const polygon = boundaryFeature.geometry.type === 'MultiPolygon' 
                                  ? boundaryFeature.geometry.coordinates[0][0] 
                                  : boundaryFeature.geometry.coordinates[0];
                                  
                                if (polygon && polygon.length >= 3) {
                                  predictions = predictions.filter(p => {
                                    const lat = p.lat || p.latitude;
                                    const lon = p.lon || p.longitude;
                                    if (lat != null && lon != null) {
                                        return isPointInPolygon([lon, lat], polygon);
                                    }
                                    return true;
                                  });
                                }
                              }
                            } catch (maskErr) {
                              console.warn("Frontend spatial mask adjustment failed:", maskErr);
                            }
                          }

                          return {
                            id: `${result.id}-${idx}`,
                            imagePath: imagePath,
                            resultId: result.id,
                            imgIdx: idx,
                            confidence: result.confidence_score,
                            processedAt: result.processed_at,
                            resultType: result.result_type,
                            predictions: predictions,
                            rawData: result.detection_data
                          };
                        });
                      })
                      .sort((a, b) => new Date(b.processedAt) - new Date(a.processedAt))
                      .map(item => (
                        <div key={item.id} style={{ background: '#fff', border: '1px solid #e5e7eb', borderRadius: '12px', padding: '16px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.1)', overflow: 'hidden' }}>
                          <div className="flex justify-between items-start mb-4">
                            <div>
                              <span style={{ fontSize: '10px', fontWeight: '800', background: item.resultType === 'change_detection' ? '#eff6ff' : '#f0fdf4', color: item.resultType === 'change_detection' ? '#2563eb' : '#16a34a', padding: '4px 8px', borderRadius: '4px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                                {item.resultType.replace('_', ' ')}
                              </span>
                              <h5 style={{ fontSize: '16px', fontWeight: '700', color: '#1f2937', marginTop: '4px' }}>
                                {item.resultType === 'kml_prediction' ? 'KML AI Analysis' : item.resultType === 'change_detection' ? 'Temporal Change Analysis' : 'Satellite Segmentation'}
                              </h5>
                            </div>
                            <div className="text-right">
                              <p style={{ color: '#6b7280', fontSize: '12px' }}>{parseUtcDate(item.processedAt).toLocaleString()}</p>
                              <p style={{ color: '#9ca3af', fontSize: '10px' }}>ID: {item.resultId.substring(0, 8)}</p>
                            </div>
                          </div>

                          {/* Rendering Logic: Change Detection 3-way Grid */}
                          {item.resultType === 'change_detection' ? (
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '8px', marginBottom: '16px' }}>
                              <div className="flex flex-col gap-2">
                                <span className="text-[10px] font-bold text-gray-400 text-center uppercase">Before</span>
                                <img
                                  src={`/api/projects/${projectId}/processed-image/${item.rawData?.before_image_path}`}
                                  alt="Before"
                                  className="w-full h-32 object-cover rounded-lg border border-gray-100 shadow-sm"
                                  onError={(e) => { e.target.src = 'https://via.placeholder.com/150x150?text=Before+Missing' }}
                                />
                              </div>
                              <div className="flex flex-col gap-2">
                                <span className="text-[10px] font-bold text-gray-400 text-center uppercase">After</span>
                                <img
                                  src={`/api/projects/${projectId}/processed-image/${item.rawData?.after_image_path}`}
                                  alt="After"
                                  className="w-full h-32 object-cover rounded-lg border border-gray-100 shadow-sm"
                                  onError={(e) => { e.target.src = 'https://via.placeholder.com/150x150?text=After+Missing' }}
                                />
                              </div>
                              <div className="flex flex-col gap-2">
                                <span className="text-[10px] font-bold text-blue-500 text-center uppercase">Diff Map</span>
                                <img
                                  src={`/api/projects/${projectId}/processed-image/${item.imagePath}`}
                                  alt="Diff"
                                  className="w-full h-32 object-cover rounded-lg border-2 border-blue-500 shadow-md scale-105"
                                />
                              </div>
                            </div>
                          ) : (
                            /* Standard Image Rendering for Segmentation and KML */
                            <div style={{ position: 'relative', marginBottom: '16px' }}>
                              <img
                                src={`/api/projects/${projectId}/processed-image/${item.imagePath}`}
                                alt="Processed Result"
                                style={{ width: '100%', aspectRatio: '4/3', objectFit: 'cover', borderRadius: '8px', border: '1px solid #e5e7eb' }}
                                onError={(e) => { e.target.src = 'https://via.placeholder.com/400x300?text=Analysis+Map' }}
                              />
                              {item.confidence > 0 && (
                                <div style={{ position: 'absolute', top: '8px', right: '8px', background: 'rgba(255,255,255,0.9)', padding: '4px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: '700', color: '#16a34a', border: '1px solid #dcfce7', boxShadow: '0 2px 4px rgba(0,0,0,0.1)' }}>
                                  {Math.round(item.confidence * 100)}% Conf
                                </div>
                              )}
                            </div>
                          )}

                          {/* Semantic Counts for KML */}
                          {item.resultType === 'kml_prediction' && item.rawData?.assessment?.category_counts && (
                            <div className="mb-4 bg-blue-50 p-3 rounded-lg border border-blue-100">
                              <h6 className="text-xs font-bold text-blue-700 uppercase mb-2">Detected Construction Profiles:</h6>
                              <div className="grid grid-cols-2 gap-2">
                                {Object.entries(item.rawData.assessment.category_counts).map(([cat, count]) => count > 0 && (
                                  <div key={cat} className="flex justify-between items-center text-xs bg-white p-2 rounded border border-blue-200">
                                    <div className="flex flex-col">
                                      <span className="capitalize text-gray-600 font-semibold">{cat} ({count})</span>
                                      <div className="flex gap-2 mt-1">
                                        <button 
                                          onClick={() => {
                                            const toVerify = item.predictions.filter(p => (p.class || p.category || '').toLowerCase().includes(cat.toLowerCase()) && p.user_verification !== 'confirmed');
                                            toVerify.forEach((p, idx) => handleFeedback(item.resultId, item.imgIdx, item.predictions.indexOf(p), 'confirmed'));
                                            toast.success(`Verified all ${cat} instances`);
                                          }}
                                          className="text-[9px] text-green-600 font-bold hover:underline"
                                        >
                                          Verify Type
                                        </button>
                                        <button 
                                          onClick={() => {
                                            const toReject = item.predictions.filter(p => (p.class || p.category || '').toLowerCase().includes(cat.toLowerCase()) && p.user_verification !== 'rejected');
                                            toReject.forEach((p, idx) => handleFeedback(item.resultId, item.imgIdx, item.predictions.indexOf(p), 'rejected'));
                                            toast.error(`Rejected all ${cat} instances`);
                                          }}
                                          className="text-[9px] text-red-600 font-bold hover:underline"
                                        >
                                          Reject Type
                                        </button>
                                      </div>
                                    </div>
                                    <span className="text-blue-600 font-bold px-1.5 bg-blue-50 rounded">{count}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Analysis List */}
                          <div className="mt-4">
                            <div className="flex justify-between items-end mb-2">
                              <h6 style={{ fontSize: '14px', fontWeight: '700', color: '#374151' }}>Individual Detections:</h6>
                              {item.predictions.some(p => !p.user_verification) && (
                                <button 
                                  onClick={async () => {
                                    setProcessing(true);
                                    try {
                                      const unverified = item.predictions.filter(p => !p.user_verification);
                                      for (let i = 0; i < unverified.length; i++) {
                                        const p = unverified[i];
                                        const pIdx = item.predictions.indexOf(p);
                                        await projectService.submitFeedback(projectId, item.resultId, {
                                          item_index: pIdx,
                                          image_index: 0,
                                          status: 'confirmed'
                                        });
                                      }
                                      toast.success(`Verified ${unverified.length} structures`);
                                      fetchProjectDetails();
                                    } finally {
                                      setProcessing(false);
                                    }
                                  }}
                                  style={{ border: 'none', background: 'transparent', color: '#7c3aed', fontSize: '11px', fontWeight: 'bold', cursor: 'pointer', textDecoration: 'underline' }}
                                >
                                  {processing ? 'Verifying...' : `Verify All (${item.predictions.filter(p => !p.user_verification).length})`}
                                </button>
                              )}
                            </div>
                            <div style={{ maxHeight: '160px', overflowY: 'auto', paddingRight: '8px' }} className="custom-scrollbar">
                              <ul className="space-y-2">
                                {item.predictions.map((pred, pIdx) => {
                                  const riskScore = pred.risk_score || (pred.compliance_score ? (100 - pred.compliance_score) : 0);
                                  const riskLabel = getRiskLabel(riskScore);
                                  const colorClass = getRiskColor(riskScore);

                                  return (
                                    <li key={pIdx} className="text-sm p-3 bg-gray-50 rounded-lg border border-gray-100 transition-all hover:border-gray-300 group">
                                      <div className="flex justify-between items-center">
                                        <span className="font-bold text-gray-800 capitalize">{pred.class || pred.category || 'Structure'}</span>
                                        <div className="flex items-center gap-2">
                                          <span className={`text-[10px] font-extrabold uppercase px-1.5 py-0.5 rounded ${colorClass.replace('text-', 'bg-').replace('600', '100')} ${colorClass}`}>
                                            {riskLabel} {Math.round(100 - (pred.compliance_score || 50))}%
                                          </span>
                                          <span className="text-[10px] text-gray-400 font-mono">{(pred.confidence * 100).toFixed(0)}%</span>
                                        </div>
                                      </div>
                                      
                                      {/* Verification Buttons */}
                                      <div className="mt-3 flex gap-2">
                                        {pred.user_verification === 'confirmed' ? (
                                          <div className="flex items-center gap-1.5 text-green-600 text-xs font-bold bg-green-50 px-2 py-1 rounded border border-green-200">
                                            <span className="w-2 h-2 bg-green-600 rounded-full animate-pulse"></span>
                                            Verified
                                          </div>
                                        ) : pred.user_verification === 'rejected' ? (
                                          <div className="flex items-center gap-1.5 text-red-600 text-xs font-bold bg-red-50 px-2 py-1 rounded border border-red-200">
                                            <span className="w-2 h-2 bg-red-600 rounded-full"></span>
                                            Rejected
                                          </div>
                                        ) : (
                                          <div className="opacity-0 group-hover:opacity-100 transition-opacity flex gap-2">
                                            <button
                                              onClick={() => handleFeedback(item.resultId, item.imgIdx, pIdx, 'confirmed')}
                                              className="px-3 py-1 bg-green-600 hover:bg-green-700 text-white rounded text-[10px] font-bold shadow-sm transition-transform active:scale-95"
                                            >
                                              Confirm
                                            </button>
                                            <button
                                              onClick={() => handleFeedback(item.resultId, item.imgIdx, pIdx, 'rejected')}
                                              className="px-3 py-1 bg-white hover:bg-red-50 text-red-600 border border-red-200 rounded text-[10px] font-bold shadow-sm transition-transform active:scale-95"
                                            >
                                              Reject
                                            </button>
                                          </div>
                                        )}
                                      </div>
                                    </li>
                                  );
                                })}
                                {item.predictions.length === 0 && null}
                              </ul>
                            </div>
                          </div>
                        </div>
                      ))}
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* First simple map-view removed — full-featured map with filters is rendered below */}

        {activeTab === 'change-detection' && (
          <div>
            <h3 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>🔄 Change Detection</h3>
            <p style={{ marginBottom: '24px', color: '#6b7280' }}>Upload two satellite images of the <strong>same area</strong> taken at different times to detect construction changes.</p>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px', marginBottom: '24px' }}>
              <div style={{ border: '2px dashed #d1d5db', borderRadius: '12px', padding: '20px', textAlign: 'center', transition: 'all 0.2s', background: cdPreview1 ? '#f0fdf4' : '#fafafa' }}>
                <h4 style={{ fontWeight: '600', color: '#374151', marginBottom: '8px' }}>📸 Image 1 (Before)</h4>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setCdFile1(e.target.files[0])}
                  style={{ marginBottom: '8px', fontSize: '14px' }}
                />
                {cdPreview1 && (
                  <img src={cdPreview1} alt="Before Preview" style={{ width: '100%', maxHeight: '200px', objectFit: 'cover', borderRadius: '8px', marginTop: '8px', border: '1px solid #e5e7eb' }} />
                )}
                {cdFile1 && <p style={{ marginTop: '4px', fontSize: '13px', color: '#2563eb' }}>{cdFile1.name}</p>}
              </div>

              <div style={{ border: '2px dashed #d1d5db', borderRadius: '12px', padding: '20px', textAlign: 'center', transition: 'all 0.2s', background: cdPreview2 ? '#fef3c7' : '#fafafa' }}>
                <h4 style={{ fontWeight: '600', color: '#374151', marginBottom: '8px' }}>📸 Image 2 (After)</h4>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setCdFile2(e.target.files[0])}
                  style={{ marginBottom: '8px', fontSize: '14px' }}
                />
                {cdPreview2 && (
                  <img src={cdPreview2} alt="After Preview" style={{ width: '100%', maxHeight: '200px', objectFit: 'cover', borderRadius: '8px', marginTop: '8px', border: '1px solid #e5e7eb' }} />
                )}
                {cdFile2 && <p style={{ marginTop: '4px', fontSize: '13px', color: '#2563eb' }}>{cdFile2.name}</p>}
              </div>
            </div>

            <button
              onClick={handleManualChangeDetection}
              disabled={!cdFile1 || !cdFile2 || isDetectingChange}
              style={{
                padding: '14px 28px', borderRadius: '10px', fontWeight: '700', fontSize: '15px',
                color: 'white', border: 'none', cursor: (!cdFile1 || !cdFile2 || isDetectingChange) ? 'not-allowed' : 'pointer',
                background: (!cdFile1 || !cdFile2 || isDetectingChange) ? '#9ca3af' : 'linear-gradient(135deg, #2563eb, #1d4ed8)',
                boxShadow: (!cdFile1 || !cdFile2 || isDetectingChange) ? 'none' : '0 4px 12px rgba(37, 99, 235, 0.3)',
                transition: 'all 0.2s ease', marginBottom: '20px',
                display: 'flex', alignItems: 'center', gap: '8px'
              }}
            >
              {isDetectingChange && <span className="cd-spinner" />}
              {isDetectingChange ? 'Analyzing Changes — Please wait...' : '🔍 Compare Uploaded Images'}
            </button>

            {/* Validation Error Alert */}
            {cdError && (
              <div style={{
                padding: '16px 20px', borderRadius: '10px', marginBottom: '20px',
                background: cdError.isValidation ? '#fef3c7' : '#fee2e2',
                border: `1px solid ${cdError.isValidation ? '#fbbf24' : '#fca5a5'}`,
                display: 'flex', alignItems: 'flex-start', gap: '10px'
              }}>
                <span style={{ fontSize: '20px' }}>{cdError.isValidation ? '⚠️' : '❌'}</span>
                <div>
                  <p style={{ fontWeight: '600', color: cdError.isValidation ? '#92400e' : '#991b1b', marginBottom: '4px' }}>
                    {cdError.isValidation ? 'Area Validation Failed' : 'Change Detection Error'}
                  </p>
                  <p style={{ color: cdError.isValidation ? '#a16207' : '#b91c1c', fontSize: '14px' }}>{cdError.message}</p>
                </div>
              </div>
            )}

            {/* Results Area */}
            {changeDetectionResult && (
              <div style={{ marginTop: '24px', borderTop: '1px solid #e5e7eb', paddingTop: '24px' }}>
                <h4 style={{ fontSize: '18px', fontWeight: '700', color: '#1f2937', marginBottom: '16px' }}>📊 Change Analysis Results</h4>
                
                {/* No Significant Changes Message */}
                {changeDetectionResult.no_significant_changes && (
                  <div style={{
                    padding: '20px', borderRadius: '12px', background: '#f0fdf4', border: '1px solid #bbf7d0',
                    textAlign: 'center', marginBottom: '20px'
                  }}>
                    <span style={{ fontSize: '32px' }}>✅</span>
                    <p style={{ fontSize: '16px', fontWeight: '600', color: '#166534', marginTop: '8px' }}>No Significant Changes Detected</p>
                    <p style={{ fontSize: '14px', color: '#4ade80' }}>Less than 1% of the total image area has changed.</p>
                  </div>
                )}

                {/* 2-Column Comparison Grid */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px', marginBottom: '24px' }}>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    <span style={{ fontSize: '11px', fontWeight: '800', color: '#9ca3af', textTransform: 'uppercase', textAlign: 'center' }}>Before</span>
                    <img
                      src={changeDetectionResult.before_image_path ? `/api/projects/${projectId}/processed-image/${changeDetectionResult.before_image_path}` : cdPreview1}
                      alt="Before"
                      style={{ width: '100%', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}
                      onError={(e) => { if (cdPreview1) e.target.src = cdPreview1; }}
                    />
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    <span style={{ fontSize: '11px', fontWeight: '800', color: '#2563eb', textTransform: 'uppercase', textAlign: 'center' }}>After (Change Masks)</span>
                    <img
                      src={changeDetectionResult.change_map_path ? `/api/projects/${projectId}/processed-image/${changeDetectionResult.change_map_path}` : cdPreview2}
                      alt="After (Change Masks)"
                      style={{ width: '100%', borderRadius: '8px', border: '2px solid #dbeafe', boxShadow: '0 2px 6px rgba(37,99,235,0.15)' }}
                      onError={(e) => { if (cdPreview2) e.target.src = cdPreview2; }}
                    />
                  </div>
                </div>

                {/* Metrics Row */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px', marginBottom: '20px' }}>
                  <div style={{ padding: '16px', background: '#f8fafc', borderRadius: '10px', border: '1px solid #e2e8f0', textAlign: 'center' }}>
                    <span style={{ display: 'block', fontSize: '11px', fontWeight: '700', color: '#94a3b8', textTransform: 'uppercase', marginBottom: '4px' }}>Impact Score</span>
                    <span style={{ fontSize: '24px', fontWeight: '800', color: '#2563eb' }}>{changeDetectionResult.change_score}%</span>
                  </div>
                  <div style={{ padding: '16px', background: '#f8fafc', borderRadius: '10px', border: '1px solid #e2e8f0', textAlign: 'center' }}>
                    <span style={{ display: 'block', fontSize: '11px', fontWeight: '700', color: '#94a3b8', textTransform: 'uppercase', marginBottom: '4px' }}>Changed Area</span>
                    <span style={{ fontSize: '24px', fontWeight: '800', color: '#1f2937' }}>{changeDetectionResult.change_area_sqm || (changeDetectionResult.change_area_pixels * 0.25).toFixed(0)}</span>
                    <span style={{ fontSize: '12px', color: '#94a3b8' }}> sq.m</span>
                  </div>
                  <div style={{ padding: '16px', background: '#f8fafc', borderRadius: '10px', border: '1px solid #e2e8f0', textAlign: 'center' }}>
                    <span style={{ display: 'block', fontSize: '11px', fontWeight: '700', color: '#94a3b8', textTransform: 'uppercase', marginBottom: '4px' }}>Hectares</span>
                    <span style={{ fontSize: '24px', fontWeight: '800', color: '#1f2937' }}>{changeDetectionResult.change_area_hectares || ((changeDetectionResult.change_area_pixels * 0.25) / 10000).toFixed(3)}</span>
                  </div>
                  <div style={{ padding: '16px', background: '#f8fafc', borderRadius: '10px', border: '1px solid #e2e8f0', textAlign: 'center' }}>
                    <span style={{ display: 'block', fontSize: '11px', fontWeight: '700', color: '#94a3b8', textTransform: 'uppercase', marginBottom: '4px' }}>Detections</span>
                    <span style={{ fontSize: '24px', fontWeight: '800', color: '#1f2937' }}>{changeDetectionResult.change_count}</span>
                  </div>
                </div>

                {/* Change Detection Summary Panel */}
                {changeDetectionResult.class_summary && Object.keys(changeDetectionResult.class_summary).length > 0 && (
                  <div style={{ background: '#f8fafc', padding: '20px', borderRadius: '12px', border: '1px solid #e2e8f0', marginBottom: '20px' }}>
                    <h5 style={{ fontSize: '16px', fontWeight: '700', color: '#1f2937', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>📋 Change Detection Summary</h5>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '12px' }}>
                      {Object.entries(changeDetectionResult.class_summary || {}).map(([className, data]) => {
                        const status = cdFeedbackHistory[className]; // 'confirmed' | 'rejected' | undefined
                        return (
                          <div key={className} style={{
                            padding: '14px', background: 'white', borderRadius: '10px',
                            border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)',
                            display: 'flex', alignItems: 'center', gap: '12px',
                            opacity: status === 'rejected' ? 0.5 : 1
                          }}>
                            <span style={{ fontSize: '24px' }}>{data.icon || '🔲'}</span>
                            <div style={{ flex: 1 }}>
                              <p style={{ fontWeight: '700', color: '#1f2937', fontSize: '14px', textTransform: 'capitalize' }}>{className}</p>
                              <div style={{ display: 'flex', gap: '8px', alignItems: 'center', marginTop: '2px' }}>
                                <span style={{
                                  background: data.change_type === 'New' ? '#dcfce7' : data.change_type === 'Reduced' ? '#fee2e2' : '#dbeafe',
                                  color: data.change_type === 'New' ? '#166534' : data.change_type === 'Reduced' ? '#991b1b' : '#1d4ed8',
                                  padding: '2px 8px', borderRadius: '12px', fontSize: '11px', fontWeight: '700'
                                }}>{data.change_type}</span>
                                <span style={{ fontSize: '12px', color: '#6b7280' }}>
                                  {status === 'rejected' ? 0 : data.count} area(s)
                                </span>
                              </div>
                              <p style={{ color: '#6b7280', fontSize: '12px', marginTop: '4px' }}>~{data.area_sqm} sq.m</p>
                              
                              <div style={{ display: 'flex', gap: '6px', marginTop: '8px' }}>
                                {status !== 'confirmed' && (
                                  <button 
                                    onClick={() => setCdFeedbackHistory(prev => ({ ...prev, [className]: 'confirmed' }))}
                                    style={{ padding: '4px 8px', fontSize: '11px', borderRadius: '4px', border: '1px solid #22c55e', background: '#f0fdf4', color: '#166534', cursor: 'pointer' }}
                                  >✓ Confirm</button>
                                )}
                                {status !== 'rejected' && (
                                  <button 
                                    onClick={() => setCdFeedbackHistory(prev => ({ ...prev, [className]: 'rejected' }))}
                                    style={{ padding: '4px 8px', fontSize: '11px', borderRadius: '4px', border: '1px solid #ef4444', background: '#fef2f2', color: '#991b1b', cursor: 'pointer' }}
                                  >✕ Reject</button>
                                )}
                                {status && (
                                  <button 
                                    onClick={() => setCdFeedbackHistory(prev => { const next = {...prev}; delete next[className]; return next; })}
                                    style={{ padding: '4px 8px', fontSize: '11px', borderRadius: '4px', border: '1px solid #d1d5db', background: 'transparent', color: '#4b5563', cursor: 'pointer' }}
                                  >↺ Undo</button>
                                )}
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                <p style={{ fontSize: '12px', color: '#94a3b8', fontStyle: 'italic' }}>
                  Analysis at {changeDetectionResult.timestamp ? parseUtcDate(changeDetectionResult.timestamp).toLocaleString() : 'N/A'}
                </p>
              </div>
            )}
          </div>
        )}

        {/* Duplicate "Land Use Segmentation" section removed — single "Satellite Segmentation" section above is the canonical one */}

        {activeTab === 'map-view' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>
            <div>
              <h3 style={{ fontSize: '20px', fontWeight: '700', color: '#1f2937', marginBottom: '20px' }}>🌍 Map Visualization</h3>
              <p style={{ marginBottom: '20px', color: '#6b7280' }}>
                Upload KML boundaries and switch layers to view satellite data via secure proxy.
              </p>

              {/* Streamlined KML Analysis Toolbar (Filters Removed per User Request) */}
              {(kmlFiles.length > 0 || kmlData.length > 0 || kmlPreviews.length > 0) && (
                <div style={{ padding: '16px 24px', background: 'linear-gradient(135deg, #fffbeb, #fef3c7)', borderRadius: '12px', border: '1px solid #fde68a', marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                    <div style={{ width: '48px', height: '48px', background: '#f59e0b', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyCenter: 'center', color: 'white', fontSize: '24px', boxShadow: '0 4px 10px rgba(245,158,11,0.3)' }}>🛰️</div>
                    <div>
                      <h4 style={{ margin: 0, fontSize: '16px', fontWeight: '800', color: '#92400e' }}>Ready for Territorial Scan</h4>
                      <p style={{ margin: 0, fontSize: '12px', color: '#b45309' }}>{kmlData.length > 0 ? `${kmlData[0].name} detected on map` : 'Loading geographical data...'}</p>
                    </div>
                  </div>
                  
                  <button
                    onClick={() => {
                      const fileToAnalyze = kmlData.length > 0 ? kmlData[0].id : (kmlFiles.length > 0 ? kmlFiles[0].id : (kmlPreviews.length > 0 ? 'preview' : null));
                      if (fileToAnalyze) handleAnalyzeKml(fileToAnalyze);
                      else toast.error('Please select or upload a KML file first.');
                    }}
                    disabled={analyzingKml}
                    style={{
                      background: analyzingKml ? '#9ca3af' : 'linear-gradient(135deg, #b91c1c, #991b1b)',
                      color: 'white', border: 'none', padding: '12px 24px',
                      borderRadius: '10px', fontSize: '15px', fontWeight: '800',
                      cursor: analyzingKml ? 'not-allowed' : 'pointer',
                      boxShadow: analyzingKml ? 'none' : '0 6px 20px rgba(185,28,28,0.4)',
                      transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                      display: 'flex', alignItems: 'center', gap: '12px',
                      textTransform: 'uppercase', letterSpacing: '0.5px'
                    }}
                    onMouseOver={(e) => { if(!analyzingKml) e.currentTarget.style.transform = 'translateY(-2px) scale(1.02)'; }}
                    onMouseOut={(e) => { if(!analyzingKml) e.currentTarget.style.transform = 'translateY(0) scale(1)'; }}
                  >
                    {analyzingKml ? <span className="cd-spinner" style={{ width: '18px', height: '18px' }} /> : '⚡'}
                    {analyzingKml ? 'Scanning Territory...' : 'Extract Scan Details within KML'}
                  </button>
                </div>
              )}
            </div>

            <div style={{ background: '#f8fafc', padding: '24px', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
              {renderUploadSection()}
            </div>

            <div style={{ height: '600px', borderRadius: '12px', overflow: 'hidden', border: '1px solid #e5e7eb' }}>
              {project.latitude && project.longitude ? (
                <MapContainer
                  key={`map-instance-${kmlData.length}-${project.id}`}
                  center={[project.latitude, project.longitude]}
                  zoom={15}
                  style={{ height: '100%', width: '100%' }}
                >
                  <MapBoundsUpdater kmls={[...kmlData, ...kmlPreviews]} project={project} />
                  <LayersControl position="topright">
                    <LayersControl.BaseLayer checked name="Satellite (Esri)">
                      <TileLayer
                        attribution='&copy; Esri'
                        url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                      />
                    </LayersControl.BaseLayer>

                    <LayersControl.BaseLayer name="OpenStreetMap">
                      <TileLayer
                        attribution='&copy; OSM'
                        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                      />
                    </LayersControl.BaseLayer>
                  </LayersControl>

                  {/* Render loaded KMLs and Previews */}
                  {[...kmlData, ...kmlPreviews].map((kmlItem, idx) => {
                    // Extract latest analysis results for this specific KML file
                    const latestResult = getKmlResults()?.find(r => r.detection_data?.placemarks_analyzed > 0);
                    const analysisItems = latestResult?.detection_data?.analysis_results || [];

                    return (
                      <KmlGeoJsonWrapper
                        key={kmlItem.id || idx}
                        kmlItem={kmlItem}
                        analysisItems={analysisItems}
                        activeKmlTypes={activeKmlTypes}
                        getKmlFeatureCategory={getKmlFeatureCategory}
                      />
                    );
                  })}
                </MapContainer>
              ) : (
                <div className="flex items-center justify-center h-full bg-gray-50">
                  <p className="text-gray-500">Location coordinates missing for this project.</p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ProjectDetails;
