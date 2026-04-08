import axios from 'axios';

const loadImageBase64 = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => resolve(reader.result);
    reader.onerror = (error) => reject(error);
  });
};

export const processImage = async (file, projectId) => {
  try {
    const image = await loadImageBase64(file);
    const token = localStorage.getItem('access_token');
    const response = await axios({
      method: "POST",
      url: `http://localhost:5000/api/projects/${projectId}/process-images`,
      data: {
        image: image,
        filename: file.name
      },
      headers: {
        "Content-Type": "application/json",
        ...(token ? { "Authorization": `Bearer ${token}` } : {})
      }
    });

    // The backend returns { results: { detections: [{predictions: [...]}] } }
    if (response.data && response.data.results && response.data.results.detections && response.data.results.detections.length > 0) {
      return response.data.results.detections[0];
    }

    // Fallback if the backend returns the old format
    if (response.data && response.data.predictions) {
      return response.data;
    }

    return response.data;
  } catch (error) {
    console.error("Image processing error:", error);
    throw error;
  }
};

// Function to render predictions on a canvas
const renderPredictions = (imageSrc, predictions, options = {}) => {
  return new Promise((resolve, reject) => {
    try {
      // Default options
      const defaultOptions = {
        drawBoxes: true,
        drawLabels: true,
        drawConfidence: true,
        censorPredictions: false,
        confidenceThreshold: 0.01,
        boxColor: '#FF0000',
        labelColor: '#FFFFFF',
        labelBackgroundColor: '#FF0000',
        censorColor: '#000000'
      };

      // Merge default options with provided options
      const renderOptions = { ...defaultOptions, ...options };

      // Create a canvas element
      const canvas = document.createElement('canvas');
      const img = new Image();
      
      img.onload = () => {
        // Set canvas dimensions to match the image
        canvas.width = img.naturalWidth;
        canvas.height = img.naturalHeight;

        // Get the canvas context for drawing
        const ctx = canvas.getContext('2d');

        // Draw the original image on the canvas
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);

        // Filter predictions by confidence threshold to avoid noise
        const filteredPredictions = predictions.filter(pred =>
          pred.confidence >= (renderOptions.confidenceThreshold || 0)
        );

        // Draw each prediction
        filteredPredictions.forEach(pred => {
          // Calculate the bounding box coordinates
          const x = pred.x - pred.width / 2;
          const y = pred.y - pred.height / 2;
          const width = pred.width;
          const height = pred.height;

          if (renderOptions.censorPredictions) {
            // Censor the prediction area
            ctx.fillStyle = renderOptions.censorColor;
            ctx.fillRect(x, y, width, height);
          } else {
            if (renderOptions.drawBoxes) {
              // Draw the bounding box
              ctx.strokeStyle = renderOptions.boxColor;
              ctx.lineWidth = 2;
              ctx.strokeRect(x, y, width, height);
            }

            if (renderOptions.drawLabels || renderOptions.drawConfidence) {
              // Prepare label text
              let labelText = '';
              if (renderOptions.drawLabels) {
                labelText += pred.class;
              }

              if (renderOptions.drawConfidence) {
                if (renderOptions.drawLabels) labelText += ' ';
                labelText += `${(pred.confidence * 100).toFixed(0)}%`;
              }

              // Draw label background
              ctx.font = '24px Arial';
              const textMetrics = ctx.measureText(labelText);
              const textWidth = textMetrics.width;
              const textHeight = 20; // Approximate height of the text

              ctx.fillStyle = renderOptions.labelBackgroundColor;
              ctx.fillRect(x, y - textHeight, textWidth + 10, textHeight);

              // Draw label text
              ctx.fillStyle = renderOptions.labelColor;
              ctx.fillText(labelText, x + 5, y - 5);
            }
          }
        });

        // Convert canvas to data URL and resolve the promise
        const dataUrl = canvas.toDataURL('image/jpeg');
        resolve(dataUrl);
      };

      // Handle image loading error
      img.onerror = (error) => {
        reject(error);
      };

      // Set src to trigger load
      img.src = imageSrc;
    } catch (error) {
      reject(error);
    }
  });
};

export const imageService = {
  processImage,
  renderPredictions
};