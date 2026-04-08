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
    try:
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

    except Exception as e:
        print(f"Analysis failed: {str(e)}")
        return {
            'error': f'Analysis failed: {str(e)}'
        }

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
