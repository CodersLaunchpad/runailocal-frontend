from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from mongoengine import Document, StringField, BooleanField, DateTimeField, ReferenceField, ListField, CASCADE

class User(UserMixin, Document):
    meta = {'collection': 'users'}
    username = StringField(required=True, unique=True, max_length=64)
    email = StringField(required=True, unique=True, max_length=120)
    password_hash = StringField(required=True, max_length=128)
    is_admin = BooleanField(default=False)
    created_at = DateTimeField(default=datetime.utcnow)
    
    articles = ListField(ReferenceField('Article', reverse_delete_rule=CASCADE))
    comments = ListField(ReferenceField('Comment', reverse_delete_rule=CASCADE))
    messages_sent = ListField(ReferenceField('Message', reverse_delete_rule=CASCADE))
    messages_received = ListField(ReferenceField('Message', reverse_delete_rule=CASCADE))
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
    
    def __repr__(self):
        return f'<User {self.username}>'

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
    comments = ListField(ReferenceField('Comment', reverse_delete_rule=CASCADE))
    
    def __repr__(self):
        return f'<Article {self.title}>'

class Comment(Document):
    meta = {'collection': 'comments'}
    content = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)
    author = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
    article = ReferenceField(Article, required=True, reverse_delete_rule=CASCADE)
    
    def __repr__(self):
        return f'<Comment by {self.author.username} on {self.article.title}>'

class Message(Document):
    meta = {'collection': 'messages'}
    content = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)
    read_at = DateTimeField()
    sender = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
    recipient = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
    
    def __repr__(self):
        return f'<Message from {self.sender.username} to {self.recipient.username}>'