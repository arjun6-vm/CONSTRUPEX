from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import timedelta, datetime
import uuid
import json
import zipfile
from io import BytesIO
import shutil
import time
import traceback
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PIL import Image, ImageDraw, ImageFont
import xml.etree.ElementTree as ET
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI
import openai
from dotenv import load_dotenv

# Load environment variables from .env file
# load_dotenv()

# Import enhanced legal compliance engine
from legal_compliance import legal_engine
from ai_preprocessing import AIPreprocessor

# Import Database
from database import db, init_db

app = Flask(__name__)
app.config['SECRET_KEY'] = 'construction-detector-secret-key-2025'
# Default to local SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///construprex.db'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Initialize Database
init_db(app)
# Get the directory where app.py is located
app_dir = os.path.dirname(os.path.abspath(__file__))

app.config['UPLOAD_FOLDER'] = os.path.join(app_dir, 'uploads')
app.config['RESULTS_FOLDER'] = os.path.join(app_dir, 'results')
app.config['PROCESSED_IMAGES_FOLDER'] = os.path.abspath(os.path.join(app_dir, 'processed_images'))
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024
app.config['OPENAI_API_KEY'] = os.getenv('OPENAI_API_KEY', '')

jwt = JWTManager(app)
CORS(app, origins=["http://localhost:3000", "http://localhost:3001"], supports_credentials=True)

# Define distinct colors for each construction/land-use class
CLASS_COLORS = {
    'building': {'fill': (255, 0, 0, 100), 'outline': (255, 0, 0, 255), 'label': 'red'},
    'road': {'fill': (128, 128, 128, 100), 'outline': (128, 128, 128, 255), 'label': 'gray'},
    'water': {'fill': (0, 0, 255, 100), 'outline': (0, 0, 255, 255), 'label': 'blue'},
    'crop land': {'fill': (144, 238, 144, 100), 'outline': (144, 238, 144, 255), 'label': 'green'},
    'forest land': {'fill': (34, 139, 34, 100), 'outline': (34, 139, 34, 255), 'label': 'darkgreen'},
    'empty land': {'fill': (210, 180, 140, 100), 'outline': (210, 180, 140, 255), 'label': 'tan'}
}

def get_class_styles(cls_name):
    c = str(cls_name).lower()
    if 'build' in c or 'struct' in c: return {'fill': (255, 100, 0, 100), 'outline': (255, 100, 0, 255), 'label': 'red'}
    if 'road' in c or 'street' in c: return {'fill': (128, 128, 128, 100), 'outline': (128, 128, 128, 255), 'label': 'gray'}
    if 'empty' in c or 'barren' in c: return {'fill': (210, 180, 140, 100), 'outline': (210, 180, 140, 255), 'label': 'tan'}
    if 'forest' in c or 'tree' in c: return {'fill': (0, 100, 0, 100), 'outline': (0, 100, 0, 255), 'label': 'darkgreen'}
    if 'water' in c or 'lake' in c: return {'fill': (0, 0, 255, 100), 'outline': (0, 0, 255, 255), 'label': 'blue'}
    if 'crop' in c or 'farm' in c: return {'fill': (144, 238, 144, 100), 'outline': (144, 238, 144, 255), 'label': 'green'}
    return {'fill': (0, 255, 0, 100), 'outline': (0, 255, 0, 255), 'label': 'green'}


# Initialize OpenAI components (commented out)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULTS_FOLDER'], exist_ok=True)
os.makedirs(app.config['PROCESSED_IMAGES_FOLDER'], exist_ok=True)

# Initialize GIS Service
from gis_service import GISService
# Connect to PostGIS (path argument is legacy/ignored)
gis_service = GISService()

# Initialize Dataset Manager for Feedback Loop
from dataset_manager import dataset_manager

# Initialize Training Service
from training_service import TrainingService
training_service = TrainingService(dataset_manager)

# Initialize Change Detector (model set after loading below)
from change_detection import ChangeDetector
change_detector = ChangeDetector(app.config['PROCESSED_IMAGES_FOLDER'], model=None)

# Initialize Roboflow Segmentation
from roboflow_segmentation import segment_image as roboflow_segment

# Initialize Bhuvan Service (ISRO)
from bhuvan_service import BhuvanService
bhuvan_service = BhuvanService()

# --- Continuous Learning: Model Management ---
CURRENT_MODEL = None
# Prioritize custom best.pt, fall back to production_model.pt
BEST_MODEL_PATH = os.path.join(app_dir, 'trained_models', 'best.pt')
PRODUCTION_MODEL_PATH = os.path.join(app_dir, 'trained_models', 'production_model.pt')
MODEL_PATH = BEST_MODEL_PATH if os.path.exists(BEST_MODEL_PATH) else PRODUCTION_MODEL_PATH

def load_inference_model():
    """Load the latest trained model if available."""
    global CURRENT_MODEL, MODEL_PATH
    # Re-evaluate priority each time we reload
    MODEL_PATH = BEST_MODEL_PATH if os.path.exists(BEST_MODEL_PATH) else PRODUCTION_MODEL_PATH
    try:
        if os.path.exists(MODEL_PATH):
            from ultralytics import YOLO
            CURRENT_MODEL = YOLO(MODEL_PATH)
            print(f"SUCCESS: Loaded model from {MODEL_PATH}")
            # Update change detector's model reference
            change_detector.model = CURRENT_MODEL
        else:
            print("INFO: No model found. Using mock logic/base model.")
            CURRENT_MODEL = None
    except Exception as e:
        print(f"ERROR: Failed to load model: {e}")
        CURRENT_MODEL = None

# Initial Load
load_inference_model()

# Optional: Try to load a "stable" model as a secondary fallback if production fails
try:
    STABLE_MODEL_PATH = os.path.join(app_dir, 'trained_models', 'stable_model.pt')
    if os.path.exists(STABLE_MODEL_PATH):
        from ultralytics import YOLO
        STABLE_MODEL = YOLO(STABLE_MODEL_PATH)
        print(f"INFO: Stable fallback model loaded from {STABLE_MODEL_PATH}")
    else:
        STABLE_MODEL = None
except Exception:
    STABLE_MODEL = None

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    projects = db.relationship('Project', backref='owner', lazy=True)

class Project(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    location_description = db.Column(db.String(200))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    files = db.relationship('ProjectFile', backref='project', lazy=True, cascade='all, delete-orphan')
    results = db.relationship('DetectionResult', backref='project', lazy=True, cascade='all, delete-orphan')

class ProjectFile(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(20), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    project_id = db.Column(db.String(36), db.ForeignKey('project.id'), nullable=False)

class DetectionResult(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = db.Column(db.String(36), db.ForeignKey('project.id'), nullable=False)
    result_type = db.Column(db.String(20), nullable=False)
    confidence_score = db.Column(db.Float)
    detection_data = db.Column(db.JSON)
    processed_image_path = db.Column(db.String(255), nullable=True)  # Path to the processed image
    processed_at = db.Column(db.DateTime, default=datetime.utcnow)

def parse_kml_content(kml_path):
    try:
        # Read as bytes to handle potential encoding issues
        with open(kml_path, 'rb') as f:
            kml_bytes = f.read()
        
        # Parse XML
        root = ET.fromstring(kml_bytes)

        # Handle namespaces dynamically
        placemarks = []
        for element in root.iter():
            if element.tag.endswith('Placemark'):
                placemark = element
                tag_name = placemark.tag
                if '}' in tag_name:
                    ns_uri = tag_name.split('}')[0].strip('{')
                    local_ns = {'ns': ns_uri}
                else:
                    local_ns = {}
                
                def find_in_ns(node, name):
                    if not local_ns:
                        # Try both with and without namespace if element.tag mentions namespace
                        res = node.find(name)
                        if res is None:
                            # Search by tag endswith if direct match fails
                            for child in node:
                                if child.tag.endswith(name):
                                    return child
                        return res
                    return node.find(f'ns:{name}', local_ns)
                
                name_node = find_in_ns(placemark, 'name')
                description_node = find_in_ns(placemark, 'description')
                
                # Coordinates can be nested deep (Point/Polygon/LinearRing)
                coordinates_node = None
                for child in placemark.iter():
                    if child.tag.endswith('coordinates'):
                        coordinates_node = child
                        break

                parsed_coords = []
                if coordinates_node is not None and coordinates_node.text:
                    coords_str = coordinates_node.text.strip()
                    for coord_set in coords_str.split():
                        parts = coord_set.strip().split(',')
                        if len(parts) >= 2:
                            try:
                                lon = float(parts[0])
                                lat = float(parts[1])
                                alt = float(parts[2]) if len(parts) > 2 else 0.0
                                parsed_coords.append([lon, lat, alt])
                            except ValueError:
                                continue

                # Geometry type detection
                geom_type = 'Unknown'
                for child in placemark:
                    tag = child.tag
                    if tag.endswith('Point'):
                        geom_type = 'Point'
                    elif tag.endswith('Polygon'):
                        geom_type = 'Polygon'
                    elif tag.endswith('LineString'):
                        geom_type = 'LineString'

                placemark_data = {
                    'name': name_node.text if name_node is not None and name_node.text else 'Unnamed',
                    'description': description_node.text if description_node is not None and description_node.text else '',
                    'coordinates': parsed_coords,
                    'geometry_type': geom_type
                }
                placemarks.append(placemark_data)

        return {
            'total_placemarks': len(placemarks),
            'placemarks': placemarks,
            'content': ET.tostring(root, encoding='unicode')
        }
    except Exception as e:
        print(f"Error parsing KML: {e}")
        return {'error': f'Failed to parse KML: {str(e)}'}

def analyze_kml_compliance(kml_data):
    """Analyze KML data for construction compliance and legality using enhanced rule-based analysis"""
    # Extract basic information from KML
    placemarks = kml_data.get('placemarks', [])
    total_constructions = len(placemarks)

    if total_constructions == 0:
        return {
            'error': 'No constructions found in KML file'
        }

    # Use enhanced rule-based analysis as primary method
    # (LangChain integration commented out due to version conflicts)
    return enhanced_rule_based_analysis(placemarks)
    
def enhanced_rule_based_analysis(placemarks, project_location=None):
    """Enhanced rule-based analysis using comprehensive legal compliance engine"""
    try:
        # Use the new legal compliance engine for comprehensive analysis
        return legal_engine.analyze_construction_compliance(placemarks, project_location, gis_service=gis_service)

    except Exception as e:
        # Fallback to basic analysis if enhanced engine fails
        print(f"Enhanced legal analysis failed: {str(e)}, using fallback")

        total_constructions = len(placemarks)
        legal_constructions = 0
        illegal_constructions = 0
        recommendations = []

        for i, placemark in enumerate(placemarks):
            construction_id = f"construction_{i+1}"
            name = placemark.get('name', 'Unknown')
            description = placemark.get('description', '').lower()

            # Basic keyword-based classification as fallback
            illegal_keywords = ['illegal', 'unauthorized', 'encroachment', 'violation']
            legal_keywords = ['approved', 'permit', 'licensed', 'authorized']

            has_illegal_keywords = any(keyword in description for keyword in illegal_keywords)
            has_legal_keywords = any(keyword in description for keyword in legal_keywords)

            if has_illegal_keywords:
                status = 'illegal'
                reason = "Contains indicators of unauthorized construction"
                recommendation = "Conduct field inspection and verify permits"
                illegal_constructions += 1
            elif has_legal_keywords:
                status = 'legal'
                reason = "Contains indicators of authorized construction"
                recommendation = "Verify permit details"
                legal_constructions += 1
            else:
                status = 'requires_inspection'
                reason = "No clear compliance indicators"
                recommendation = "Further investigation required"
                legal_constructions += 1

            recommendations.append({
                'construction_id': construction_id,
                'name': name,
                'status': status,
                'reason': reason,
                'recommendation': recommendation
            })

        compliance_rate = round((legal_constructions / total_constructions) * 100, 1) if total_constructions > 0 else 0

        if compliance_rate >= 80:
            risk_level = "Low"
        elif compliance_rate >= 60:
            risk_level = "Medium"
        else:
            risk_level = "High"

        assessment = {
            'total_constructions': total_constructions,
            'legal_constructions': legal_constructions,
            'illegal_constructions': illegal_constructions,
            'compliance_rate': compliance_rate,
            'risk_level': risk_level,
            'confidence_score': 60,
            'recommendations': recommendations
        }

        return {
            'assessment': assessment,
            'analysis_method': 'Basic fallback analysis',
            'timestamp': datetime.utcnow().isoformat(),
            'error': f'Enhanced analysis failed: {str(e)}'
        }

@app.route('/api/projects', methods=['GET', 'POST'])
@jwt_required()
def manage_projects():
    user_id = get_jwt_identity()

    if request.method == 'GET':
        try:
            projects = Project.query.filter_by(user_id=user_id).all()
            return jsonify([{
                'id': p.id, 'name': p.name, 'description': p.description,
                'latitude': p.latitude, 'longitude': p.longitude,
                'location_description': p.location_description,
                'created_at': p.created_at.isoformat(),
                'updated_at': p.updated_at.isoformat(),
                'file_count': len(p.files),
                'image_files': len([f for f in p.files if f.file_type == 'image']),
                'kml_files': len([f for f in p.files if f.file_type == 'kml']),
                'result_count': len(p.results)
            } for p in projects])
        except Exception as e:
            app.logger.error(f"Error in manage_projects GET: {str(e)}")
            return jsonify({'message': f'Error: {str(e)}'}), 500

    elif request.method == 'POST':
        try:
            # Handle JSON parsing errors specifically
            try:
                data = request.get_json()
            except Exception as json_error:
                app.logger.error(f"JSON parsing error: {str(json_error)}")
                return jsonify({'message': 'Invalid JSON data provided'}), 400

            if not data:
                return jsonify({'message': 'No data provided'}), 400

            # Validate required fields
            if 'name' not in data:
                return jsonify({'message': 'Project name is required'}), 422
            if 'latitude' not in data or 'longitude' not in data:
                return jsonify({'message': 'Project location (latitude and longitude) is required'}), 422
            
            # Validate latitude and longitude types
            try:
                latitude = float(data['latitude'])
                longitude = float(data['longitude'])
            except (ValueError, TypeError):
                return jsonify({'message': 'Latitude and longitude must be valid numbers'}), 422

            project = Project(
                name=data['name'],
                description=data.get('description', ''),
                latitude=latitude,
                longitude=longitude,
                location_description=data.get('location_description', ''),
                user_id=user_id
            )
            db.session.add(project)
            db.session.commit()
            os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], project.id), exist_ok=True)
            return jsonify({'id': project.id, 'message': 'Project created successfully'}), 201
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Error creating project: {str(e)}")
            return jsonify({'message': f'Failed to create project: {str(e)}'}), 500

@app.route('/api/projects/<project_id>', methods=['GET', 'DELETE'])
@jwt_required()
def project_details(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    if request.method == 'GET':
        # Get detailed results including processed image paths
        results_data = []
        for r in project.results:
            result_data = {
                'id': r.id,
                'result_type': r.result_type,
                'confidence_score': r.confidence_score,
                'processed_at': r.processed_at.isoformat()
            }

            # Add processed image paths if available
            if r.processed_image_path:
                result_data['processed_image_paths'] = r.processed_image_path.split(',')

            # Add detection data if available
            if r.detection_data:
                result_data['detection_data'] = r.detection_data

            results_data.append(result_data)

        return jsonify({
            'id': project.id, 'name': project.name, 'description': project.description,
            'latitude': project.latitude, 'longitude': project.longitude,
            'location_description': project.location_description,
            'created_at': project.created_at.isoformat(),
            'files': [{'id': f.id, 'filename': f.filename, 'original_filename': f.original_filename, 'file_type': f.file_type,
                      'file_size': f.file_size, 'upload_date': f.upload_date.isoformat()} for f in project.files],
            'results': results_data
        })

    elif request.method == 'DELETE':
        project_dir = os.path.join(app.config['UPLOAD_FOLDER'], project.id)
        if os.path.exists(project_dir):
            shutil.rmtree(project_dir)
        db.session.delete(project)
        db.session.commit()
        return jsonify({'message': 'Project deleted successfully'})
                
ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'tiff', 'tif', 'geotiff'}
ALLOWED_KML_EXTENSIONS = {'kml', 'kmz'}

def allowed_file(filename, file_type):
    if '.' not in filename:
        return False
    extension = filename.rsplit('.', 1)[1].lower()
    if file_type == 'image':
        return extension in ALLOWED_IMAGE_EXTENSIONS
    elif file_type == 'kml':
        return extension in ALLOWED_KML_EXTENSIONS
    return False

@app.route('/api/projects/<project_id>/upload', methods=['POST'])
@jwt_required()
def upload_file(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    try:
        if 'file' not in request.files:
            return jsonify({'message': 'No file provided'}), 400

        file = request.files['file']
        file_type = request.form.get('file_type')

        if file.filename == '' or not allowed_file(file.filename, file_type):
            return jsonify({'message': 'Invalid file'}), 400

        project_dir = os.path.join(app.config['UPLOAD_FOLDER'], project_id)
        os.makedirs(project_dir, exist_ok=True)

        filename = secure_filename(f"{uuid.uuid4()}_{file.filename}")
        file_path = os.path.join(project_dir, filename)
        file.save(file_path)

        project_file = ProjectFile(
            filename=filename, original_filename=file.filename, file_type=file_type,
            file_path=file_path, file_size=os.path.getsize(file_path), project_id=project_id
        )
        db.session.add(project_file)
        db.session.commit()

        return jsonify({
            'message': 'File uploaded successfully', 'file_id': project_file.id,
            'file_info': {
                'id': project_file.id, 'filename': project_file.original_filename,
                'file_type': project_file.file_type, 'file_size': project_file.file_size,
                'upload_date': project_file.upload_date.isoformat()
            }
        }), 201
    except Exception as e:
        return jsonify({'message': f'Upload failed: {str(e)}'}), 500

@app.route('/api/projects/<project_id>/images/<file_id>/enhance', methods=['POST'])
@jwt_required()
def enhance_image(project_id, file_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    file_record = ProjectFile.query.filter_by(id=file_id, project_id=project_id).first()
    if not file_record:
        return jsonify({'message': 'File not found'}), 404

    try:
        # Read original file
        with open(file_record.file_path, 'rb') as f:
            image_bytes = f.read()

        # Apply CLAHE
        enhanced_bytes = AIPreprocessor.apply_clahe(image_bytes)

        # Save enhanced version
        filename_parts = os.path.splitext(file_record.filename)
        enhanced_filename = f"{filename_parts[0]}_enhanced{filename_parts[1]}"
        enhanced_path = os.path.join(os.path.dirname(file_record.file_path), enhanced_filename)
        
        with open(enhanced_path, 'wb') as f:
            f.write(enhanced_bytes)

        # Create DB record for enhanced file
        enhanced_file = ProjectFile(
            filename=enhanced_filename,
            original_filename=f"Enhanced_{file_record.original_filename}",
            file_type='image',
            file_path=enhanced_path,
            file_size=len(enhanced_bytes),
            project_id=project_id
        )
        db.session.add(enhanced_file)
        db.session.commit()

        return jsonify({
            'message': 'Image enhanced successfully',
            'original_id': file_id,
            'enhanced_id': enhanced_file.id,
            'enhanced_url': f"/api/projects/{project_id}/processed-image/{enhanced_filename}" 
        })

    except Exception as e:
        return jsonify({'message': f'Enhancement failed: {str(e)}'}), 500

@app.route('/api/projects/<project_id>/process-images', methods=['POST'])
@jwt_required()
def process_images(project_id):
    print(f"DEBUG: process_images called for project {project_id}")
    user_id = get_jwt_identity()
    print(f"DEBUG: user_id from JWT: {user_id}")
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        print(f"DEBUG: Project {project_id} not found for user {user_id}")
        return jsonify({'message': 'Project not found'}), 404

    # Allow processing either from provided Roboflow data (legacy) OR raw image upload/file_id
    data = request.get_json() or {}
    
    roboflow_predictions = data.get('predictions', [])
    image_data_base64 = data.get('image')
    file_id = data.get('file_id')
    target_image_path = None
    
    # If predictions are not in the payload, perform server-side API inference
    if not roboflow_predictions:
        print("[AI] PERFORMING API INFERENCE (ROBOFLOW)...")
        # Save base64 to temp file
        import base64
        from roboflow_segmentation import segment_image as roboflow_segment
        
        # 1. Get image path
        if file_id:
            file_record = ProjectFile.query.filter_by(id=file_id, project_id=project_id).first()
            if file_record:
                target_image_path = file_record.file_path
        
        if not target_image_path and image_data_base64:
            if ',' in image_data_base64:
                image_data_base64 = image_data_base64.split(',', 1)[1]
            temp_filename = f"inference_{uuid.uuid4()}.jpg"
            target_image_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
            with open(target_image_path, 'wb') as f:
                f.write(base64.b64decode(image_data_base64))
                
        if not target_image_path:
            return jsonify({'message': 'No image data provided for inference'}), 400
            
        try:
            seg_result = roboflow_segment(target_image_path)
            data_part = seg_result[0] if isinstance(seg_result, list) else seg_result
            roboflow_predictions = data_part.get('predictions', {}).get('predictions', []) if isinstance(data_part.get('predictions'), dict) else data_part.get('predictions', [])
        except Exception as e:
            print(f"Error in Roboflow API: {e}")
            return jsonify({'message': f'Roboflow API error: {str(e)}'}), 500

    if not roboflow_predictions:
        return jsonify({'message': 'No predictions generated or provided'}), 400

    # Convert predictions to satellite detections format for legal compliance analysis
    satellite_detections = []
    for i, pred in enumerate(roboflow_predictions):
        # Calculate area from bounding box (approximate)
        width = pred.get('width', 0)
        height = pred.get('height', 0)
        area = width * height  # This is in pixels, will be converted to square meters in legal engine

        satellite_detection = {
            'name': f"Satellite Detection {i+1}",
            'description': f"AI-detected {pred.get('class', 'construction')} with {pred.get('confidence', 0)*100:.1f}% confidence",
            'coordinates': '',  # Will be set based on image geolocation if available
            'geometry_type': 'Polygon',  # Satellite detections are typically polygons
            'satellite_detected': True,
            'detection_confidence': pred.get('confidence', 0),
            'construction_type': pred.get('class', 'unknown').capitalize(),
            'area': area,
            'dimensions': {
                'width': width,
                'height': height,
                'bbox': [pred.get('x', 0), pred.get('y', 0), width, height]
            }
        }
        satellite_detections.append(satellite_detection)

    # Use legal compliance engine to analyze satellite detections
    project_location = {
        'latitude': project.latitude,
        'longitude': project.longitude
    }

    try:
        legal_analysis = legal_engine.analyze_construction_compliance(
            placemarks=[],  # No KML placemarks for pure satellite analysis
            project_location=project_location,
            satellite_detections=satellite_detections,
            gis_service=gis_service
        )
    except Exception as e:
        print(f"Legal compliance analysis failed: {str(e)}, using fallback")
        # Fallback to basic analysis
        legal_analysis = {
            'total_constructions': len(satellite_detections),
            'legal_constructions': len(satellite_detections) // 2,
            'illegal_constructions': len(satellite_detections) - (len(satellite_detections) // 2),
            'requires_inspection': 0,
            'compliance_rate': 50.0,
            'risk_level': 'Medium',
            'confidence_score': 60.0,
            'detailed_analysis': [{
                'name': f"Satellite Detection {i+1}",
                'overall_status': 'requires_inspection',
                'compliance_score': 50.0,
                'detection_confidence': pred.get('confidence', 0),
                'construction_type': pred.get('class', 'unknown').capitalize()
            } for i, pred in enumerate(roboflow_predictions)],
            'recommendations': ['Satellite detections require manual verification'],
            'satellite_integration': True,
            'timestamp': datetime.utcnow().isoformat()
        }

    # Create enhanced results structure with legal compliance analysis
    results = {
        'total_images': 1,
        'detections': [{
            'file_id': file_id or 'local_upload',
            'filename': data.get('filename', 'uploaded_image'),
            'constructions': [{
                'id': f'det_{i}',
                'bbox': [pred.get('x'), pred.get('y'), pred.get('width'), pred.get('height')],
                'confidence': pred.get('confidence', 0),
                'legal_status': 'REQUIRES_INSPECTION',
                'compliance_score': 50.0,
                'risk_score': 0,
                'risk_factors': [],
                'class': pred.get('class', 'unknown').capitalize(),
                'area': satellite_detections[i]['area'] if i < len(satellite_detections) else 0
            } for i, pred in enumerate(roboflow_predictions)],
            'predictions': roboflow_predictions, # Added for frontend compatibility
            'construction_count': len(roboflow_predictions)
        }],
        'confidence_score': (legal_analysis.get('compliance_rate', 60.0) / 100.0),
        'legal_analysis': legal_analysis,  # Include full legal compliance analysis
        'summary': {
            'total_constructions_detected': len(roboflow_predictions),
            'legal_constructions': legal_analysis.get('legal_constructions', 0),
            'illegal_constructions': legal_analysis.get('illegal_constructions', 0),
            'requires_inspection': legal_analysis.get('requires_inspection', 0),
            'compliance_rate': (legal_analysis.get('compliance_rate', 50.0) / 100.0),
            'risk_level': legal_analysis.get('risk_level', 'Medium'),
            'change_detection_areas': 0
        }
    }
        # Generate processed image paths for each detection and save the processed image
    processed_image_paths = []
    for detection in results['detections']:
        # Create a unique filename for the processed image
        original_filename = os.path.splitext(detection['filename'])[0]
        processed_filename = f"{original_filename}_processed_{uuid.uuid4()}.jpg"
        processed_filepath = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], processed_filename)

        # Save the image data from Roboflow if available
        if 'image' in data:
            try:
                # The image data might be base64 encoded
                import base64
                from PIL import Image
                import io

                # Remove the data:image/jpeg;base64, prefix if present
                image_data = data['image']
                if ',' in image_data:
                    image_data = image_data.split(',', 1)[1]

                # Decode the base64 image
                image_bytes = base64.b64decode(image_data)
                image = Image.open(io.BytesIO(image_bytes))
                # Draw bounding boxes and labels on the image
                draw = ImageDraw.Draw(image)
                try:
                    # Try to use a larger font for better visibility
                    font = ImageFont.truetype("arial.ttf", 40) 
                except IOError:
                    font = ImageFont.load_default()

                # Draw polygon masks instead of bounding boxes
                overlay = Image.new('RGBA', image.size, (0,0,0,0))
                overlay_draw = ImageDraw.Draw(overlay)
                
                for pred in roboflow_predictions:
                    cls_name = pred.get('class', 'structure').lower()
                    styles = get_class_styles(cls_name)
                    
                    points = pred.get('points', [])
                    if points:
                        poly = [(p['x'], p['y']) for p in points]
                        if len(poly) >= 3:
                            # Use class-specific colors for segmentation masks
                            overlay_draw.polygon(poly, fill=styles['fill'], outline=styles['outline'])
                            
                    # Optional: still draw the label at the center
                    if 'x' in pred and 'y' in pred:
                        label = f"{cls_name.capitalize()} ({pred.get('confidence', 0):.2f})"
                        overlay_draw.text((pred['x'], pred['y']), label, fill=styles['label'], font=font)

                # Composite the mask over the original image
                image = Image.alpha_composite(image.convert('RGBA'), overlay)

                # Convert to RGB to prevent crashes when saving PNG (RGBA) as JPG
                image = image.convert('RGB')
                image.save(processed_filepath)
                print(f"Saved processed image: {processed_filepath}")
            except Exception as e:
                print(f"Error saving processed image from Roboflow: {str(e)}")
                # Fallback to test image if available
                test_image_path = os.path.join(os.path.dirname(app.config['PROCESSED_IMAGES_FOLDER']), 'test.jpg')
                if os.path.exists(test_image_path):
                    try:
                        shutil.copy(test_image_path, processed_filepath)
                        print(f"Created fallback processed image: {processed_filepath}")
                    except Exception as e:
                        print(f"Error creating fallback processed image: {str(e)}")
        elif target_image_path and os.path.exists(target_image_path):
            # If no image data in JSON (local inference), use the target_image_path from disk
            try:
                from PIL import Image, ImageDraw, ImageFont
                image = Image.open(target_image_path)
                draw = ImageDraw.Draw(image)
                
                try:
                    font = ImageFont.truetype("arial.ttf", 40)
                except IOError:
                    font = ImageFont.load_default()

                for pred in roboflow_predictions:
                    cls_name = pred.get('class', 'structure').lower()
                    styles = get_class_styles(cls_name)
                    
                    points = pred.get('points', [])
                    if points:
                        poly = [(p['x'], p['y']) for p in points]
                        if len(poly) >= 3:
                            # Use class-specific colors for masks
                            overlay = Image.new('RGBA', image.size, (0,0,0,0))
                            overlay_draw = ImageDraw.Draw(overlay)
                            overlay_draw.polygon(poly, fill=styles['fill'], outline=styles['outline'])
                            image = Image.alpha_composite(image.convert('RGBA'), overlay)
                            draw = ImageDraw.Draw(image) # Recreate draw after composite if needed
                    
                    if 'x' in pred and 'y' in pred:
                        label = f"{cls_name.capitalize()} ({pred.get('confidence', 0):.2f})"
                        draw.text((pred['x'], pred['y'] - 10), label, fill=styles['label'], font=font)

                image = image.convert('RGB')
                image.save(processed_filepath)
                print(f"Saved processed image from local file: {processed_filepath}")
            except Exception as e:
                print(f"Error drawing on local file: {e}")
        else:
            # Fallback to test image if no image data is available
            test_image_path = os.path.join(os.path.dirname(app.config['PROCESSED_IMAGES_FOLDER']), 'test.jpg')
            if os.path.exists(test_image_path):
                try:
                    shutil.copy(test_image_path, processed_filepath)
                    print(f"Created fallback processed image: {processed_filepath}")
                except Exception as e:
                    print(f"Error creating fallback processed image: {str(e)}")

        detection['processed_image'] = processed_filename
        detection['processed_image_path'] = processed_filename  # Store just the filename, not the full path
        processed_image_paths.append(processed_filename)

    detection_result = DetectionResult(
        project_id=project_id, result_type='image_analysis',
        confidence_score=results.get('confidence_score'), detection_data=results,
        processed_image_path=','.join(processed_image_paths)
    )

    # Add processed_image_paths to the results for frontend access
    results['processed_image_paths'] = processed_image_paths
    db.session.add(detection_result)
    db.session.commit()

    return jsonify({'message': 'Images processed successfully',
                   'result_id': detection_result.id, 'results': results})

@app.route('/api/projects/<project_id>/results/<string:result_id>/feedback', methods=['POST'])
@jwt_required()
def submit_feedback(project_id, result_id):
    """
    Submit user feedback (Confirm/Reject) for a detection.
    Payload: { "item_index": 0, "status": "confirmed"|"rejected" }
    """
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    result = DetectionResult.query.get(result_id)
    if not result:
        return jsonify({'message': 'Result not found'}), 404
        
    data = request.get_json()
    item_index = data.get('item_index')
    image_index = data.get('image_index')
    status = data.get('status')
    
    if item_index is None or status not in ['confirmed', 'rejected']:
        return jsonify({'message': 'Invalid feedback data'}), 400
        
    detection_data = result.detection_data.copy() if result.detection_data else {}
    updated = False
    
    target_detection = None
    original_image_path = None
    
    try:
        if 'detections' in detection_data:
            if image_index is not None and 0 <= image_index < len(detection_data['detections']):
                img_res = detection_data['detections'][image_index]
                if 'constructions' in img_res:
                    if 0 <= item_index < len(img_res['constructions']):
                        target_detection = img_res['constructions'][item_index]
                        updated = True
                        base_filename = img_res.get('filename')
                        if base_filename:
                            original_image_path = os.path.join(app.config['UPLOAD_FOLDER'], base_filename)
            else:
                # Fallback if image_index isn't provided or is invalid
                for img_res in detection_data['detections']:
                    if 'constructions' in img_res:
                        if 0 <= item_index < len(img_res['constructions']):
                            target_detection = img_res['constructions'][item_index]
                            updated = True
                            base_filename = img_res.get('filename')
                            if base_filename:
                                original_image_path = os.path.join(app.config['UPLOAD_FOLDER'], base_filename)
                            break
                            
        elif 'analysis_results' in detection_data:
             if 0 <= item_index < len(detection_data['analysis_results']):
                 target_detection = detection_data['analysis_results'][item_index]
                 updated = True
                 
    except Exception as e:
        print(f"Error locating detection: {e}")
        
    if target_detection:
        target_detection['user_verification'] = status
        target_detection['verified_at'] = datetime.utcnow().isoformat()
        
        # Save to Dataset if confirmed
        if status == 'confirmed' and original_image_path:
            bbox = target_detection.get('bbox')
            label = target_detection.get('class', 'unknown')
            if bbox:
                dataset_manager.save_verified_sample(original_image_path, bbox, label, status)
            
        from sqlalchemy.orm.attributes import flag_modified
        result.detection_data = detection_data
        flag_modified(result, 'detection_data')
        db.session.commit()
        return jsonify({'message': 'Feedback recorded', 'verification': target_detection['user_verification']})
    else:
        return jsonify({'message': 'Detection not found in result'}), 404


@app.route('/api/admin/retrain', methods=['POST'])
@jwt_required()
def trigger_retrain():
    """
    Manually trigger the model fine-tuning process.
    """
    # In a real app, check for admin role here
    status = training_service.check_and_train()
    return jsonify(status)

@app.route('/api/projects/<project_id>/segment', methods=['POST'])
@jwt_required()
def run_segmentation(project_id):
    """
    Run segmentation on an uploaded image or project image using Roboflow.
    """
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    data = request.json or {}
    image_data = data.get('image')
    filename = data.get('filename', 'segment_image.jpg')

    if not image_data:
        return jsonify({'message': 'No image data provided'}), 400

    try:
        # Decode base64 image
        import base64
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        temp_img_path = os.path.join(app.config['UPLOAD_FOLDER'], f"temp_seg_{uuid.uuid4()}.jpg")
        with open(temp_img_path, 'wb') as f:
            f.write(base64.b64decode(image_data))

        # Run Roboflow Segmentation
        seg_result = roboflow_segment(temp_img_path)

        # Standardize detections
        standardized_constructions = []
        data_part = seg_result[0] if isinstance(seg_result, list) else seg_result
        preds = data_part.get('predictions', {}).get('predictions', []) if isinstance(data_part.get('predictions'), dict) else data_part.get('predictions', [])
        
        for i, pred in enumerate(preds):
            standardized_constructions.append({
                'id': f'seg_det_{i}',
                'class': pred.get('class', 'structure'),
                'confidence': pred.get('confidence', 0),
                'risk_score': (1 - pred.get('confidence', 0)) * 100,
                'legal_status': 'REQUIRES_INSPECTION',
                'risk_factors': ['Identified via Unified Segmentation Pass']
            })

        # Save processed image with overlay
        processed_filename = f"seg_processed_{uuid.uuid4()}.jpg"
        processed_filepath = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], processed_filename)
        
        from PIL import Image, ImageDraw
        img = Image.open(temp_img_path).convert('RGB')
        overlay = Image.new('RGBA', img.size, (0,0,0,0))
        draw = ImageDraw.Draw(overlay)
        
        try:
            font = ImageFont.truetype("arial.ttf", 15)
        except IOError:
            font = ImageFont.load_default()

        for pred in preds:
            cls_name = pred.get('class', 'structure').lower()
            styles = get_class_styles(cls_name)
            
            points = pred.get('points', [])
            if points:
                # points is a list of {'x': val, 'y': val}
                poly = [(p['x'], p['y']) for p in points]
                if len(poly) >= 3:
                    # Use class-specific colors for masks
                    draw.polygon(poly, fill=styles['fill'], outline=styles['outline'])
                    
            # Optionally add the label at the center of the detection
            if 'x' in pred and 'y' in pred:
                label = f"{cls_name.capitalize()} ({pred.get('confidence', 0):.2f})"
                draw.text((pred['x'], pred['y']), label, fill=styles['label'], font=font)
        
        final_img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
        final_img.save(processed_filepath)

        # Georeferencing Bounds (Use project defaults if not provided in request)
        snapshot_width = data.get('width', img.width)
        snapshot_height = data.get('height', img.height)
        
        # Determine logical bounds for interpolation
        # If no bounds in request, we use a small +/- 0.01 degree window around project center
        min_lon = data.get('min_lon', project.longitude - 0.01)
        max_lon = data.get('max_lon', project.longitude + 0.01)
        min_lat = data.get('min_lat', project.latitude - 0.01)
        max_lat = data.get('max_lat', project.latitude + 0.01)

        # Enhanced Georeferencing for Segmentation Objects
        for pred in preds:
            pixel_x = pred.get('x', 0)
            pixel_y = pred.get('y', 0)
            
            # Linear Interpolation
            pred_lon = min_lon + (pixel_x / snapshot_width) * (max_lon - min_lon)
            pred_lat = max_lat - (pixel_y / snapshot_height) * (max_lat - min_lat)
            
            # Normalize Longitude to -180 to 180
            pred_lon = (pred_lon + 180) % 360 - 180
            
            pred['lat'] = pred_lat
            pred['lon'] = pred_lon
            pred['coordinates'] = f"{pred_lat:.6f}, {pred_lon:.6f}"

        prediction_results = {
            'assessment': {
                'confidence_score': sum(p.get('confidence', 0) for p in preds) / len(preds) if preds else 0,
                'compliance_rate': 0
            },
            'analysis_results': preds,
            'processed_image_path': processed_filename,
            'segmentation_result': seg_result
        }

        # Save to DB
        detection_result = DetectionResult(
            project_id=project_id,
            result_type='segmentation',
            confidence_score=prediction_results['assessment']['confidence_score'],
            detection_data=prediction_results,
            processed_image_path=processed_filename
        )
        db.session.add(detection_result)
        db.session.commit()

        return jsonify({'message': 'Unified Segmentation complete', 'results': prediction_results})

    except Exception as e:
        print(f"Segmentation Analysis error: {e}")
        return jsonify({'message': f'Segmentation Analysis Error: {str(e)}'}), 500

@app.route('/api/projects/<project_id>/change-detection', methods=['POST'])
@jwt_required()
def run_change_detection_json(project_id):
    """
    Run change detection from base64 JSON payload.
    """
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    data = request.json or {}
    img1_base64 = data.get('image1')
    img2_base64 = data.get('image2')

    if not img1_base64 or not img2_base64:
        return jsonify({'message': 'Both image1 and image2 (base64) are required'}), 400

    try:
        import base64
        path1 = os.path.join(app.config['UPLOAD_FOLDER'], f"cd1_json_{uuid.uuid4()}.jpg")
        path2 = os.path.join(app.config['UPLOAD_FOLDER'], f"cd2_json_{uuid.uuid4()}.jpg")
        
        for p, b64 in [(path1, img1_base64), (path2, img2_base64)]:
            if ',' in b64: b64 = b64.split(',')[1]
            with open(p, 'wb') as f:
                f.write(base64.b64decode(b64))

        result = change_detector.detect_changes(path1, path2)

        if result.get('success'):
            # Move the temporary input images to PROCESSED_IMAGES_FOLDER so they can be served
            final_before_name = f"before_{uuid.uuid4()}.jpg"
            final_after_name = f"after_{uuid.uuid4()}.jpg"
            
            final_before_path = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], final_before_name)
            final_after_path = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], final_after_name)
            
            import shutil
            shutil.move(path1, final_before_path)
            shutil.move(path2, final_after_path)
            
            render_data = result.copy()
            render_data['before_image_path'] = final_before_name
            render_data['after_image_path'] = final_after_name
            
            change_result = DetectionResult(
                project_id=project_id,
                result_type='change_detection',
                confidence_score=result.get('change_score', 0),
                detection_data=render_data,
                processed_image_path=result.get('change_map_path')
            )
            db.session.add(change_result)
            db.session.commit()

        # Cleanup temp files if they still exist (unlikely if they were moved)
        if os.path.exists(path1): os.remove(path1)
        if os.path.exists(path2): os.remove(path2)
        
        if result.get('success'):
            return jsonify({'message': 'Change detection complete', 'result': result})
        else:
            # Return validation errors with 400, other errors with 500
            status_code = 400 if "different locations" in result.get('error', '') else 500
            return jsonify({
                'message': result.get('error', 'Change detection failed'),
                'validation_failed': result.get('validation_failed', False)
            }), status_code
    except Exception as e:
        print(f"JSON Change Detection error: {e}")
        return jsonify({'message': f'Change Detection Error: {str(e)}'}), 500

@app.route('/api/projects/<project_id>/change-detection-upload', methods=['POST'])
@jwt_required()
def run_change_detection_upload(project_id):
    """
    Run change detection from manually uploaded form data.
    """
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404
        
    if 'image1' not in request.files or 'image2' not in request.files:
        return jsonify({'message': 'Please provide both image1 and image2 as files'}), 400
        
    file1 = request.files['image1']
    file2 = request.files['image2']
    
    if file1.filename == '' or file2.filename == '':
        return jsonify({'message': 'Both files must have valid filenames'}), 400
        
    if not allowed_file(file1.filename, 'image') or not allowed_file(file2.filename, 'image'):
         return jsonify({'message': 'Invalid file type. Only images allowed.'}), 400
         
    try:
        project_dir = os.path.join(app.config['UPLOAD_FOLDER'], project_id)
        os.makedirs(project_dir, exist_ok=True)
        
        path1 = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], f"cd_before_{uuid.uuid4()}.jpg")
        path2 = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], f"cd_after_{uuid.uuid4()}.jpg")
        
        file1.save(path1)
        file2.save(path2)
        
        result = change_detector.detect_changes(path1, path2)
        
        # Keep images in processed folder for UI comparison
        result['before_image_path'] = os.path.basename(path1)
        result['after_image_path'] = os.path.basename(path2)
        
        if result['success']:
            change_result = DetectionResult(
                project_id=project.id,
                result_type='change_detection',
                confidence_score=result['change_score'],
                detection_data=result,
                processed_image_path=result['change_map_path']
            )
            db.session.add(change_result)
            db.session.commit()
            
            return jsonify({
                'message': 'Change detection complete', 
                'result': result,
                'result_id': change_result.id
            })
        else:
            # Return validation errors with 400, other errors with 500
            status_code = 400 if result.get('validation_failed') else 500
            return jsonify({
                'message': result.get('error', 'Change detection failed'),
                'validation_failed': result.get('validation_failed', False)
            }), status_code
    except Exception as e:
        return jsonify({'message': f'Change detection error: {str(e)}'}), 500


@app.route('/api/projects/<project_id>/kml/<file_id>/view', methods=['GET'])
@jwt_required()
def view_kml(project_id, file_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    kml_file = ProjectFile.query.filter_by(id=file_id, project_id=project_id, file_type='kml').first()
    if not kml_file:
        return jsonify({'message': 'KML file not found'}), 404

    kml_path = os.path.join(app.config['UPLOAD_FOLDER'], project_id, kml_file.filename)
    if not os.path.exists(kml_path):
        return jsonify({'message': 'KML file missing on server'}), 404

def is_point_in_polygon(x, y, polygon):
    """
    Ray-casting algorithm to check if a point is inside a polygon.
    polygon: List of (x, y) tuples
    """
    n = len(polygon)
    inside = False
    if n < 3: return False
    # Task 1: Fix "too many values to unpack" (coordinates are [lon, lat, alt])
    p1x, p1y = polygon[0][0], polygon[0][1]
    for i in range(n + 1):
        p2x, p2y = polygon[i % n][0], polygon[i % n][1]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xints = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xints:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside

@app.route('/api/projects/<project_id>/kml/<file_id>/predict', methods=['POST'])
@jwt_required()
def predict_from_kml(project_id, file_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    kml_file = ProjectFile.query.filter_by(id=file_id, project_id=project_id).first()
    if not kml_file:
        return jsonify({'message': 'KML file not found in project'}), 404

    kml_path = os.path.join(app.config['UPLOAD_FOLDER'], project_id, kml_file.filename)
    if not os.path.exists(kml_path):
        return jsonify({'message': f'KML file missing on server: {kml_file.filename}'}), 404

    try:
        # Parse KML content
        kml_data = parse_kml_content(kml_path)
        if 'error' in kml_data:
            return jsonify({'message': f'KML parsing failed: {kml_data["error"]}'}), 400

        # Calculate center point from placemarks
        placemarks = kml_data.get('placemarks', [])
        if not placemarks:
            return jsonify({'message': 'KML contains no placemarks to analyze. Ensure your KML file has <Placemark> elements with <coordinates>.'}), 400
            
        # Collect all coordinates
        all_coords = []
        for p in placemarks:
            coords = p.get('coordinates', [])
            if coords:
                if isinstance(coords[0], (list, tuple)):
                    all_coords.extend(coords)
                else:
                    all_coords.append(coords)
        
        if not all_coords:
            return jsonify({'message': 'No valid coordinates found in KML placemarks. Ensure boundaries have <coordinates> tags.'}), 400

        # Validate coordinate ranges
        for coord in all_coords:
            lon, lat = coord[0], coord[1]
            if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                return jsonify({'message': f'Invalid coordinates in KML: lon={lon}, lat={lat}. Must be within valid geographic ranges.'}), 400
             
        avg_lat = sum(c[1] for c in all_coords) / len(all_coords)
        avg_lon = sum(c[0] for c in all_coords) / len(all_coords)

        # Calculate boundary area (sq meters) from coordinates
        boundary_area_sqm = 0
        try:
            if len(all_coords) >= 3:
                from math import radians, cos
                # Approximate area using Shoelace formula with lat/lon to meters conversion
                n = len(all_coords)
                area = 0
                for i in range(n):
                    j = (i + 1) % n
                    xi = all_coords[i][0] * 111320 * cos(radians(avg_lat))
                    yi = all_coords[i][1] * 110540
                    xj = all_coords[j][0] * 111320 * cos(radians(avg_lat))
                    yj = all_coords[j][1] * 110540
                    area += xi * yj - xj * yi
                boundary_area_sqm = abs(area) / 2
        except Exception as area_err:
            print(f"Area calculation error: {area_err}")
        
        # Fetch satellite snapshot from Esri World Imagery
        import requests
        snapshot_filename = f"kml_snap_{uuid.uuid4()}.jpg"
        snapshot_path = os.path.join(app.config['UPLOAD_FOLDER'], snapshot_filename)
        
        bbox_padding = 0.005
        min_lon = min(c[0] for c in all_coords) - (bbox_padding / 2)
        max_lon = max(c[0] for c in all_coords) + (bbox_padding / 2)
        min_lat = min(c[1] for c in all_coords) - (bbox_padding / 2)
        max_lat = max(c[1] for c in all_coords) + (bbox_padding / 2)
        
        static_url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox={min_lon},{min_lat},{max_lon},{max_lat}&bboxSR=4326&imageSR=4326&size=800,600&f=image"
        print(f"Fetching satellite snapshot for AI analysis: {static_url}")
        
        snapshot_fetched = False
        try:
            response = requests.get(static_url, timeout=15)
            if response.status_code == 200 and len(response.content) > 1000:
                with open(snapshot_path, 'wb') as f:
                    f.write(response.content)
                snapshot_fetched = True
            else:
                print(f"Static map fetch returned status {response.status_code}, content length {len(response.content)}")
        except requests.RequestException as req_err:
            print(f"Static map fetch failed: {req_err}")

        if not snapshot_fetched:
            # Fallback to project image
            project_files = ProjectFile.query.filter_by(project_id=project_id, file_type='image').all()
            if project_files:
                snapshot_path = project_files[0].file_path
                print(f"Using project image as fallback: {snapshot_path}")
            elif app.config.get('TESTING'):
                from PIL import Image as PILImage
                dummy_img = PILImage.new('RGB', (800, 600), color='green')
                dummy_img.save(snapshot_path)
            else:
                return jsonify({'message': 'Satellite image fetching failed. The provided mapping service is unavailable. Please ensure internet connectivity or upload a project image instead.'}), 400

        # Run Roboflow AI segmentation on the snapshot
        print(f"Running Roboflow segmentation on KML area snapshot...")
        from roboflow_segmentation import segment_image as roboflow_segment
        seg_result = roboflow_segment(snapshot_path)
        
        # Standardize detections with Spatial Clipping
        standardized_constructions = []
        filtered_preds = []
        classes_found = set()
        data_part = seg_result[0] if isinstance(seg_result, list) else seg_result
        preds = data_part.get('predictions', {}).get('predictions', []) if isinstance(data_part.get('predictions'), dict) else data_part.get('predictions', [])
        
        # Snapshot bounds for interpolation
        # static_url size=800,600
        snapshot_width = 800
        snapshot_height = 600
        
        for i, pred in enumerate(preds):
            # 1. Map Pixel Center to Geo-Coordinates
            pixel_x = pred.get('x', 0)
            pixel_y = pred.get('y', 0)
            
            # Linear Interpolation
            pred_lon = min_lon + (pixel_x / snapshot_width) * (max_lon - min_lon)
            pred_lat = max_lat - (pixel_y / snapshot_height) * (max_lat - min_lat)
            
            # Task 1: Normalize Longitude to -180 to 180 (Fix for wrap-around like -282)
            pred_lon = (pred_lon + 180) % 360 - 180
            
            # 2. Check if inside any KML polygon
            is_inside = is_point_in_polygon(pred_lon, pred_lat, all_coords)
            
            if not is_inside:
                continue # CLIP: Discard detection outside KML boundary
            
            # Task 1: Fix double-append bug - only append the rich dictionary
            filtered_preds.append({
                'class': pred.get('class', 'structure'),
                'confidence': pred.get('confidence', 0),
                'x': pixel_x,
                'y': pixel_y,
                'points': pred.get('points', []),
                'lat': pred_lat,
                'lon': pred_lon,
                'coordinates': f"{pred_lon:.6f},{pred_lat:.6f}" # Precise float format
            })
            classes_found.add(pred.get('class', 'structure'))

        # Use Enhanced Legal Engine for all filtered KML-AI detections
        from legal_compliance import legal_engine
        compliance_results = legal_engine.analyze_construction_compliance(
            placemarks=[], 
            satellite_detections=filtered_preds, 
            gis_service=gis_service
        )
        
        standardized_constructions = []
        for i, analysis in enumerate(compliance_results.get('detailed_analysis', [])):
            standardized_constructions.append({
                'id': f'kml_det_{i}',
                'category': analysis.get('category', 'building'),
                'class': analysis.get('category', 'building'), # Dual key for compatibility
                'confidence': filtered_preds[i]['confidence'],
                'risk_score': analysis.get('risk_score', 0),
                'status': analysis.get('overall_status', 'legal').title(), # Standardize to 'Legal', 'Illegal'
                'legal_status': analysis.get('overall_status', 'legal').upper(), # Backwards compatibility
                'risk_factors': analysis.get('risk_factors', []),
                'lat': filtered_preds[i]['lat'],
                'lon': filtered_preds[i]['lon'],
                'points': filtered_preds[i]['points']
            })

        # Draw segmentation overlay on image (only for filtered results)
        processed_filename = f"kml_processed_{uuid.uuid4()}.jpg"
        processed_filepath = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], processed_filename)
        
        from PIL import Image as PILImage, ImageDraw
        img = PILImage.open(snapshot_path).convert('RGB')
        overlay = PILImage.new('RGBA', img.size, (0,0,0,0))
        draw = ImageDraw.Draw(overlay)
        
        for pred in filtered_preds:
            points = pred.get('points', [])
            if points:
                poly = [(p['x'], p['y']) for p in points]
                if len(poly) >= 3:
                    draw.polygon(poly, fill=(255, 165, 0, 100), outline=(255, 165, 0, 255))
        
        final_img = PILImage.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
        final_img.save(processed_filepath)
        
        category_counts = {}
        total_legal = 0
        total_illegal = 0
        total_inspection = 0
        
        for const in standardized_constructions:
            c = const['class']
            category_counts[c] = category_counts.get(c, 0) + 1
            if const['legal_status'] == 'LEGAL': total_legal += 1
            elif const['legal_status'] == 'ILLEGAL': total_illegal += 1
            else: total_inspection += 1

        prediction_results = {
            'status': 'success',
            'assessment': {
                'total_constructions': len(filtered_preds),
                'legal_constructions': total_legal,
                'illegal_constructions': total_illegal,
                'requires_inspection': total_inspection,
                'confidence_score': data_part.get('confidence', 0.8),
                'risk_level': 'high' if total_illegal > 0 else 'medium',
                'compliance_rate': round((total_legal / len(filtered_preds) * 100), 1) if filtered_preds else 100,
                'category_counts': category_counts
            },
            'analysis_results': standardized_constructions,
            'detections': standardized_constructions,
            'boundary_area_sqm': round(boundary_area_sqm, 1),
            'classes_found': list(classes_found),
            'processed_image_path': processed_filename,
            'placemarks_analyzed': len(placemarks),
            'center': {'lat': avg_lat, 'lon': avg_lon}
        }

        detection_result = DetectionResult(
            project_id=project_id, 
            result_type='kml_prediction',
            confidence_score=prediction_results['assessment']['confidence_score'],
            detection_data=prediction_results,
            processed_image_path=processed_filename
        )
        db.session.add(detection_result)
        db.session.commit()

        return jsonify({'message': 'KML-AI Analysis complete', 'results': prediction_results})

    except Exception as e:
        print(f"[ERROR] KML-AI Analysis error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'message': f'KML analysis failed: {str(e)}'}), 500

@app.route('/api/projects/<project_id>/processed-image/<filename>', methods=['GET'])
def get_processed_image(project_id, filename):
    # This endpoint doesn't require JWT as it's used for image display in the frontend
    directory = app.config['PROCESSED_IMAGES_FOLDER']
    file_path = os.path.join(directory, filename)
    if not os.path.exists(file_path):
        return jsonify({'message': 'Processed image not found'}), 404
    return send_from_directory(directory, filename)

@app.route('/api/projects/<project_id>/generate-report', methods=['POST'])
@jwt_required()
def generate_report(project_id):
    try:
        user_id = get_jwt_identity()
        project = Project.query.filter_by(id=project_id, user_id=user_id).first()
        if not project:
            return jsonify({'message': 'Project not found'}), 404

        detection_results = DetectionResult.query.filter_by(project_id=project_id).order_by(DetectionResult.processed_at.desc()).all()

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        # Title and basic project information
        # Initial Title placement in flow
        current_y = height - 100
        # --- REPORT HEADER ---
        current_y = height - 100
        p.setFont("Helvetica-Bold", 26)
        p.drawString(50, current_y, "Construction Detection Report")
        current_y -= 35
        
        p.setFont("Helvetica-Bold", 16)
        p.setFillColorRGB(0.2, 0.2, 0.2)
        p.drawString(50, current_y, f"Project: {project.name}")
        current_y -= 25
        
        p.setFont("Helvetica", 12)
        p.drawString(50, current_y, f"Location: {project.location_description if project.location_description else 'Not specified'}")
        current_y -= 20
        
        p.drawString(50, current_y, f"Coordinates: [{project.latitude}, {project.longitude}]")
        current_y -= 20
        
        p.drawString(50, current_y, f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}")
        current_y -= 30

        # Add project description if available
        if project.description:
            p.drawString(50, current_y, "Description:")
            current_y -= 20
            description_lines = [project.description[i:i+80] for i in range(0, len(project.description), 80)]
            for i, line in enumerate(description_lines[:3]):
                p.drawString(50, height - 250 - (i * 15), line)

        # Task 3: Logical Compliance Status (Executive Summary)
        def determine_compliance_status(results):
            status_text = "✅ LEGAL/COMPLIANT: No severe anomalies detected."
            status_color = (0, 0.5, 0) # Green
            
            has_environmental_violation = False
            has_high_change_impact = False
            
            for res in results:
                data = res.detection_data or {}
                if res.result_type == 'change_detection':
                    if data.get('change_score', 0) > 40:
                        has_high_change_impact = True
                
                # Check for building/restricted zone overlap
                detections = []
                if res.result_type == 'kml_prediction':
                    detections = data.get('analysis_results', data.get('detections', []))
                elif res.result_type == 'segmentation':
                    raw_dets = data.get('detections', [])
                    if isinstance(raw_dets, list) and len(raw_dets) > 0 and isinstance(raw_dets[0], dict) and 'constructions' in raw_dets[0]:
                        detections = raw_dets[0]['constructions']
                    else: detections = raw_dets if isinstance(raw_dets, list) else []
                
                for det in detections:
                    if det.get('user_verification') == 'rejected': continue
                    cat = (det.get('category', det.get('class', 'building'))).lower()
                    if 'building' in cat or 'structure' in cat:
                        factors = " ".join(det.get('risk_factors', [])).lower()
                        if any(z in factors for z in ['water', 'forest', 'prohibited', 'restricted']):
                            has_environmental_violation = True
            
            if has_environmental_violation:
                status_text = "🚨 ILLEGAL: Construction detected in restricted environmental zone."
                status_color = (0.8, 0, 0) # Red
            elif has_high_change_impact:
                status_text = "⚠️ REQUIRES INSPECTION: High variance detected in target zone."
                status_color = (0.8, 0.4, 0) # Orange
            return status_text, status_color

        # Task 2: "Premium" Header Design
        p.setStrokeColorRGB(0.8, 0.8, 0.8)
        # Logo and Header
        p.setStrokeColorRGB(0.8, 0.8, 0.8)
        p.line(50, height - 70, 550, height - 70)
        p.setFont("Helvetica-Bold", 26)
        p.setFillColorRGB(0.1, 0.3, 0.6)
        p.drawString(50, height - 55, "CONSTRUPREX")
        p.setFont("Helvetica", 9)
        p.setFillColorRGB(0.4, 0.4, 0.4)
        p.drawRightString(550, height - 55, f"AI-POWERED AUDIT REPORT • {datetime.now().strftime('%Y-%m-%d %H:%M')}")

        # (Project details moved into Header flow for sequential consistency)
        current_y -= 45 # Give more space before boxes
        
        # Summary Grid Boxes
        p.setLineWidth(1)
        p.setStrokeColorRGB(0.9, 0.9, 0.9)
        p.setFillColorRGB(0.98, 0.98, 1.0)
        p.rect(50, current_y - 60, 150, 60, stroke=1, fill=1)
        p.rect(225, current_y - 60, 150, 60, stroke=1, fill=1)
        p.rect(400, current_y - 60, 150, 60, stroke=1, fill=1)
        
        p.setFillColorRGB(0.1, 0.1, 0.1)
        p.setFont("Helvetica-Bold", 10)
        p.drawCentredString(125, current_y - 15, "TOTAL ANALYSES")
        p.drawCentredString(300, current_y - 15, "CRITICAL WARNINGS")
        p.drawCentredString(475, current_y - 15, "COMPLIANCE RATE")
        
        # Calculations for Summary
        criticals = sum(1 for res in detection_results if res.detection_data and res.detection_data.get('assessment', {}).get('illegal_constructions', 0) > 0)
        total_consts = sum(res.detection_data.get('assessment', {}).get('total_constructions', 0) for res in detection_results if res.detection_data and 'assessment' in res.detection_data)
        legal_consts = sum(res.detection_data.get('assessment', {}).get('legal_constructions', 0) for res in detection_results if res.detection_data and 'assessment' in res.detection_data)
        comp_rate = f"{round((legal_consts / max(1, total_consts) * 100), 1)}%"

        p.setFont("Helvetica-Bold", 20)
        p.drawCentredString(125, current_y - 45, str(len(detection_results)))
        p.setFillColorRGB(0.8, 0, 0)
        p.drawCentredString(300, current_y - 45, str(criticals))
        p.setFillColorRGB(0, 0.5, 0)
        p.drawCentredString(475, current_y - 45, comp_rate)
        
        current_y -= 95 # Advance past the grid boxes
        p.setFillColorRGB(0, 0, 0)

        # Inject Compliance Status Box (Fixed Overlap)
        compliance_text, compliance_color = determine_compliance_status(detection_results)
        p.setLineWidth(1.5)
        p.setStrokeColorRGB(*compliance_color)
        p.rect(45, current_y - 40, 500, 40, stroke=1, fill=0)
        p.setFont("Helvetica-Bold", 11)
        p.setFillColorRGB(*compliance_color)
        p.drawCentredString(300, current_y - 25, f"OVERALL AUDIT STATUS: {compliance_text.upper()}")
        p.setFillColorRGB(0, 0, 0)
        p.setStrokeColorRGB(0, 0, 0)
        p.setLineWidth(1)
        
        current_y -= 65 # Advance past the status box

        # Add detection rules section
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, current_y, "Detection Rules and Criteria")
        current_y -= 25
        p.setFont("Helvetica", 10)
        rules_text = [
            "1. Zoning compliance: Checks if construction meets local zoning regulations.",
            "2. Permit validity: Verifies if necessary permits are present and valid.",
            "3. Boundary compliance: Ensures construction respects property boundaries.",
            "4. Environmental impact: Assesses potential environmental concerns.",
            "5. Confidence threshold: Flagged potential false positives.",
            "6. Unique numbering: Uniquely numbered across the report."
        ]
        for line in rules_text:
            if current_y < 100:
                p.showPage()
                current_y = height - 100
            p.drawString(60, current_y, line)
            current_y -= 15

        current_y -= 20

        if detection_results:
            p.setFont("Helvetica-Bold", 14)
            p.drawString(50, current_y, "AI Detection Results")
            current_y -= 30

            for idx, result in enumerate(detection_results):
                if current_y < 150:
                    p.showPage()
                    current_y = height - 100

                p.setFont("Helvetica-Bold", 12)
                result_title = f"Detection #{idx+1} - {result.result_type.replace('_', ' ').title()}"
                p.drawString(50, current_y, result_title)
                current_y -= 20

                p.setFont("Helvetica", 10)
                p.drawString(50, current_y, f"Processed at: {result.processed_at.strftime('%Y-%m-%d %H:%M:%S')}")
                current_y -= 15

                # Add image if available
                if result.processed_image_path:
                    image_paths = result.processed_image_path.split(',')
                    for img_file in image_paths:
                        img_path = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], img_file).replace('\\', '/')
                        if os.path.exists(img_path):
                            try:
                                if current_y < 180:
                                    p.showPage()
                                    current_y = height - 100
                                p.drawImage(img_path, 50, current_y - 140, width=200, height=140)
                                current_y -= 150
                            except Exception as e:
                                print(f"Error adding image to PDF: {str(e)}")
                                current_y -= 20

                # Add detection details with enhanced Risk Analysis
                if result.result_type == 'change_detection':
                    if current_y < 350:
                        p.showPage()
                        current_y = height - 100
                    p.setFont("Helvetica-Bold", 14)
                    p.drawString(50, current_y, "🔄 Change Analysis Comparison")
                    current_y -= 25
                    
                    # Metrics
                    score = result.detection_data.get('change_score', 0)
                    cnt = result.detection_data.get('change_count', 0)
                    area = result.detection_data.get('change_area_sqm', 0)
                    
                    p.setFont("Helvetica-Bold", 10)
                    p.drawString(60, current_y, f"Impact Score: {score}%")
                    p.drawString(200, current_y, f"Detections: {cnt}")
                    p.drawString(320, current_y, f"Changed Area: {area} sq.m")
                    current_y -= 30
                    
                    # Before/After Images
                    before_path = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], result.detection_data.get('before_image_path', '')).replace('\\', '/')
                    after_path = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], result.detection_data.get('change_map_path', '')).replace('\\', '/')
                    
                    if os.path.exists(before_path) and os.path.exists(after_path):
                        p.drawImage(before_path, 50, current_y - 120, width=180, height=120)
                        p.drawImage(after_path, 250, current_y - 120, width=180, height=120)
                        p.setFont("Helvetica-Oblique", 8)
                        p.drawString(90, current_y - 130, "(Before Snapshot)")
                        p.drawString(290, current_y - 130, "(After with AI Masks)")
                        current_y -= 150
                    
                    p.setFont("Helvetica", 10)
                    p.drawString(50, current_y, "Summary: This analysis identifies significant spatial shifts between two temporal satellite snapshots.")
                    current_y -= 25
                elif result.result_type == 'kml_prediction':
                    if current_y < 400:
                        p.showPage()
                        current_y = height - 100
                    
                    p.setFont("Helvetica-Bold", 14)
                    p.drawString(50, current_y, "🚔 Environmental & Legal Compliance Analysis (KML Area)")
                    current_y -= 25
                    
                    p.setFont("Helvetica-Bold", 10)
                    p.drawString(50, current_y, "■ Structured Compliance Metadata:")
                    current_y -= 15
                    
                    # Add simple table headers
                    p.setFont("Helvetica-Bold", 8)
                    p.drawString(60, current_y, "ID")
                    p.drawString(100, current_y, "Category")
                    p.drawString(180, current_y, "Coordinates")
                    p.drawString(300, current_y, "Status")
                    p.drawString(380, current_y, "Confidence")
                    current_y -= 10
                    p.setLineWidth(0.5)
                    p.line(55, current_y + 8, 550, current_y + 8)

                    p.setFont("Helvetica", 8)
                    raw_detections = result.detection_data.get('analysis_results', result.detection_data.get('detections', []))
                    detections = [d for d in raw_detections if d.get('user_verification') != 'rejected']
                    
                    for i, det in enumerate(detections[:15]): # Limit to first 15 for PDF brevity
                        if current_y < 120:
                            p.showPage()
                            current_y = height - 100
                            # Redraw headers on new page
                            p.setFont("Helvetica-Bold", 8)
                            p.drawString(50, current_y, "Category")
                            p.drawString(150, current_y, "Coordinates")
                            p.drawString(250, current_y, "Risk Status")
                            p.drawString(340, current_y, "Primary Risk Factor")
                            current_y -= 10
                            p.line(50, current_y + 8, 550, current_y + 8)

                        # Row data
                        p.setFont("Helvetica", 8)
                        p.drawString(50, current_y, (det.get('category') or det.get('class') or 'Structure').capitalize())
                        p.drawString(150, current_y, f"{det.get('lat', 0):.5f}, {det.get('lon', 0):.5f}")
                        
                        # Status with color
                        status = (det.get('status') or det.get('legal_status') or 'Unknown').title()
                        p.setFont("Helvetica-Bold", 8)
                        if 'Illegal' in status: p.setFillColorRGB(0.8, 0, 0)
                        elif 'Legal' in status: p.setFillColorRGB(0, 0.5, 0)
                        else: p.setFillColorRGB(0.8, 0.4, 0)
                        p.drawString(250, current_y, status)
                        p.setFillColorRGB(0, 0, 0)
                        
                        # Risk factors
                        p.setFont("Helvetica", 7)
                        factors = det.get('risk_factors', ['No major risks'])
                        reason = factors[0][:45] + ("..." if len(factors[0]) > 45 else "")
                        p.drawString(340, current_y, reason)
                        
                        current_y -= 15
                    
                    if len(detections) > 15:
                        p.setFont("Helvetica-Oblique", 7)
                        p.drawString(50, current_y, f"... and {len(detections) - 15} more detections. See Digital Dashboard for full interactive list.")
                        current_y -= 20

                    current_y -= 30

                elif result.result_type == 'segmentation':
                    # Enhanced Segmentation Rendering with Data Parity
                    if current_y < 350:
                        p.showPage()
                        current_y = height - 100
                    
                    p.setFont("Helvetica-Bold", 14)
                    p.drawString(50, current_y, "🏘️ Semantic Land-Use & Structural Breakdown")
                    current_y -= 25
                    
                    # Data Extraction (Fixed mapping for Unified AI Pipeline)
                    raw_data = result.detection_data or {}
                    constructions = []
                    
                    if 'analysis_results' in raw_data:
                        constructions = [d for d in raw_data['analysis_results'] if d.get('user_verification') != 'rejected']
                    elif 'detections' in raw_data:
                        constructions = [d for d in raw_data['detections'] if d.get('user_verification') != 'rejected']
                    elif 'predictions' in raw_data:
                        constructions = [d for d in raw_data['predictions']]
                    
                    if constructions:
                        # Table Headers
                        p.setFont("Helvetica-Bold", 9)
                        p.drawString(50, current_y, "Category")
                        p.drawString(150, current_y, "Coordinates / Zone")
                        p.drawString(280, current_y, "Avg. Conf")
                        p.drawString(380, current_y, "Risk Status")
                        current_y -= 8
                        p.line(50, current_y, 550, current_y)
                        current_y -= 15
                        
                        class_counts = {}
                        for i, det in enumerate(constructions[:12]):
                            current_y -= 5
                            if current_y < 100:
                                p.showPage()
                                current_y = height - 100
                                
                            p.setFont("Helvetica", 8)
                            cat = (det.get('class') or det.get('category') or 'Structure').capitalize()
                            p.drawString(50, current_y, cat)
                            
                            # Coordinates mapping or placeholder if missing
                            lat = det.get('lat', 0) if det.get('lat') else (result.project.latitude if result.project else 0)
                            lon = det.get('lon', 0) if det.get('lon') else (result.project.longitude if result.project else 0)
                            p.drawString(150, current_y, f"{lat:.5f}, {lon:.5f}")
                            
                            conf = det.get('confidence', 0) * 100
                            p.drawString(280, current_y, f"{conf:.1f}%")
                            
                            # Status mapping
                            status = (det.get('status') or det.get('legal_status') or 'REQUIRES INSPECTION').title()
                            p.setFont("Helvetica-Bold", 8)
                            if 'Illegal' in status: p.setFillColorRGB(0.8, 0, 0)
                            elif 'Legal' in status: p.setFillColorRGB(0, 0.5, 0)
                            else: p.setFillColorRGB(0.8, 0.4, 0)
                            p.drawString(380, current_y, status)
                            p.setFillColorRGB(0, 0, 0)
                            
                            current_y -= 12
                        
                        current_y -= 15
                    else:
                        p.setFont("Helvetica-Oblique", 10)
                        p.drawString(70, current_y, "Analysis clarifies site-wide land usage; no specific structural footprints flagged.")
                        current_y -= 25
                    
                    current_y -= 20

                elif result.result_type == 'change_detection':
                    # New: Structured Temporal Variance Summary
                    if current_y < 350:
                        p.showPage()
                        current_y = height - 100
                        
                    p.setFont("Helvetica-Bold", 14)
                    p.drawString(50, current_y, "🔄 Temporal Variance & Change Analysis")
                    current_y -= 25
                    
                    raw_data = result.detection_data or {}
                    impact = raw_data.get('change_score', 0)
                    
                    # Summary Table for CD
                    p.rect(50, current_y - 80, 500, 80, stroke=1, fill=0)
                    p.setFont("Helvetica-Bold", 10)
                    p.drawString(60, current_y - 20, f"Calculated Variance Score: {impact:.1f}%")
                    p.drawString(60, current_y - 40, f"Detected Anomaly Zones: {len(raw_data.get('detections', []))}")
                    p.drawString(60, current_y - 60, f"Changed Surface Area (Est): {raw_data.get('changed_area', '0')} sq.m")
                    
                    current_y -= 100
                    
                    p.setFont("Helvetica", 9)
                    p.drawString(60, current_y, "Description: This analysis highlights structural differences between two temporal snapshots.")
                    current_y -= 30
                
                elif result.detection_data and 'detections' in result.detection_data:
                    pass
        # Add footer
        p.setFont("Helvetica", 8)
        p.drawString(50, 30, "This report was automatically generated by ConstruPrex Decision Support System.")
        p.drawString(50, 20, f"Report ID: {str(uuid.uuid4())[:8]}")
        p.drawString(width-200, 20, f"Generated: {datetime.utcnow().strftime('%Y-%m-%d')}")

        p.save()
        buffer.seek(0)

        return send_file(buffer, mimetype='application/pdf', as_attachment=True,
                         download_name=f"decision_report_{project.name}.pdf")
    except Exception as e:
        print(f"Error generating report: {str(e)}")
        return jsonify({'message': f'Error generating report: {str(e)}'}), 500

@app.route('/api/projects/<project_id>/bhuvan-land-use', methods=['POST'])
@jwt_required()
def get_bhuvan_land_use(project_id):
    """
    Fetch Land Use classification from commercial/government service (Bhuvan Stub).
    Payload: { "lat": 12.9716, "lon": 77.5946 }
    """
    data = request.get_json()
    lat = data.get('lat')
    lon = data.get('lon')
    
    if lat is None or lon is None:
        return jsonify({'message': 'Latitude and Longitude required'}), 400
        
    try:
        # Call the Bhuvan Service (Stub)
        result = bhuvan_service.fetch_land_use_data(lat, lon)
        return jsonify(result)
    except Exception as e:
        return jsonify({'message': f'Bhuvan Service error: {str(e)}'}), 500

@app.route('/api/projects/<project_id>/export-zip', methods=['GET'])
@jwt_required()
def export_project_zip(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    try:
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Add project files
            project_dir = os.path.join(app.config['UPLOAD_FOLDER'], project_id)
            if os.path.exists(project_dir):
                for root, dirs, files in os.walk(project_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, project_dir)
                        zip_file.write(file_path, arcname)

            # Add processed images
            detection_results = DetectionResult.query.filter_by(project_id=project_id).all()
            processed_images = set()
            for result in detection_results:
                if result.processed_image_path:
                    images = result.processed_image_path.split(',')
                    processed_images.update(images)

            for img_filename in processed_images:
                img_path = os.path.join(app.config['PROCESSED_IMAGES_FOLDER'], img_filename)
                if os.path.exists(img_path):
                    zip_file.write(img_path, f"processed_images/{img_filename}")

            # Add metadata.json
            metadata = {
                'project': {
                    'id': project.id,
                    'name': project.name,
                    'description': project.description,
                    'latitude': project.latitude,
                    'longitude': project.longitude,
                    'location_description': project.location_description,
                    'created_at': project.created_at.isoformat(),
                    'updated_at': project.updated_at.isoformat()
                },
                'files': [{
                    'id': f.id,
                    'filename': f.original_filename,
                    'file_type': f.file_type,
                    'file_size': f.file_size,
                    'upload_date': f.upload_date.isoformat()
                } for f in project.files],
                'results': [{
                    'id': r.id,
                    'result_type': r.result_type,
                    'confidence_score': r.confidence_score,
                    'processed_at': r.processed_at.isoformat(),
                    'detection_data': r.detection_data
                } for r in detection_results]
            }

            zip_file.writestr('metadata.json', json.dumps(metadata, indent=2))

        buffer.seek(0)
        return send_file(buffer, mimetype='application/zip', as_attachment=True,
                         download_name=f"{project.name}_export.zip")

    except Exception as e:
        return jsonify({'message': f'Error creating ZIP export: {str(e)}'}), 500




            
@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({'message': 'Username and password are required'}), 400

        user = User.query.filter_by(username=data['username']).first()
        if not user or not check_password_hash(user.password_hash, data['password']):
            return jsonify({'message': 'Invalid username or password'}), 401

        access_token = create_access_token(identity=str(user.id))
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        })
    except Exception as e:
        return jsonify({'message': f'Login failed: {str(e)}'}), 500
            
@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'message': 'No data provided'}), 400

        # Validate required fields
        if 'username' not in data or 'email' not in data or 'password' not in data:
            return jsonify({'message': 'Username, email, and password are required'}), 422

        # Check if user already exists
        existing_user = User.query.filter_by(username=data['username']).first()
        if existing_user:
            return jsonify({'message': 'Username already exists'}), 409

        existing_email = User.query.filter_by(email=data['email']).first()
        if existing_email:
            return jsonify({'message': 'Email already exists'}), 409

        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            password_hash=generate_password_hash(data['password'])
        )
        db.session.add(user)
        db.session.commit()

        # Generate access token for new user
        access_token = create_access_token(identity=str(user.id))
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Registration failed: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

# --- Bhuvan WMS Proxy ---
@app.route('/api/proxy/bhuvan', methods=['GET'])
def proxy_bhuvan_tile():
    """
    Proxy Bhuvan WMS tiles to avoid CORS and hide upstream URLs.
    Query Params: bbox, width, height, layer
    """
    bbox = request.args.get('bbox')
    width = request.args.get('width', 256)
    height = request.args.get('height', 256)
    layer = request.args.get('layer', 'lulc:HR_LULC50K_1112') # Example layer
    
    if not bbox:
        return "bbox required", 400
        
    content, content_type = bhuvan_service.fetch_tile(bbox, width, height, layer)
    
    if content:
        return (content, 200, {'Content-Type': content_type or 'image/png'})
    else:
        return "Tile fetch failed", 502
# ------------------------

# --- Inference Endpoints ---
@app.route('/api/admin/reload-model', methods=['POST'])
@jwt_required()
def reload_model_endpoint():
    """Trigger model reload after training"""
    load_inference_model()
    return jsonify({'message': 'Model reload triggered', 'loaded': CURRENT_MODEL is not None})

@app.route('/api/projects/<project_id>/images/<file_id>/detect', methods=['POST'])
@jwt_required()
def run_backend_inference(project_id, file_id):
    """Run actual YOLO inference on an image"""
    if CURRENT_MODEL is None:
        return jsonify({'message': 'No trained model available. Train a model first.'}), 503
        
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project: return jsonify({'message': 'Project not found'}), 404
    
    file_record = ProjectFile.query.filter_by(id=file_id, project_id=project_id).first()
    if not file_record: return jsonify({'message': 'File not found'}), 404
    
    try:
        # Run Inference
        results = CURRENT_MODEL(file_record.file_path)
        
        # Parse Results
        predictions = []
        for r in results:
            for box in r.boxes:
                # box.xywh, box.conf, box.cls
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                x, y, w, h = box.xywh[0].tolist()
                
                predictions.append({
                    'class': CURRENT_MODEL.names[cls_id],
                    'confidence': conf,
                    'width': w, 'height': h, 'x': x, 'y': y
                })
        
        return jsonify({
            'message': 'Inference complete',
            'predictions': predictions,
            'model_used': 'production_model.pt'
        })
        
    except Exception as e:
        return jsonify({'message': f'Inference failed: {str(e)}'}), 500
# ---------------------------

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create a test user if it doesn't exist
        test_user = User.query.filter_by(username='arjun').first()
        if test_user:
            # Update existing test user's password
            test_user.password_hash = generate_password_hash('Unknown@6')
            db.session.commit()
            print('Test user updated: arjun / Unknown@6')
        else:
            # Create new test user
            test_user = User(
                username='arjun',
                email='arjun@example.com',
                password_hash=generate_password_hash('Unknown@6')
            )
            db.session.add(test_user)
            db.session.commit()
            print('Test user created: arjun / Unknown@6')

        # Always start the server
        app.run(debug=True, host='0.0.0.0', port=5000)

