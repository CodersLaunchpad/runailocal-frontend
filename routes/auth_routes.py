import requests
from flask import Flask, render_template, jsonify, request, session, redirect, url_for, send_from_directory, send_file, make_response, Response
from flask import Blueprint
from functools import wraps
import jwt  # Assuming JWT is used for token encoding/decoding
import time
from settings import settings


auth_blueprint = Blueprint('auth', __name__)


@auth_blueprint.route('/auth/login', methods=['POST'])
def api_login():
    try:
        data = request.json
        
        if 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Missing Email or password'}), 400

        username_form = data['username']
        email_form = data['email']
        password_form = data['password']

        # Assuming IP and LOG_TOKEN are defined somewhere
        # headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + LOG_TOKEN}
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        payload = {
            # 'email': email_form, 
            'username': username_form,
            'password': password_form
        }

        print("payload to send: ", payload)

        # response = requests.post(f'{settings.API_URL}/auth/token', json=payload, headers=headers)
        response = requests.post(f'{settings.API_URL}/auth/token', data=payload, headers=headers)

        if response.status_code == 200:
            #print(response.json())
            access_token = response.json().get('access_token')
            # refresh_token = response.json().get('refresh_token')
            refresh_token = response.json().get('access_token')

            session.clear()

            # Store the tokens in session
            session['access_token'] = access_token
            session['refresh_token'] = refresh_token

            # Optional: Decode the access token to extract user-specific information
            decoded_access_token = jwt.decode(access_token, options={"verify_signature": False})
            role = decoded_access_token.get('type')
            user_id = decoded_access_token.get('id')
            username = decoded_access_token.get('sub')

            # Include role and org_id in session if needed
            session['role'] = role
            session['user_id'] = user_id
            session['username'] = username
            session['isLoggedIn'] = "true"
            
            # Add additional user info to the session for navbar display
            # This simulates our user object that would be used in templates
            session['username'] = username
            session['profile_picture'] = "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bdbcb30e9515a8f0b92dbe_image5.jpeg"
            

            # Prepare the response to send to the frontend
            response_data = {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'role': role,  # Include role in response
                'user_id': user_id,  # Include org_id in response
                'username': username,  # Include org_id in response
                'success': True
            }
            print("Token Data is: ", response_data)
            #return redirect(url_for('home')) 
            return jsonify(response_data), 200
            #return jsonify(response_data), 200
        # elif response.status_code == 500:
        #     return jsonify({'error': 'Failed to authenticate with the external API', 'backend': response.json()}), 500
        else:
            print("Something not right: ", response.json())
            return jsonify(response.json()), response.status_code
    # except requests.RequestException as e:
    except Exception as e:
        # Handle request exceptions (e.g., connection errors)
        print("Error: ", str(e))
        return jsonify({'error': str(e)}), 500
    
@auth_blueprint.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('article.home'))

@auth_blueprint.route('/auth/register', methods=['POST'])
def api_register():
    try:
        data = request.json
        
        if 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Missing Email or password'}), 400

        firstName_form = data['firstName']
        lastName_form = data['lastName']
        username_form = data['username']
        email_form = data['email']
        region_form = data['region']
        role_default = "normal"
        password_form = data['password']
        confirmedPassword_form = data['confirmedPassword']
        
        # Get profile picture from form data if it exists
        profile_picture_data = data.get('profilePicture')
        
        # Prepare the headers for the API request
        headers = {'Content-Type': 'application/json'}
        
        # Prepare the basic payload
        payload = {
            'first_name': firstName_form,
            'last_name': lastName_form,
            'username': username_form,
            'email': email_form,
            'region': region_form,
            'user_type': role_default,
            'password': password_form,
            'is_active': True,
        }
        
        # If profile picture was uploaded, add it to the payload
        if profile_picture_data:
            # The profile picture is already base64 encoded from the frontend
            payload['profile_picture'] = profile_picture_data
        else:
            # Generate initials for avatar if no profile picture is provided
            initials = (firstName_form[0] + lastName_form[0]).upper() if firstName_form and lastName_form else username_form[:2].upper()
            
            # We'll just send the initials to the API and let it generate the avatar
            # Alternatively, we could generate the avatar here and send the base64
            payload['profile_picture_initials'] = initials

        print("payload to send: ", payload)

        response = requests.post(f'{settings.API_URL}/users/register', json=payload, headers=headers)

        if response.status_code == 200:
            access_token = response.json().get('access_token')
            refresh_token = response.json().get('access_token')

            session.clear()

            # Store the tokens in session
            session['access_token'] = access_token
            session['refresh_token'] = refresh_token

            # Optional: Decode the access token to extract user-specific information
            decoded_access_token = jwt.decode(access_token, options={"verify_signature": False})
            role = decoded_access_token.get('type')
            user_id = decoded_access_token.get('id')
            username = decoded_access_token.get('sub')

            # Include role and org_id in session if needed
            session['role'] = role
            session['user_id'] = user_id
            session['username'] = username
            session['isLoggedIn'] = "true"
            
            # Add additional user info to the session for navbar display
            session['name'] = username
            
            # Use the profile picture from the response if available, otherwise use default
            if 'profile_picture_url' in response.json():
                session['profile_picture'] = response.json().get('profile_picture_url')
            else:
                # Fallback to default
                session['profile_picture'] = "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bdbcb30e9515a8f0b92dbe_image5.jpeg"
            
            # Prepare the response to send to the frontend
            response_data = {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'role': role,
                'user_id': user_id,
                'username': username,
                'success': True
            }
            print("Token Data is: ", response_data)
            return jsonify(response_data), 200
        else:
            print("Something not right: ", response.json())
            return jsonify(response.json()), response.status_code
    except Exception as e:
        # Handle request exceptions (e.g., connection errors)
        print("Error: ", str(e))
        return jsonify({'error': str(e)}), 500
    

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
            return redirect(url_for('login'))

        try:
            # Attempt to decode the token without verifying the signature for the purpose of reading the payload
            # Make sure to replace options with actual signature verification in production
            decoded = jwt.decode(token, options={"verify_signature": False})
            
            # Check if the token is expired
            current_time = time.time()
            if decoded['exp'] < current_time:
                # Token has expired, redirect to login page
                print("Token expired")
                return redirect(url_for('login'))
            
            # Optionally, here you might want to verify the signature
            jwt.decode(token, options={"verify_signature": False})
            # jwt.decode(token, 'your_rsa_public_key_here', algorithms=["RS256"])
            
        except jwt.ExpiredSignatureError:
            # Token has expired, redirect to login page
            return redirect(url_for('login'))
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
                return redirect(url_for('home'))
            if user_role != role:
                # User does not have the required role
                return jsonify({'message': 'Insufficient permissions.'}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator