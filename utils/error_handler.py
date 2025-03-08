import logging
import traceback
from flask import flash, redirect, url_for, render_template, current_app

# Set up logger
logger = logging.getLogger(__name__)

def handle_error(e, message=None, error_type=None, redirect_url=None, show_to_user=True, status_code=None):
    """
    Centralized error handling function for the application.
    
    Args:
        e (Exception): The exception that was raised
        message (str, optional): Custom message to display to the user
        error_type (str, optional): Type of error (e.g., 'auth', 'api', 'db')
        redirect_url (str, optional): URL to redirect to after handling error
        show_to_user (bool): Whether to show error to the user via flash message
        status_code (int, optional): HTTP status code to return
        
    Returns:
        Response: Either a redirect response or a rendered error template
    """
    # Get the traceback
    error_traceback = traceback.format_exc()
    
    # Generate a default user-friendly message if none provided
    if not message:
        if hasattr(e, 'description'):
            message = e.description
        else:
            message = "An unexpected error occurred. Our team has been notified."
    
    # Log the error with complete traceback and context
    error_details = {
        'error_type': error_type or 'uncategorized',
        'error_message': str(e),
        'traceback': error_traceback
    }
    
    logger.error(f"Application error: {message}", exc_info=True, extra=error_details)
    
    # Show error to user if specified
    if show_to_user:
        flash(message, 'error')
    
    # Redirect if URL provided
    if redirect_url:
        return redirect(redirect_url)
    
    # Otherwise render the appropriate error page based on status code
    if status_code == 404:
        return render_template('404.html', current_user=None), 404
    else:
        # Include debug information in development mode
        if current_app.debug:
            return render_template('500.html', 
                                  current_user=None, 
                                  error=e, 
                                  traceback=error_traceback), status_code or 500
        else:
            # Default to 500 error in production (no debug info)
            return render_template('500.html', current_user=None), status_code or 500