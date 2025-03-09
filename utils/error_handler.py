import logging
import functools
import traceback
from flask import flash, redirect, url_for, render_template, current_app, session
import requests
from werkzeug.exceptions import HTTPException

# Set up logger
logger = logging.getLogger(__name__)

def handle_route_errors(fallback_route='article.home', critical_for_page=True):
    """
    Decorator for API-dependent routes to handle various error scenarios.
    
    Parameters:
    - fallback_route: The route to redirect to if there's an error and redirection is appropriate
    - critical_for_page: If True, any error will cause a redirect or error page. 
                         If False, errors will be logged but function execution will continue.
    
    Usage:
        @handle_route_errors(fallback_route='article.home')
        def my_route():
            # Your route code here
            response = requests.get(api_url)
            # No need for try/except - the decorator handles errors
    """
    def decorator(view_func):
        @functools.wraps(view_func)
        def wrapped_view(*args, **kwargs):
            try:
                return view_func(*args, **kwargs)
                
            except requests.exceptions.ConnectionError:
                message = "Our servers are currently unavailable. Please try again later."
                if critical_for_page:
                    logger.error(f"Connection error in {view_func.__name__}: {message}")
                    flash(message, 'error')
                    return redirect(url_for(fallback_route))
                else:
                    logger.warning(f"Non-critical connection error in {view_func.__name__}: {message}")
                    # Return None so the calling function knows there was an error but can continue
                    return None
                    
            except requests.exceptions.Timeout:
                message = "The request took too long to process. Please try again later."
                if critical_for_page:
                    logger.error(f"Timeout error in {view_func.__name__}: {message}")
                    flash(message, 'error')
                    return redirect(url_for(fallback_route))
                else:
                    logger.warning(f"Non-critical timeout error in {view_func.__name__}: {message}")
                    return None
                    
            except requests.exceptions.RequestException as e:
                message = "There was a problem connecting to our servers. Please try again later."
                if critical_for_page:
                    logger.error(f"Request error in {view_func.__name__}: {str(e)}")
                    flash(message, 'error')
                    return redirect(url_for(fallback_route))
                else:
                    logger.warning(f"Non-critical request error in {view_func.__name__}: {str(e)}")
                    return None
                    
            except HTTPException as e:
                # Handle HTTP exceptions (like 404, 403, etc.)
                logger.error(f"HTTP error in {view_func.__name__}: {str(e)}")
                return render_template(f'{e.code}.html', 
                                      current_user=None, 
                                      error=e), e.code
                
            except Exception as e:
                # Catch-all for any other unexpected errors
                error_traceback = traceback.format_exc()
                logger.error(f"Unexpected error in {view_func.__name__}: {str(e)}\n{error_traceback}")
                
                if critical_for_page:
                    flash("An unexpected error occurred. Our team has been notified.", 'error')
                    
                    # In development, show more details
                    if current_app.debug:
                        return render_template('500.html', 
                                              current_user=None,
                                              error=e,
                                              traceback=error_traceback), 500
                    else:
                        return render_template('500.html', current_user=None), 500
                else:
                    # Non-critical errors shouldn't crash the page
                    return None
                    
        return wrapped_view
    return decorator

def api_call(func):
    """
    Decorator for making API calls with proper error handling.
    This can be used for non-critical API calls within a route.
    
    Usage:
        @api_call
        def get_related_articles(article_id, headers):
            url = f"{settings.API_URL}/articles/related/{article_id}"
            return requests.get(url, headers=headers, timeout=5)
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except requests.exceptions.RequestException as e:
            logger.warning(f"API call error in {func.__name__}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in API call {func.__name__}: {str(e)}")
            return None
    return wrapper

# Helper function for making API requests with automatic error handling
def safe_api_request(url, method='get', timeout=5, critical=False, **kwargs):
    """
    Make an API request with proper error handling.
    
    Parameters:
    - url: The API endpoint URL
    - method: HTTP method ('get', 'post', etc.)
    - timeout: Request timeout in seconds
    - critical: If True, raises exceptions on errors. If False, returns None on errors.
    - **kwargs: Any additional arguments to pass to the requests function
    
    Returns:
    - Response object on success
    - None on failure (if critical=False)
    - Raises exception on failure (if critical=True)
    
    Usage:
        response = safe_api_request(
            f"{settings.API_URL}/articles/{article_id}", 
            headers=headers,
            timeout=10
        )
        if response:
            data = response.json()
            # Process data...
    """
    try:
        # Add timeout parameter to kwargs
        kwargs['timeout'] = timeout
        
        # Get the appropriate request method
        request_method = getattr(requests, method.lower())
        
        # Make the request
        response = request_method(url, **kwargs)
        
        # Check for HTTP errors
        response.raise_for_status()
        
        return response
        
    except requests.exceptions.RequestException as e:
        if critical:
            raise
        logger.warning(f"API request failed for {url}: {str(e)}")
        return None
    except Exception as e:
        if critical:
            raise
        logger.error(f"Unexpected error in API request to {url}: {str(e)}")
        return None