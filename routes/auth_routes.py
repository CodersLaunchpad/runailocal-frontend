import requests
from flask import Flask, render_template, jsonify, request, session, redirect, url_for, send_from_directory, send_file, make_response, Response
from flask import Blueprint
from functools import wraps
import jwt  # Assuming JWT is used for token encoding/decoding
import time
from settings import settings


auth_blueprint = Blueprint('auth', __name__)


# Add this fixed function to your auth_routes.py file

def store_profile_image_base64(data):
    """
    Store profile image base64 data in session
    and return it for use in the response
    """
    profile_picture_base64 = None
    
    # Check for base64 data in the response
    if 'profile_picture_base64' in data:
        profile_picture_base64 = data['profile_picture_base64']
        session['profile_picture_base64'] = profile_picture_base64
    
    # Check for profile picture data in form submission
    elif 'profilePicture' in data and data['profilePicture']:
        profile_picture_data = data['profilePicture']
        
        # Add proper prefix if missing
        if profile_picture_data and not profile_picture_data.startswith('data:'):
            profile_picture_data = 'data:image/jpeg;base64,' + profile_picture_data
        
        profile_picture_base64 = profile_picture_data
        session['profile_picture_base64'] = profile_picture_data
    
    # Check if the profile_picture URL is actually a data URL
    elif 'profile_picture' in data and data['profile_picture'] and isinstance(data['profile_picture'], str) and data['profile_picture'].startswith('data:'):
        profile_picture_base64 = data['profile_picture']
        session['profile_picture_base64'] = profile_picture_base64
    
    return profile_picture_base64


@auth_blueprint.route('/auth/login', methods=['POST'])
def api_login():
    try:
        data = request.json
        
        if 'username' not in data or 'password' not in data:
            return jsonify({'error': 'Missing username or password'}), 400

        username_form = data['username']
        # email_form = data['email']
        password_form = data['password']

        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        payload = {
            'username': username_form,
            'password': password_form
        }

        response = requests.post(f'{settings.API_URL}/auth/token', data=payload, headers=headers)

        if response.status_code == 200:
            response_data = response.json()
            access_token = response_data.get('access_token')
            refresh_token = response_data.get('access_token')
            profile_picture_base64 = response_data.get('profile_picture_base64')

            session.clear()

            # Store the tokens in session
            session['access_token'] = access_token
            session['refresh_token'] = refresh_token
            session['profile_picture_base64'] = profile_picture_base64
            print('profile image:\n', profile_picture_base64)

            # Decode the token to get user info
            decoded_access_token = jwt.decode(access_token, options={"verify_signature": False})
            role = decoded_access_token.get('type')
            user_id = decoded_access_token.get('id')
            username = decoded_access_token.get('sub')

            # Include role and org_id in session if needed
            session['role'] = role
            session['user_id'] = user_id
            session['username'] = username
            session['isLoggedIn'] = "true"
            
            # Set a default profile picture URL if not provided
            if 'profile_picture' not in session or not session['profile_picture']:
                session['profile_picture'] = "https://cdn.pixabay.com/photo/2021/07/02/04/48/user-6380868_1280.png"

            # Prepare the response to send to the frontend
            response_data = {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'role': role,
                'user_id': user_id,
                'username': username,
                'success': True
            }
            
            # Add profile_picture_base64 to the response if available
            if profile_picture_base64:
                response_data['profile_picture_base64'] = profile_picture_base64

            return jsonify(response_data), 200
        else:
            return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_blueprint.route('/auth/register', methods=['POST'])
def api_register():
    try:
        # Get data from form fields
        firstName_form = request.form.get('first_name')
        lastName_form = request.form.get('last_name')
        username_form = request.form.get('username')
        email_form = request.form.get('email')
        region_form = request.form.get('region')
        dob_form = request.form.get('date_of_birth')
        role_default = "normal"
        password_form = request.form.get('password')
        confirmedPassword_form = request.form.get('confirmedPassword')
        
        # Get the profile picture file
        profile_picture_file = request.files.get('profile_picture')
            
        # Prepare the basic payload for our API request
        payload = {
            'first_name': firstName_form,
            'last_name': lastName_form,
            'username': username_form,
            'email': email_form,
            'region': region_form,
            'date_of_birth': dob_form,
            'user_type': role_default,
            'password': password_form,
            'is_active': True,
        }

        # If no profile picture is provided, generate initials
        if not profile_picture_file:
            initials = (firstName_form[0] + lastName_form[0]).upper() if firstName_form and lastName_form else username_form[:2].upper()
            payload['profile_picture_initials'] = initials

        # Prepare files dictionary - only include if profile picture exists
        files = {}
        if profile_picture_file:
            files['profile_picture'] = (profile_picture_file.filename, profile_picture_file, profile_picture_file.content_type)

        # Always send as multipart/form-data
        response = requests.post(f'{settings.API_URL}/users/register', data=payload, files=files)

        # Check for both 200 and 201 status codes
        if response.status_code in [200, 201]:
            response_data = response.json()
            print("API Response:", response_data)  # Debug log

            # Since we don't get a token in the response, we'll redirect to login
            # Store some basic user info in session for potential use
            session.clear()
            session['username'] = response_data.get('username')
            session['email'] = response_data.get('email')
            
            # Create login URL with user information as query parameters
            login_url = url_for('static.login', 
                              first_name=firstName_form,
                              last_name=lastName_form,
                              username=username_form,
                              email=email_form)
            
            # Return success response with redirect to login
            return jsonify({
                'success': True,
                'message': 'Registration successful. Please login.',
                'redirect_url': login_url
            }), response.status_code
        else:
            print(f'error:{response.json()}')
            return jsonify(response.json()), response.status_code
    except Exception as e:
        print(f'error:{str(e)}')
        return jsonify({'error': str(e)}), 500
    
@auth_blueprint.route('/logout')
def logout():
    # session.pop('user_id', None)
    session.clear()
    return redirect(url_for('article.home'))


@auth_blueprint.route('/auth/check-availability', methods=['GET'])
def flask_check_availability():
    # Get the check type and value from the query parameters
    check_type = request.args.get('check_type')
    value = request.args.get('value')

    # Validate parameters
    if not check_type or not value:
        return jsonify({
            "available": False,
            "message": "Missing required parameters: check_type and value are needed."
        }), 400

    # Look up the mapping from the Pydantic settings
    mapping = settings.check_mapping.get(check_type)
    if not mapping:
        return jsonify({
            "available": False,
            "message": "Invalid check type provided."
        }), 400

    # Prepare the parameters for the FastAPI endpoint
    fastapi_params = {
        "collection": mapping["collection"],
        "field": mapping["field"],
        "value": value
    }

    fastapi_url = f"{settings.API_URL}/auth/check-availability"  # Assuming API_URL is also in your settings
    try:
        response = requests.get(fastapi_url, params=fastapi_params)
        if response.status_code == 200:
            data = response.json()
            return jsonify(data), 200
        else:
            return jsonify({
                "available": False,
                "message": "Error contacting availability service."
            }), response.status_code
    except Exception:
        return jsonify({
            "available": False,
            "message": "Unable to check availability currently."
        }), 500


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = session.get('access_token')
        if not token:
            # No token found in session, redirect to login page
            return redirect(url_for('static.login'))

        try:
            # Attempt to decode the token without verifying the signature for the purpose of reading the payload
            # Make sure to replace options with actual signature verification in production
            decoded = jwt.decode(token, options={"verify_signature": False})
            
            # Check if the token is expired
            current_time = time.time()
            if decoded['exp'] < current_time:
                # Token has expired, redirect to login page
                print("Token expired")
                return redirect(url_for('static.login'))
            
            # Optionally, here you might want to verify the signature
            jwt.decode(token, options={"verify_signature": False})
            # jwt.decode(token, 'your_rsa_public_key_here', algorithms=["RS256"])
            
        except jwt.ExpiredSignatureError:
            # Token has expired, redirect to login page
            return redirect(url_for('static.login'))
        except jwt.InvalidTokenError:
            # Token is invalid, return an error message
            return jsonify({'message': 'Invalid token.'}), 401

        # If no issues, proceed to call the actual function
        return f(*args, **kwargs)
    
    return decorated


def check_role(role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user_role = session.get('role')
            if not user_role:
                # Role not found in session, return unauthorized
                return redirect(url_for('article.home'))
            if user_role != role:
                # User does not have the required role, redirect to 404
                return render_template('404.html'), 404
            return f(*args, **kwargs)
        return decorated
    return decorator

@auth_blueprint.route('/auth/forgot-password', methods=['POST'])
def forgot_password():
    try:
        data = request.json
        
        if 'email' not in data:
            return jsonify({'error': 'Email is required'}), 400

        email = data['email']
        
        # Make request to API
        response = requests.post(
            f'{settings.API_URL}/auth/forgot-password',
            json={'email': email}
        )

        if response.status_code == 200:
            return jsonify(response.json()), 200
        else:
            return jsonify(response.json()), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_blueprint.route('/auth/reset-password', methods=['POST'])
def reset_password():
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['email', 'code', 'new_password']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400

        # Make request to API
        response = requests.post(
            f'{settings.API_URL}/auth/reset-password',
            json=data
        )

        if response.status_code == 200:
            return jsonify(response.json()), 200
        else:
            return jsonify(response.json()), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_blueprint.route('/forgot-password')
def forgot_password_page():
    return render_template('forgot_password.html')

@auth_blueprint.route('/reset-password')
def reset_password_page():
    return render_template('reset_password.html')