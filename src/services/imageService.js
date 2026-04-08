import axios from 'axios';

const loadImageBase64 = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => resolve(reader.result);
    reader.onerror = (error) => reject(error);
  });
};

export const processImage = async (file) => {
  try {
    const image = await loadImageBase64(file);
    
    const response = await axios({
      method: "POST",
      url: "https://serverless.roboflow.com/roofdetection2/1",
      params: {
        api_key: "8gfl3iOixJC7eQmSOPSv"
      },
      data: image,
      headers: {
        "Content-Type": "application/x-www-form-urlencoded"
      }
    });
    
    // Return the processed data with the correct format
    return response.data;
  } catch (error) {
    console.error("Image processing error:", error);
    throw error;
  }
};

// Function to render predictions on a canvas
const renderPredictions = (imageElement, predictions, options = {}) => {
  return new Promise((resolve, reject) => {
    try {
      // Default options
      const defaultOptions = {
        drawBoxes: true,
        drawLabels: true,
        drawConfidence: true,
        censorPredictions: false,
        confidenceThreshold: 0.5,
        boxColor: '#FF0000',
        labelColor: '#FFFFFF',
        labelBackgroundColor: '#FF0000',
        censorColor: '#000000'
      };
      
      // Merge default options with provided options
      const renderOptions = { ...defaultOptions, ...options };
      
      // Create a canvas element
      const canvas = document.createElement('canvas');
      
      // Wait for the image to load
      imageElement.onload = () => {
        // Set canvas dimensions to match the image
        canvas.width = imageElement.naturalWidth;
        canvas.height = imageElement.naturalHeight;
        
        // Get the canvas context for drawing
        const ctx = canvas.getContext('2d');
        
        // Draw the original image on the canvas
        ctx.drawImage(imageElement, 0, 0, canvas.width, canvas.height);
        
        // Filter predictions based on confidence threshold
        const filteredPredictions = predictions.filter(
          pred => pred.confidence >= renderOptions.confidenceThreshold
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
              ctx.font = '14px Arial';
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
      imageElement.onerror = (error) => {
        reject(error);
      };
      
      // Trigger image load if it hasn't already loaded
      if (!imageElement.complete) {
        imageElement.src = imageElement.src;
      } else {
        // If image is already loaded, manually trigger the onload handler
        imageElement.onload();
      }
    } catch (error) {
      reject(error);
    }
  });
};

export const imageService = {
  processImage,
  renderPredictions
};