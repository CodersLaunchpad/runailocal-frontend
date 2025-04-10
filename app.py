from flask import Flask, render_template
from flask_session import Session
from settings import settings
from datetime import datetime
import os
from utils.helpers import get_current_user


# from routes import dummy_blueprint, auth_blueprint
from routes import (
    article_blueprint, 
    user_blueprint, 
    category_blueprint, 
    api_blueprint, 
    auth_blueprint, 
    dummy_blueprint,
    static_blueprint,
    admin_blueprint,
    file_blueprint,
    comment_blueprint,
    backup_bp,
    message_bp
)

def page_not_found(e):
    """Custom 404 error handler"""
    return render_template('404.html', current_user=get_current_user()), 404

def server_error(e):
    """Custom 500 error handler"""
    # In debug mode, pass the error and traceback to the template
    if app.debug:
        import traceback
        return render_template('500.html', 
                              current_user=get_current_user(), 
                              error=e, 
                              traceback=traceback.format_exc()), 500
    # In production, just render the template without error details
    return render_template('500.html', current_user=get_current_user()), 500

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'your-secret-key')

    app.config['SESSION_TYPE'] = 'filesystem'  # Store sessions on disk
    app.config['SESSION_FILE_DIR'] = '/tmp/flask_session'  # Directory to store session files
    app.config['SESSION_PERMANENT'] = True  # Make sessions permanent
    app.config['SESSION_USE_SIGNER'] = True  # Adds a cryptographic signer

    # Configure upload settings
    app.config['UPLOAD_FOLDER'] = '/tmp/flask_uploads'
    app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max
    app.config['MAX_CONTENT_PATH'] = None  # No path length limit
    app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0  # Disable caching for uploads
    Session(app)  # Initialize the extension
    
    # Register all blueprints
    app.register_blueprint(article_blueprint, url_prefix='')
    app.register_blueprint(user_blueprint, url_prefix='')
    app.register_blueprint(category_blueprint, url_prefix='')
    app.register_blueprint(api_blueprint, url_prefix='')
    app.register_blueprint(auth_blueprint, url_prefix='')
    app.register_blueprint(dummy_blueprint, url_prefix='')
    app.register_blueprint(static_blueprint, url_prefix='')
    app.register_blueprint(admin_blueprint, url_prefix='')
    app.register_blueprint(file_blueprint, url_prefix='')
    app.register_blueprint(comment_blueprint, url_prefix='')
    app.register_blueprint(backup_bp, url_prefix='')
    app.register_blueprint(message_bp, url_prefix='')
    # Register error handlers
    app.register_error_handler(404, page_not_found)
    app.register_error_handler(500, server_error)

    def load_datetime(value):
        """Convert a string into a Python datetime object."""
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%f")

    app.jinja_env.filters['load_datetime'] = load_datetime
    app.jinja_env.filters['strftime'] = lambda dt, fmt: dt.strftime(fmt)
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=settings.FLASK_DEBUG, port=5050)