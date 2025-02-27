import requests
from flask import Flask, render_template, jsonify, request, session, redirect, url_for, send_from_directory, send_file, make_response, Response
from flask import Blueprint
from functools import wraps
import jwt  # Assuming JWT is used for token encoding/decoding
auth_blueprint = Blueprint('auth', __name__)
import time

@auth_blueprint.route('/auth/login', methods=['POST'])
def api_login():
    try:
        data = request.json
        
        if 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Missing Email or password'}), 400

        email = data['email']
        password = data['password']

        # Assuming IP and LOG_TOKEN are defined somewhere
        # headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + LOG_TOKEN}
        headers = {'Content-Type': 'application/json'}
        payload = {'email': email, 'password': password}

        response = requests.post(f'{IP}/api/v1/users/login', json=payload, headers=headers)

        if response.status_code == 200:
            #print(response.json())
            access_token = response.json().get('access_token')
            refresh_token = response.json().get('refresh_token')

            session.clear()

            # Store the tokens in session
            session['access_token'] = access_token
            session['refresh_token'] = refresh_token

            # Optional: Decode the access token to extract user-specific information
            decoded_access_token = jwt.decode(access_token, options={"verify_signature": False})
            role = decoded_access_token.get('role')
            org_id = decoded_access_token.get('org_id')

            # Include role and org_id in session if needed
            session['role'] = role
            session['org_id'] = org_id
            session['isLoggedIn'] = "true"
            

            # Prepare the response to send to the frontend
            response_data = {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'role': role,  # Include role in response
                'org_id': org_id  # Include org_id in response
            }
            #return redirect(url_for('home')) 
            return jsonify({"success": True}), 200
            #return jsonify(response_data), 200
        # elif response.status_code == 500:
        #     return jsonify({'error': 'Failed to authenticate with the external API', 'backend': response.json()}), 500
        else:
            return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        # Handle request exceptions (e.g., connection errors)
        return jsonify({'error': str(e)}), response.status_code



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