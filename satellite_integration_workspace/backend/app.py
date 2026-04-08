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

app = Flask(__name__)
app.config['SECRET_KEY'] = 'construction-detector-secret-key-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///construction_detector.db'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
# Get the directory where app.py is located
app_dir = os.path.dirname(os.path.abspath(__file__))

app.config['UPLOAD_FOLDER'] = os.path.join(app_dir, 'uploads')
app.config['RESULTS_FOLDER'] = os.path.join(app_dir, 'results')
app.config['PROCESSED_IMAGES_FOLDER'] = os.path.abspath(os.path.join(app_dir, 'processed_images'))
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024
app.config['OPENAI_API_KEY'] = os.getenv('OPENAI_API_KEY', '')

db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app, origins=["http://localhost:3000", "http://localhost:3001"], supports_credentials=True)

# Initialize OpenAI components (commented out)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULTS_FOLDER'], exist_ok=True)
os.makedirs(app.config['PROCESSED_IMAGES_FOLDER'], exist_ok=True)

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
        tree = ET.parse(kml_path)
        root = tree.getroot()

        # Extract namespace
        ns = {'kml': 'http://www.opengis.net/kml/2.2'}

        # Extract placemarks
        placemarks = []
        for placemark in root.findall('.//kml:Placemark', ns):
            name = placemark.find('kml:name', ns)
            description = placemark.find('kml:description', ns)
            coordinates = placemark.find('.//kml:coordinates', ns)

            placemark_data = {
                'name': name.text if name is not None else 'Unnamed',
                'description': description.text if description is not None else '',
                'coordinates': coordinates.text.strip() if coordinates is not None else '',
                'geometry_type': 'Point' if placemark.find('.//kml:Point', ns) is not None else
                               'Polygon' if placemark.find('.//kml:Polygon', ns) is not None else 'Unknown'
            }
            placemarks.append(placemark_data)

        return {
            'total_placemarks': len(placemarks),
            'placemarks': placemarks,
            'content': ET.tostring(root, encoding='unicode')
        }
    except Exception as e:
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
        return legal_engine.analyze_construction_compliance(placemarks, project_location)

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
            'files': [{'id': f.id, 'filename': f.original_filename, 'file_type': f.file_type,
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

@app.route('/api/projects/<project_id>/process-images', methods=['POST'])
@jwt_required()
def process_images(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    # Get the Roboflow data from the request
    data = request.get_json()
    if not data or 'predictions' not in data:
        return jsonify({'message': 'No Roboflow data provided'}), 400

    # Extract the predictions from the Roboflow response
    roboflow_predictions = data.get('predictions', [])

    # Create results structure
    results = {
        'total_images': 1,  # Since we're processing one image at a time from Roboflow
        'detections': [{
            'file_id': 'roboflow_upload',  # We don't have a file ID since it's uploaded directly to Roboflow
            'filename': data.get('filename', 'uploaded_image'),
            'constructions': [{
                'id': f'det_{i}',
                'bbox': [pred.get('x'), pred.get('y'), pred.get('width'), pred.get('height')],
                'confidence': pred.get('confidence', 0),
                'legal_status': 'potentially_illegal',
                'class': pred.get('class', 'unknown')
            } for i, pred in enumerate(roboflow_predictions)],
            'construction_count': len(roboflow_predictions)
        }],
        'confidence_score': sum([pred.get('confidence', 0) for pred in roboflow_predictions]) / len(roboflow_predictions) if roboflow_predictions else 0,
        'summary': {
            'total_constructions_detected': len(roboflow_predictions),
            'potential_illegal_constructions': len(roboflow_predictions) // 2,
                   'change_detection_areas': 0}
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
                    font = ImageFont.truetype("arial.ttf", 15) # You might need to provide a path to a font file
                except IOError:
                    font = ImageFont.load_default()

                for pred in roboflow_predictions:
                    x, y, width, height = pred['x'], pred['y'], pred['width'], pred['height']
                    x1, y1 = x - width / 2, y - height / 2
                    x2, y2 = x + width / 2, y + height / 2
                    draw.rectangle([x1, y1, x2, y2], outline="red", width=2)
                    draw.text((x1, y1 - 10), f"{pred['class']} ({pred['confidence']:.2f})", fill="red", font=font)

                image.save(processed_filepath)
                print(f"Saved processed image from Roboflow: {processed_filepath}")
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

    # Mock KML data
    return jsonify({
        'filename': kml_file.original_filename,
        'structure': {'placemarks': 5, 'folders': 1},
        'statistics': {'total_placemarks': 5, 'polygons': 3, 'points': 2},
        'elements': [{'name': 'Building A', 'type': 'Polygon', 'description': 'Residential'}]
    })

@app.route('/api/projects/<project_id>/kml/<file_id>/predict', methods=['POST'])
@jwt_required()
def predict_from_kml(project_id, file_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404

    kml_file = ProjectFile.query.filter_by(id=file_id, project_id=project_id).first()
    if not kml_file:
        return jsonify({'message': 'KML file not found'}), 404

    kml_path = os.path.join(app.config['UPLOAD_FOLDER'], project_id, kml_file.filename)
    if not os.path.exists(kml_path):
        return jsonify({'message': 'KML file missing on server'}), 404

    # Parse KML content
    kml_data = parse_kml_content(kml_path)

    # Use real AI analysis with OpenAI API
    try:
        analysis_result = analyze_kml_compliance(kml_data)

        if 'error' in analysis_result:

            mock_assessment = {
                'total_constructions': kml_data.get('total_placemarks', 0),
                'legal_constructions': max(1, kml_data.get('total_placemarks', 0) // 2),
                'illegal_constructions': kml_data.get('total_placemarks', 0) // 2,
                'requires_inspection': 1,
                'confidence_score': 0.85,
                'risk_level': 'medium',
                'compliance_rate': 60.0,
                'summary': f'AI analysis failed, using fallback: {analysis_result["error"]}'
            }
            prediction_results = {
                'assessment': mock_assessment,
                'message': f'AI analysis failed: {analysis_result["error"]}',
                'placemarks_analyzed': kml_data.get('total_placemarks', 0)
            }
        else:
            prediction_results = {
                'assessment': analysis_result['assessment'],
                'analysis_results': analysis_result['analysis_results'],
                'message': 'Real AI analysis completed successfully',
                'placemarks_analyzed': kml_data.get('total_placemarks', 0)
            }
    except Exception as e:
        # Fallback to mock response if any error occurs
        mock_assessment = {
            'total_constructions': kml_data.get('total_placemarks', 0),
            'legal_constructions': max(1, kml_data.get('total_placemarks', 0) // 2),
            'illegal_constructions': kml_data.get('total_placemarks', 0) // 2,
            'requires_inspection': 1,
            'confidence_score': 0.85,
            'risk_level': 'medium',
            'compliance_rate': 60.0,
            'summary': f'AI analysis error, using fallback: {str(e)}'
        }
        prediction_results = {
            'assessment': mock_assessment,
            'message': f'AI analysis error: {str(e)}',
            'placemarks_analyzed': kml_data.get('total_placemarks', 0)
        }

    detection_result = DetectionResult(
        project_id=project_id, result_type='kml_prediction',
        confidence_score=prediction_results['assessment'].get('confidence_score'), detection_data=prediction_results
    )
    db.session.add(detection_result)
    db.session.commit()

    return jsonify({'message': 'KML analysis completed', 'results': prediction_results})

@app.route('/api/projects/<project_id>/processed-image/<filename>', methods=['GET'])
def get_processed_image(project_id, filename):
    # This endpoint doesn't require JWT as it's used for image display in the frontend
    processed_image_path = os.path.join(os.getcwd(), app.config['PROCESSED_IMAGES_FOLDER'], filename)
    if os.path.exists(processed_image_path):
        return send_file(processed_image_path)
    else:
        return jsonify({'message': 'Processed image not found'}), 404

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
        p.setFont("Helvetica-Bold", 24)
        p.drawString(50, height - 100, "Construction Detection Report")
        p.setFont("Helvetica", 14)
        p.drawString(50, height - 140, f"Project: {project.name}")
        p.drawString(50, height - 160, f"Location: {project.location_description if project.location_description else 'Not specified'}")
        p.drawString(50, height - 180, f"Coordinates: [{project.latitude}, {project.longitude}]")
        p.drawString(50, height - 200, f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}")

        # Add project description if available
        if project.description:
            p.drawString(50, height - 230, "Description:")
            description_lines = [project.description[i:i+80] for i in range(0, len(project.description), 80)]
            for i, line in enumerate(description_lines[:3]):
                p.drawString(50, height - 250 - (i * 15), line)

        current_y = height - 310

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
            "5. Confidence threshold: Constructions with confidence < 50% flagged as potential false positives.",
            "6. Unique numbering: Each construction is uniquely numbered across the report."
        ]
        for line in rules_text:
            if current_y < 100:
                p.showPage()
                current_y = height - 100
            p.drawString(60, current_y, line)
            current_y -= 15

        current_y -= 20

        # Initialize global construction counter
        construction_counter = 1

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

                # Add detection details with enhanced legal/illegal classification and unique numbering
                if result.detection_data and 'detections' in result.detection_data:
                    for detection_idx, detection in enumerate(result.detection_data['detections']):
                        if current_y < 200:
                            p.showPage()
                            current_y = height - 100

                        p.setFont("Helvetica-Bold", 11)
                        p.drawString(50, current_y, f"Image {detection_idx+1} - {detection.get('filename', 'Unknown')}:")
                        current_y -= 20

                        legal_count = 0
                        illegal_count = 0
                        false_positive_count = 0

                        for construction in detection['constructions']:
                            if current_y < 100:
                                p.showPage()
                                current_y = height - 100
    
                            p.setFont("Helvetica", 9)
                            class_name = construction.get('class', 'unknown')
                            confidence = construction.get('confidence', 0) * 100
                            label = construction.get('label', f"{class_name} {construction_counter}")
                            legal_status = construction.get('legal_status', 'REQUIRES_INSPECTION').lower()

                            # Enhanced classification logic
                            if confidence < 50 or class_name not in ['building', 'house', 'structure']:
                                status_display = "FALSE POSITIVE"
                                false_positive_count += 1
                            elif confidence >= 80:
                                status_display = "LEGAL"
                                legal_count += 1
                            elif confidence >= 60:
                                status_display = "REQUIRES_INSPECTION"
                                legal_count += 1  # Count as legal until proven otherwise
                            else:
                                status_display = "POTENTIALLY_ILLEGAL"
                                illegal_count += 1

                            # Draw construction info with unique numbering
                            p.drawString(70, current_y, f"{construction_counter}. {label.upper()} ({class_name.upper()}) - {confidence:.1f}% - {status_display}")
                            current_y -= 12

                            construction_counter += 1

                        # Summary for this image
                        p.setFont("Helvetica-Bold", 9)
                        p.drawString(50, current_y, f"Summary: {legal_count} Legal, {illegal_count} Illegal, {false_positive_count} False Positives")
                        current_y -= 20
                elif result.detection_data and 'assessment' in result.detection_data:
                    if current_y < 150:
                        p.showPage()
                        current_y = height - 100

                    assessment = result.detection_data['assessment']

                    p.setFont("Helvetica-Bold", 11)
                    p.drawString(50, current_y, "KML Analysis Results:")
                    current_y -= 20

                    p.setFont("Helvetica", 10)
                    p.drawString(70, current_y, f"Total constructions: {assessment.get('total_constructions', 0)}")
                    current_y -= 12
                    p.drawString(70, current_y, f"Legal constructions: {assessment.get('legal_constructions', 0)}")
                    current_y -= 12
                    p.drawString(70, current_y, f"Illegal constructions: {assessment.get('illegal_constructions', 0)}")
                    current_y -= 12
                    p.drawString(70, current_y, f"Compliance rate: {assessment.get('compliance_rate', 0)}%")
                    current_y -= 12
                    p.drawString(70, current_y, f"Risk level: {assessment.get('risk_level', 'Unknown')}")
                    current_y -= 20

                    # Add detailed analysis if available
                    if 'analysis_results' in result.detection_data and 'detailed_analysis' in result.detection_data['analysis_results']:
                        p.drawString(50, current_y, "Detailed Construction Analysis:")
                        current_y -= 15

                        for analysis in result.detection_data['analysis_results']['detailed_analysis']:
                            if current_y < 100:
                                p.showPage()
                                current_y = height - 100

                            p.setFont("Helvetica", 9)
                            name = analysis.get('name', 'Unknown')
                            status = analysis.get('overall_status', 'unknown').upper()
                            compliance_score = analysis.get('compliance_score', 0)

                            p.drawString(70, current_y, f"{construction_counter}. {name} - {status} ({compliance_score:.1f}% compliance)")
                            current_y -= 12

                            # Add status explanation
                            if 'status_explanation' in analysis:
                                explanation = analysis.get('status_explanation', {})
                                overall_reason = explanation.get('overall_reason', '')
                                if len(overall_reason) > 60:
                                    overall_reason = overall_reason[:60] + "..."
                                p.drawString(90, current_y, f"Reason: {overall_reason}")
                                current_y -= 15

                            construction_counter += 1

                    # Add comprehensive summary if available
                    if result.detection_data and 'summary' in result.detection_data:
                        if current_y < 150:
                            
                            current_y = height - 100

                        p.setFont("Helvetica-Bold", 11)
                        p.drawString(50, current_y, "DETECTION SUMMARY:")
                        current_y -= 15

                        summary = result.detection_data['summary']
                        p.setFont("Helvetica", 10)

                        if 'total_constructions_detected' in summary:
                            total = summary['total_constructions_detected']
                            p.drawString(70, current_y, f"Total constructions detected: {total}")
                            current_y -= 12

                        if 'potential_illegal_constructions' in summary:
                            illegal = summary['potential_illegal_constructions']
                            legal = total - illegal if 'total_constructions_detected' in summary else 0
                            p.drawString(70, current_y, f"Legal constructions: {legal}")
                            current_y -= 12
                            p.drawString(70, current_y, f"Potentially illegal constructions: {illegal}")
                            current_y -= 12

                            if total > 0:
                                compliance_rate = ((legal / total) * 100)
                                p.drawString(70, current_y, f"Compliance rate: {compliance_rate:.1f}%")
                                current_y -= 12

                                if compliance_rate >= 80:
                                    risk = "Low"
                                elif compliance_rate >= 60:
                                    risk = "Medium"
                                else:
                                    risk = "High"

                                p.setFont("Helvetica-Bold", 10)
                                p.drawString(70, current_y, f"Risk Assessment: {risk}")
                                current_y -= 20

        p.save()
        buffer.seek(0)

        return send_file(buffer, mimetype='application/pdf', as_attachment=True,
                         download_name=f"report_{project.name}.pdf")
    except Exception as e:
        print(f"Error generating report: {str(e)}")
        return jsonify({'message': f'Error generating report: {str(e)}'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'message': 'No data provided'}), 400

        # Validate required fields
        if 'username' not in data or 'password' not in data:
            return jsonify({'message': 'Username and password are required'}), 422

        # Find user
        user = User.query.filter_by(username=data['username']).first()
        if not user or not check_password_hash(user.password_hash, data['password']):
            return jsonify({'message': 'Invalid username or password'}), 401

        # Generate access token
        access_token = create_access_token(identity=str(user.id))
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        }), 200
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

@app.route('/', methods=['GET'])
def root():
    return jsonify({
        'message': 'ConstruPrex Construction Detection API',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'health': '/api/health',
            'login': '/api/auth/login',
            'projects': '/api/projects',
            'docs': 'API documentation available at /api/docs (if implemented)'
        }
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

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
    app.run(debug=True, host='0.0.0.0', port=5000)
