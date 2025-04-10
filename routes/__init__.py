from routes.article_routes import article_blueprint
from routes.user_routes import user_blueprint
from routes.category_routes import category_blueprint
from routes.api_routes import api_blueprint
from routes.auth_routes import auth_blueprint
from routes.dummy_routes import dummy_blueprint
from routes.static_routes import static_blueprint
from routes.admin_routes import admin_blueprint
from routes.file_route import file_blueprint
from routes.comments_routes import comment_blueprint
from routes.backup_routes import backup_bp
from routes.message_routes import message_bp

__all__ = [
    'article_blueprint',
    'user_blueprint',
    'category_blueprint',
    'api_blueprint',
    'auth_blueprint',
    'dummy_blueprint',
    'static_blueprint',
    'admin_blueprint',
    'file_blueprint',
    'comment_blueprint',
    'backup_bp',
    'message_bp'
]