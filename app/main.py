# app/main.py
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from .models import Article, Comment, User, Message
from werkzeug.utils import secure_filename
import os
from .__init__ import db

main = Blueprint('main', __name__)

@main.route('/')
def index():
    articles = Article.query.filter_by(is_approved=True).order_by(Article.created_at.desc()).all()
    return render_template('main/index.html', articles=articles)

@main.route('/article/<int:id>')
def article(id):
    article = Article.query.get_or_404(id)
    return render_template('main/article.html', article=article)

@main.route('/submit-article', methods=['GET', 'POST'])
@login_required
def submit_article():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        video_embed = request.form.get('video_embed')
        
        article = Article(title=title, content=content, 
                        author_id=current_user.id,
                        video_embed=video_embed)
        
        if 'image' in request.files:
            file = request.files['image']
            if file:
                filename = secure_filename(file.filename)
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                article.image_url = filename
        
        db.session.add(article)
        db.session.commit()
        flash('Article submitted for approval')
        return redirect(url_for('main.index'))
    return render_template('main/submit_article.html')

@main.route('/article/<int:id>/comment', methods=['POST'])
@login_required
def comment(id):
    content = request.form.get('content')
    article = Article.query.get_or_404(id)
    comment = Comment(content=content, article=article, author=current_user)
    db.session.add(comment)
    db.session.commit()
    return redirect(url_for('main.article', id=id))

@main.route('/messages')
@login_required
def messages():
    received = Message.query.filter_by(recipient_id=current_user.id).all()
    sent = Message.query.filter_by(sender_id=current_user.id).all()
    return render_template('main/messages.html', received=received, sent=sent)

@main.route('/send-message/<int:recipient_id>', methods=['GET', 'POST'])
@login_required
def send_message(recipient_id):
    if request.method == 'POST':
        content = request.form.get('content')
        message = Message(content=content, 
                         sender_id=current_user.id,
                         recipient_id=recipient_id)
        db.session.add(message)
        db.session.commit()
        flash('Message sent')
        return redirect(url_for('main.messages'))
    recipient = User.query.get_or_404(recipient_id)
    return render_template('main/send_message.html', recipient=recipient)

@main.route('/follow/<int:user_id>')
@login_required
def follow(user_id):
    user_to_follow = User.query.get_or_404(user_id)
    if user_to_follow != current_user:
        current_user.following.append(user_to_follow)
        db.session.commit()
    return redirect(url_for('main.profile', user_id=user_id))
