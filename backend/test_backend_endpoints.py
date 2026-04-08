import unittest
import json
import uuid
from app import app, db, User, Project, ProjectFile, DetectionResult
from flask_jwt_extended import create_access_token

class ProjectDetailsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        with app.app_context():
            db.drop_all()
            db.create_all()
            # Create test user with unique email to avoid conflicts
            user = User(username='testuser', email=f'testuser_{uuid.uuid4()}@example.com', password_hash='hashed')
            db.session.add(user)
            db.session.commit()
            self.user_id = user.id
            self.access_token = create_access_token(identity=str(self.user_id))

            # Create a project for the user
            project = Project(
                id='test-project-id',
                name='Test Project',
                description='Test Description',
                latitude=10.0,
                longitude=20.0,
                location_description='Test Location',
                user_id=self.user_id
            )
            db.session.add(project)
            db.session.commit()
            self.project_id = project.id

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_get_project_details_success(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = self.app.get(f'/api/projects/{self.project_id}', headers=headers)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['id'], self.project_id)
        self.assertEqual(data['name'], 'Test Project')

    def test_get_project_details_not_found(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = self.app.get('/api/projects/nonexistent', headers=headers)
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertIn('message', data)

    def test_delete_project_success(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = self.app.delete(f'/api/projects/{self.project_id}', headers=headers)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('message', data)
        # Verify project is deleted
        with app.app_context():
            project = Project.query.filter_by(id=self.project_id).first()
            self.assertIsNone(project)

    def test_delete_project_not_found(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = self.app.delete('/api/projects/nonexistent', headers=headers)
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertIn('message', data)

    # New tests for project creation endpoint
    def test_create_project_success(self):
        headers = {'Authorization': f'Bearer {self.access_token}', 'Content-Type': 'application/json'}
        payload = {
            'name': 'New Project',
            'description': 'A new test project',
            'latitude': 12.34,
            'longitude': 56.78,
            'location_description': 'Test Location'
        }
        response = self.app.post('/api/projects', headers=headers, data=json.dumps(payload))
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('id', data)
        self.assertIn('message', data)
        self.assertEqual(data['message'], 'Project created successfully')

    def test_create_project_missing_name(self):
        headers = {'Authorization': f'Bearer {self.access_token}', 'Content-Type': 'application/json'}
        payload = {
            'description': 'Missing name field',
            'latitude': 12.34,
            'longitude': 56.78
        }
        response = self.app.post('/api/projects', headers=headers, data=json.dumps(payload))
        self.assertEqual(response.status_code, 422)
        data = json.loads(response.data)
        self.assertIn('message', data)

    def test_create_project_invalid_latitude(self):
        headers = {'Authorization': f'Bearer {self.access_token}', 'Content-Type': 'application/json'}
        payload = {
            'name': 'Invalid Latitude',
            'description': 'Test invalid latitude',
            'latitude': 'invalid',
            'longitude': 56.78
        }
        response = self.app.post('/api/projects', headers=headers, data=json.dumps(payload))
        self.assertEqual(response.status_code, 422)
        data = json.loads(response.data)
        self.assertIn('message', data)

    def test_create_project_missing_latitude_longitude(self):
        headers = {'Authorization': f'Bearer {self.access_token}', 'Content-Type': 'application/json'}
        payload = {
            'name': 'Missing Lat Lon',
            'description': 'Test missing lat lon'
        }
        response = self.app.post('/api/projects', headers=headers, data=json.dumps(payload))
        self.assertEqual(response.status_code, 422)
        data = json.loads(response.data)
        self.assertIn('message', data)

    # New tests for file upload endpoint
    def test_file_upload_success(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        with open('test_sample.kml', 'rb') as f:
            data = {
                'file': (f, 'test_sample.kml'),
                'file_type': 'kml'
            }
            response = self.app.post(f'/api/projects/{self.project_id}/upload', headers=headers, data=data, content_type='multipart/form-data')
            self.assertEqual(response.status_code, 201)
            resp_data = json.loads(response.data)
            self.assertIn('file_id', resp_data)
            self.assertIn('message', resp_data)
            self.assertEqual(resp_data['message'], 'File uploaded successfully')
    
    def test_file_upload_no_file(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        data = {
            'file_type': 'kml'
        }
        response = self.app.post(f'/api/projects/{self.project_id}/upload', headers=headers, data=data)
        self.assertEqual(response.status_code, 400)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)

    def test_file_upload_invalid_file_type(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        with open('test_sample.kml', 'rb') as f:
            data = {
                'file': (f, 'test_sample.kml'),
                'file_type': 'invalid_type'
            }
            response = self.app.post(f'/api/projects/{self.project_id}/upload', headers=headers, data=data, content_type='multipart/form-data')
            self.assertEqual(response.status_code, 400)
            resp_data = json.loads(response.data)
            self.assertIn('message', resp_data)
        
    # New tests for image processing endpoint
    def test_process_images_success(self):
        headers = {'Authorization': f'Bearer {self.access_token}', 'Content-Type': 'application/json'}
        payload = {
            'predictions': [
                {'x': 100, 'y': 100, 'width': 50, 'height': 50, 'confidence': 0.9, 'class': 'building'}
            ],
            'filename': 'test_image.jpg'
        }
        response = self.app.post(f'/api/projects/{self.project_id}/process-images', headers=headers, data=json.dumps(payload))
        self.assertEqual(response.status_code, 200)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)
        self.assertEqual(resp_data['message'], 'Images processed successfully')
        self.assertIn('results', resp_data)

    def test_process_images_no_data(self):
        headers = {'Authorization': f'Bearer {self.access_token}', 'Content-Type': 'application/json'}
        response = self.app.post(f'/api/projects/{self.project_id}/process-images', headers=headers, data=json.dumps({}))
        self.assertEqual(response.status_code, 400)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)

    # New tests for KML view endpoint
    def test_view_kml_success(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        # First upload a KML file to get file_id
        with open('test_sample.kml', 'rb') as f:
            data = {
                'file': (f, 'test_sample.kml'),
                'file_type': 'kml'
            }
            upload_resp = self.app.post(f'/api/projects/{self.project_id}/upload', headers=headers, data=data, content_type='multipart/form-data')
            self.assertEqual(upload_resp.status_code, 201)
            upload_data = json.loads(upload_resp.data)
            file_id = upload_data.get('file_id')

        response = self.app.get(f'/api/projects/{self.project_id}/kml/{file_id}/view', headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/vnd.google-earth.kml+xml')
        self.assertIn(b'<kml', response.data)
    
    def test_view_kml_not_found(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = self.app.get(f'/api/projects/{self.project_id}/kml/nonexistent/view', headers=headers)
        self.assertEqual(response.status_code, 404)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)

    # New tests for KML predict endpoint
    def test_predict_kml_success(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        # Upload KML file first
        with open('test_sample.kml', 'rb') as f:
            data = {
                'file': (f, 'test_sample.kml'),
                'file_type': 'kml'
            }
            upload_resp = self.app.post(f'/api/projects/{self.project_id}/upload', headers=headers, data=data, content_type='multipart/form-data')
            self.assertEqual(upload_resp.status_code, 201)
            upload_data = json.loads(upload_resp.data)
            file_id = upload_data.get('file_id')

        response = self.app.post(f'/api/projects/{self.project_id}/kml/{file_id}/predict', headers=headers)
        self.assertEqual(response.status_code, 200)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)
        self.assertIn('results', resp_data)
    
    def test_predict_kml_not_found(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = self.app.post(f'/api/projects/{self.project_id}/kml/nonexistent/predict', headers=headers)
        self.assertEqual(response.status_code, 404)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)
        
    # New tests for report generation endpoint
    def test_generate_report_success(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = self.app.post(f'/api/projects/{self.project_id}/generate-report', headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content_type, 'application/pdf')

    def test_generate_report_project_not_found(self):
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = self.app.post(f'/api/projects/nonexistent/generate-report', headers=headers)
        self.assertEqual(response.status_code, 404)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)

    # New tests for processed image retrieval endpoint
    def test_get_processed_image_success(self):
        # Since processed images are saved with unique names, simulate by uploading and processing image first
        headers = {'Authorization': f'Bearer {self.access_token}'}
        with open('test_sample.kml', 'rb') as f:
            data = {
                'file': (f, 'test_sample.kml'),
                'file_type': 'kml'
            }
            upload_resp = self.app.post(f'/api/projects/{self.project_id}/upload', headers=headers, data=data, content_type='multipart/form-data')
            self.assertEqual(upload_resp.status_code, 201)
            upload_data = json.loads(upload_resp.data)
            file_id = upload_data.get('file_id')

        # Process images with dummy data
        process_payload = {
            'predictions': [
                {'x': 100, 'y': 100, 'width': 50, 'height': 50, 'confidence': 0.9, 'class': 'building'}
            ],
            'filename': 'test_image.jpg'
        }
        process_resp = self.app.post(f'/api/projects/{self.project_id}/process-images', headers=headers, data=json.dumps(process_payload), content_type='application/json')
        self.assertEqual(process_resp.status_code, 200)
        process_data = json.loads(process_resp.data)
        processed_images = process_data['results'].get('processed_image_paths', [])
        if processed_images:
            filename = processed_images[0]
            response = self.app.get(f'/api/projects/{self.project_id}/processed-image/{filename}')
            self.assertEqual(response.status_code, 200)
        else:
            self.skipTest('No processed images found to test retrieval')
            
    def test_get_processed_image_not_found(self):
        response = self.app.get(f'/api/projects/{self.project_id}/processed-image/nonexistent.jpg')
        self.assertEqual(response.status_code, 404)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)
            
    # New tests for authentication endpoint edge cases
    def test_login_success(self):
        # Create a user with known credentials
        with app.app_context():
            user = User.query.filter_by(username='testloginuser').first()
            if not user:
                from werkzeug.security import generate_password_hash
                user = User(username='testloginuser', email='testloginuser@example.com', password_hash=generate_password_hash('testpass'))
                db.session.add(user)
                db.session.commit()

        payload = {'username': 'testloginuser', 'password': 'testpass'}
        response = self.app.post('/api/auth/login', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        resp_data = json.loads(response.data)
        self.assertIn('access_token', resp_data)

    def test_login_invalid_credentials(self):
        payload = {'username': 'wronguser', 'password': 'wrongpass'}
        response = self.app.post('/api/auth/login', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(response.status_code, 401)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)

    def test_login_missing_fields(self):
        payload = {'username': 'testloginuser'}
        response = self.app.post('/api/auth/login', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(response.status_code, 400)
        resp_data = json.loads(response.data)
        self.assertIn('message', resp_data)
                
if __name__ == '__main__':
    unittest.main()
