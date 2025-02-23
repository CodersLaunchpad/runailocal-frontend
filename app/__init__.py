from flask import Flask
from flask_mongoengine import MongoEngine
from flask_login import LoginManager

db = MongoEngine()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'your-secret-key'  # Change this in production
    app.config['MONGODB_SETTINGS'] = {
        'db': 'blog_db',
        'host': 'localhost',
        'port': 27017
    }

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    from .models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.objects(id=user_id).first()

    from .auth import auth as auth_blueprint
    from .main import main as main_blueprint
    from .admin import admin as admin_blueprint

    app.register_blueprint(auth_blueprint)
    app.register_blueprint(main_blueprint)
    app.register_blueprint(admin_blueprint)

    return app

# app/models.py
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from mongoengine import Document, StringField, BooleanField, DateTimeField, ReferenceField, ListField, CASCADE

class User(UserMixin, Document):
    meta = {'collection': 'users'}
    username = StringField(required=True, unique=True, max_length=64)
    email = StringField(required=True, unique=True, max_length=120)
    password_hash = StringField(required=True)
    is_admin = BooleanField(default=False)
    following = ListField(ReferenceField('User'))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def follow(self, user):
        if user not in self.following:
            self.following.append(user)
            self.save()

    def unfollow(self, user):
        if user in self.following:
            self.following.remove(user)
            self.save()

    def is_following(self, user):
        return user in self.following

class Article(Document):
    meta = {'collection': 'articles'}
    title = StringField(required=True, max_length=200)
    content = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    is_approved = BooleanField(default=False)
    image_url = StringField(max_length=200)
    video_embed = StringField(max_length=500)
    author = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)

class Comment(Document):
    meta = {'collection': 'comments'}
    content = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)
    author = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
    article = ReferenceField(Article, required=True, reverse_delete_rule=CASCADE)

class Message(Document):
    meta = {'collection': 'messages'}
    content = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)
    sender = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
    recipient = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
