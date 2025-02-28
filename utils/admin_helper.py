from flask import session, redirect, url_for
from functools import wraps
from utils import is_logged_in, get_current_user

def is_admin(user):
    """
    Check if a user is an admin
    
    Args:
        user (dict): User object/dictionary
        
    Returns:
        bool: True if user is admin, False otherwise
    """
    if user is None:
        return False
        
    # Check by username (common approach)
    if user.get('username') in ['admin', 'asil_test']:
        return True
        
    # Check by role field
    if user.get('role') == 'admin':
        return True
        
    return False

def admin_required(f):
    """
    Decorator to restrict access to admin users only
    
    Usage:
        @admin_required
        def admin_only_route():
            # Only admins can access this
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            return redirect(url_for('static.login'))
        
        current_user = get_current_user()
        if not current_user or not is_admin(current_user):
            return redirect(url_for('article.home'))
        
        return f(*args, **kwargs)
    
    return decorated_function

def maybe_redirect_admin(user):
    """
    Helper function to redirect admin users to the admin dashboard
    when they access the homepage
    
    Args:
        user (dict): User data dictionary
    
    Returns:
        Flask redirect or None if no redirect needed
    """
    if user and is_admin(user):
        return redirect(url_for('admin.admin_dashboard'))
    
    return None