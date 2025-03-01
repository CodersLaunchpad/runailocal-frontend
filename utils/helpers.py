from flask import session
from models import data_store

# Session management functions
def is_logged_in():
    """Check if a user is currently logged in"""
    return 'user_id' in session

def get_current_user():
    """
    Get current user info from session or data store.
    This function is used to provide user data to templates.
    """
    if 'isLoggedIn' in session and session['isLoggedIn'] == "true":
        
        # If we have a user_id in session, try to get the full user data
        if 'user_id' in session:
            user_id = session['user_id']    
            role = session['role']        
            user = data_store.get_user_by_id(user_id)
            if user:
                # Add base64 profile picture data if available in session
                if 'profile_picture_base64' in session:
                    user['profile_picture_base64'] = session['profile_picture_base64']
                    
                return user
        
        # If we couldn't get user from data_store but have session data,
        # create a minimal user object from session data
        user_data = {
            'id': session.get('user_id'),
            'username': session.get('username') or session.get('name', 'User'),
            'profile_picture': session.get('profile_picture', 'https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bdbcb30e9515a8f0b92dbe_image5.jpeg'),
            'role' : role
        }
        
        # Include base64 data if available
        if 'profile_picture_base64' in session:
            user_data['profile_picture_base64'] = session['profile_picture_base64']
            
        return user_data
    return None