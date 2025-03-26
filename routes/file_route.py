from flask import Blueprint, redirect, url_for, request, Response, current_app, send_file, session, jsonify
import requests
from .auth_routes import token_required
from settings import settings
import mimetypes
import tempfile
import os
import logging
import base64
import uuid
import mimetypes

# Create a new blueprint for file serving
file_blueprint = Blueprint('file', __name__)

# Set up logging
logger = logging.getLogger(__name__)

@file_blueprint.route('/images/<identifier>')
def serve_image(identifier):
    # Get optional parameters
    identifier_type = request.args.get('type', 'auto')
    
    # Make request to FastAPI service
    response = requests.get(
        f"{settings.API_URL}/storage/files/{identifier}",
        params={'identifier_type': identifier_type},
        stream=True  # Important for efficient streaming
    )
    
    # If there was an error, return it
    if response.status_code != 200:
        return Response(response.content, status=response.status_code)
    
    # Stream the image from the API to the client
    return Response(
        response.iter_content(chunk_size=1024),
        status=response.status_code,
        content_type=response.headers.get('content-type'),
        headers={'Content-Disposition': response.headers.get('content-disposition', 'inline')}
)

# @file_blueprint.route('/images/<identifier>')
# def serve_image(identifier):
#     """ serve images in different format (avif, webp, and the original format)"""
#     # Get optional parameters
#     identifier_type = request.args.get('type', 'auto')
    
#     # Get format parameter - if not specified, try to use best format
#     requested_format = request.args.get('format', None)
    
#     # Get compression quality
#     quality = int(request.args.get('q', 85))  # Default to 85% quality
    
#     # Check if client supports modern formats
#     user_agent = request.headers.get('User-Agent', '')
#     accept_header = request.headers.get('Accept', '')
    
#     supports_avif = 'image/avif' in accept_header
#     supports_webp = 'image/webp' in accept_header
    
#     # Determine best format based on client support if format not specified
#     if not requested_format:
#         if supports_avif:
#             best_format = 'avif'
#         elif supports_webp:
#             best_format = 'webp'
#         else:
#             best_format = None  # Will keep original format
#     else:
#         best_format = requested_format
    
#     # Make request to FastAPI service to get original image
#     response = requests.get(
#         f"{settings.API_URL}/storage/files/{identifier}",
#         params={'identifier_type': identifier_type},
#         stream=True
#     )
    
#     # If there was an error, return it
#     if response.status_code != 200:
#         return Response(response.content, status=response.status_code)
    
#     # Get original content type
#     original_content_type = response.headers.get('content-type', 'image/jpeg')
    
#     # If we don't want to convert or it's already in the best format, just return it
#     if not best_format or f'image/{best_format}' == original_content_type:
#         return Response(
#             response.iter_content(chunk_size=1024),
#             status=response.status_code,
#             content_type=original_content_type,
#             headers={'Content-Disposition': response.headers.get('content-disposition', 'inline')}
#         )
    
#     try:
#         # Read the image into memory
#         image_data = BytesIO(response.content)
        
#         # Use PIL to convert the image
        
#         image = Image.open(image_data)
        
#         # Create output buffer
#         output = BytesIO()
        
#         # Convert to desired format
#         if best_format == 'webp':
#             image.save(output, format='WEBP', quality=quality, method=6)
#             content_type = 'image/webp'
#         elif best_format == 'avif':
#             try:
#                 # Use pillow-avif-plugin if installed
#                 image.save(output, format='AVIF', quality=quality)
#                 content_type = 'image/avif'
#             except (ImportError, ValueError, KeyError) as e:  # Add KeyError to catch 'AVIF' unknown format
#                 logger.info(f"AVIF conversion failed, falling back to WebP: {str(e)}")
#                 # Fall back to WebP if AVIF not supported
#                 image.save(output, format='WEBP', quality=quality, method=6)
#                 content_type = 'image/webp'
#         else:
#             # Fallback to JPEG with good compression
#             image.save(output, format='JPEG', quality=quality, optimize=True, progressive=True)
#             content_type = 'image/jpeg'
        
#         # Seek to start of output buffer
#         output.seek(0)
        
#         # Create response with converted image
#         return Response(
#             output.read(),
#             status=200,
#             content_type=content_type,
#             headers={
#                 'Content-Disposition': response.headers.get('content-disposition', 'inline'),
#                 'Cache-Control': 'public, max-age=31536000',  # Cache for 1 year
#                 'X-Image-Format': best_format
#             }
#         )
#     except Exception as e:
#         # If conversion fails, return original image
#         print(f"Image conversion failed: {str(e)}")
#         return Response(
#             response.iter_content(chunk_size=1024),
#             status=response.status_code,
#             content_type=original_content_type,
#             headers={'Content-Disposition': response.headers.get('content-disposition', 'inline')}
#         )

# deprecated
@file_blueprint.route('/file/<slug>')
def serve_file_by_slug(slug):
    """
    Serve a file by its slug, proxying the request to the backend API.
    This approach relies on the backend API to provide a fresh pre-signed URL.
    
    Args:
        slug (str): The file slug to retrieve
        
    Returns:
        Response: The file content with appropriate headers
    """
    temp_file = None
    try:
        # Make a request to the backend API to get file metadata with a fresh URL
        api_url = f"{settings.API_URL}/test/files/by-slug/{slug}"
        headers = {}
        
        # Add authorization if available
        if 'Authorization' in request.headers:
            headers['Authorization'] = request.headers['Authorization']
        elif 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
        
        # Fetch file metadata from API
        logger.info(f"Fetching file metadata for slug: {slug}")
        response = requests.get(api_url, headers=headers)
        
        # Check if request was successful
        if response.status_code != 200:
            logger.error(f"Error fetching file metadata: {response.text}")
            return Response("File not found", status=404)
            
        # Parse the file metadata
        file_data = response.json()
        file_url = file_data.get('file_url')
        file_type = file_data.get('file_type')
        filename = file_data.get('filename')
        
        if not file_url:
            logger.error("File URL not found in metadata")
            return Response("File URL not found", status=404)
        
        logger.info(f"Got file metadata for {slug}, attempting to fetch content")
            
        # Fetch the actual file content using the URL from the API
        # This assumes the backend API is generating a fresh pre-signed URL
        file_response = requests.get(file_url, stream=True)
        
        if file_response.status_code != 200:
            # If there's an error, log the full response for debugging
            logger.error(f"Error fetching file content: {file_response.text}")
            
            # Check if this is an expired URL error from S3
            if "Request has expired" in file_response.text:
                logger.error("URL has expired. The backend API should provide a fresh URL.")
                return Response("The file link has expired. Please try again.", status=410)
            
            return Response(f"Error retrieving file: {file_response.text}", status=file_response.status_code)
        
        # Save to temporary file to avoid memory issues with large files
        temp_file = tempfile.NamedTemporaryFile(delete=False)
        for chunk in file_response.iter_content(chunk_size=8192):
            if chunk:
                temp_file.write(chunk)
        temp_file.close()
        
        # Determine content type based on file metadata or filename
        content_type = file_type
        if not content_type:
            content_type, _ = mimetypes.guess_type(filename)
        
        # Use send_file for better caching and handling
        return send_file(
            temp_file.name,
            mimetype=content_type or 'application/octet-stream',
            as_attachment=False,
            download_name=filename,
            conditional=True  # Support for If-Modified-Since headers
        )
        
    except requests.RequestException as e:
        logger.error(f"Request error in file_route: {str(e)}")
        return Response(f"Error fetching file: {str(e)}", status=500)
    except Exception as e:
        logger.error(f"Unexpected error in file_route: {str(e)}")
        return Response("An unexpected error occurred", status=500)
    finally:
        # Clean up the temporary file
        if temp_file and os.path.exists(temp_file.name):
            try:
                os.unlink(temp_file.name)
            except:
                pass

@file_blueprint.route('/file/upload', methods=['POST'])
@token_required
def upload_image():
    """
    Handle image uploads from the frontend and forward to the backend API.
    
    Accepts:
        - File upload in request.files['file']
        - Base64 encoded image in request.form['image'] or request.json['image']
        - Optional folder name in request.args.get('folder')
    
    Returns:
        JSON response with image details including URL and slug
    """
    try:
        # Get authorization token from session if available
        headers = {}
        if 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
        
        # Get the optional folder parameter
        folder = request.args.get('folder', 'editor')  # Default to 'editor' folder
        
        # Check if this is a direct file upload
        if 'file' in request.files:
            file = request.files['file']
            
            if file and file.filename:
                logger.info(f"Processing file upload: {file.filename}")
                
                # Forward the file to the backend API
                backend_url = f"{settings.API_URL}/test/upload/?folder={folder}"
                
                # Create a multipart form-data request
                files = {'file': (file.filename, file, file.content_type)}
                
                # Make the request to the backend
                response = requests.post(backend_url, headers=headers, files=files)
                
                if response.status_code != 201 and response.status_code != 200:
                    logger.error(f"Backend API error: {response.text}")
                    return jsonify({
                        'success': False,
                        'message': f"Upload failed: {response.text}"
                    }), response.status_code
                
                # Get the response data
                file_data = response.json()
                
                # Return a simplified response with the image location
                return jsonify({
                    'success': True,
                    'location': f"/file/{file_data['slug']}",  # Use our file serving route
                    'file_data': file_data
                }),200
                
        # Check if this is a base64 encoded image
        elif request.is_json and 'image' in request.json:
            base64_data = request.json['image']
            
            # Extract file info from base64 data
            return handle_base64_image(base64_data, headers, folder)
            
        # Also check form data for base64 image
        elif 'image' in request.form:
            base64_data = request.form['image']
            
            # Extract file info from base64 data
            return handle_base64_image(base64_data, headers, folder)
            
        # No valid file found
        logger.error("No file or image data found in request")
        return jsonify({
            'success': False,
            'message': "No file or image data found in the request"
        }), 400
        
    except Exception as e:
        logger.exception(f"Error uploading image: {str(e)}")
        return jsonify({
            'success': False,
            'message': f"Error uploading image: {str(e)}"
        }), 500

def handle_base64_image(base64_data, headers, folder):
    """
    Helper function to process base64 encoded images
    """
    try:
        # Ensure the base64 data starts with the correct prefix
        if not base64_data.startswith('data:'):
            return jsonify({
                'success': False,
                'message': "Invalid base64 data format"
            }), 400
            
        # Split the header from the base64 content
        header, encoded = base64_data.split(",", 1)
        
        # Extract the content type
        content_type = header.split(":")[1].split(";")[0]
        
        # Determine file extension based on content type
        extension = mimetypes.guess_extension(content_type)
        if not extension:
            extension = '.jpg'  # Default to jpg if can't determine
            
        # Generate a random filename
        filename = f"upload_{uuid.uuid4().hex}{extension}"
        
        # Decode the base64 data
        file_data = base64.b64decode(encoded)
        
        # Create a temporary file
        temp_path = os.path.join(current_app.config.get('UPLOAD_FOLDER', '/tmp'), filename)
        with open(temp_path, 'wb') as f:
            f.write(file_data)
            
        # Forward the file to the backend API
        backend_url = f"{settings.API_URL}/test/upload/?folder={folder}"
        
        # Create a multipart form-data request
        with open(temp_path, 'rb') as f:
            files = {'file': (filename, f, content_type)}
            
            # Make the request to the backend
            response = requests.post(backend_url, headers=headers, files=files)
            
        # Clean up temporary file
        try:
            os.unlink(temp_path)
        except:
            pass
            
        if response.status_code != 201 and response.status_code != 200:
            logger.error(f"Backend API error: {response.text}")
            return jsonify({
                'success': False,
                'message': f"Upload failed: {response.text}"
            }), response.status_code
            
        # Get the response data
        file_data = response.json()
        
        # Return a simplified response with the image location
        return jsonify({
            'success': True,
            'location': f"/file/{file_data['slug']}",  # Use our file serving route
            'file_data': file_data
        })
            
    except Exception as e:
        logger.exception(f"Error processing base64 image: {str(e)}")
        return jsonify({
            'success': False,
            'message': f"Error processing image: {str(e)}"
        }), 500
