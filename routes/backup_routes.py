from flask import Blueprint, render_template, jsonify, request, send_file, session
import requests
import io
import os
from routes.auth_routes import check_role
from utils import get_current_user
from settings import settings

backup_bp = Blueprint('backup', __name__)

@backup_bp.route('/backup')
@check_role('admin')
def backup_page():
    """Render the backup management page"""
    return render_template('backup.html', current_user=get_current_user())

@backup_bp.route('/api/backup/create', methods=['POST'])
@check_role('admin')
def create_backup():
    """Create a new backup by calling the FastAPI endpoint"""
    try:
        # Get the authorization token from the session
        headers = {}
        if 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"

        if not 'access_token' in session:
            return jsonify({
                'status': 'error',
                'message': 'Authentication required'
            }), 401

        # Make request to FastAPI with authorization header
        response = requests.get(
            f"{settings.API_URL}/backup/backup",
            stream=True,
            headers=headers
        )
        response.raise_for_status()
        
        # Get the backup filename from the Content-Disposition header
        content_disposition = response.headers.get('Content-Disposition')
        filename = content_disposition.split('filename=')[1] if content_disposition else 'backup.zip'
        
        # Create a BytesIO object to store the backup
        backup_data = io.BytesIO()
        for chunk in response.iter_content(chunk_size=8192):
            backup_data.write(chunk)
        
        backup_data.seek(0)
        
        # Save the backup file temporarily
        temp_path = os.path.join(settings.TEMP_DIR, filename)
        with open(temp_path, 'wb') as f:
            f.write(backup_data.getvalue())
        
        return jsonify({
            'status': 'success',
            'message': 'Backup created successfully',
            'filename': filename,
            'checksum': response.headers.get('X-Backup-Checksum')
        })
    
    except requests.exceptions.RequestException as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to create backup: {str(e)}'
        }), 500

@backup_bp.route('/api/backup/verify', methods=['POST'])
@check_role('admin')
def verify_backup():
    """Verify a backup file by calling the FastAPI endpoint"""
    try:
        # Get the authorization token from the session
        headers = {}
        if 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"

        if 'access_token' in session:
            return jsonify({
                'status': 'error',
                'message': 'Authentication required'
            }), 401

        if 'backup_file' not in request.files:
            return jsonify({
                'status': 'error',
                'message': 'No backup file provided'
            }), 400
        
        backup_file = request.files['backup_file']
        expected_checksum = request.form.get('expected_checksum')
        
        # Read the backup file
        backup_data = backup_file.read()
        
        # Call the FastAPI verify endpoint with authorization header
        response = requests.post(
            f"{settings.API_URL}/backup/verify",
            files={'backup_file': backup_data},
            data={'expected_checksum': expected_checksum},
            headers=headers
        )
        response.raise_for_status()
        
        return jsonify(response.json())
    
    except requests.exceptions.RequestException as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to verify backup: {str(e)}'
        }), 500
