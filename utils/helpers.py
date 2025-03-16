from flask import session
import requests
from settings import settings
from models import data_store

# Session management functions
def is_logged_in():
    """Check if a user is currently logged in"""
    return 'user_id' in session

def get_current_user():
    """
    Get current user info from session or data store.
    This function is used to provide user data to templates.
    Returns user data or None if not logged in or an error occurs.
    """
    if 'isLoggedIn' in session and session['isLoggedIn'] == "true":
        
        # If we have a user_id in session, try to get the full user data
        if 'user_id' in session:
            user_id = session['user_id']    
            role = session['role']   

            try:
                headers = {'Content-Type': 'application/json'}
                if 'access_token' in session:
                    headers['Authorization'] = f"Bearer {session['access_token']}"
                
                # Make the API request to get user data
                response = requests.get(f"{settings.API_URL}/users/me", headers=headers)
                
                if response.status_code == 200:
                    user = response.json()

                    return user
                elif response.status_code == 401:
                    # Clear all session data if unauthorized (user needs to login again)
                    session.clear()
                    return None
                else:
                    print(f"API returned status code: {response.status_code}")
            except requests.RequestException as e:
                print(f"Request error fetching user details: {str(e)}")
            except Exception as e:
                print(f"Unexpected error fetching user details: {str(e)}")
        
        # If we couldn't get user from API but have session data,
        # create a minimal user object from session data
        try:
            user_data = {
                'id': session.get('user_id'),
                'username': session.get('username') or session.get('name', 'User'),
                'profile_picture': session.get('profile_picture', '/static/images/default-profile.png'),
                'role': role,
            }
                
            return user_data
        except Exception as e:
            print(f"Error creating user data from session: {str(e)}")
            return None
    
    return None