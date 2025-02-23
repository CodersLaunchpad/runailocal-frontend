# app/admin.py
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from .models import Article, User
from .__init__ import db


admin = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin.route('/admin/dashboard')
@login_required
@admin_required
def dashboard():
    pending_articles = Article.query.filter_by(is_approved=False).all()
    users = User.query.all()
    return render_template('admin/dashboard.html', 
                         pending_articles=pending_articles,
                         users=users)

@admin.route('/admin/approve/<int:article_id>')
@login_required
@admin_required
def approve_article(article_id):
    article = Article.query.get_or_404(article_id)
    article.is_approved = True
    db.session.commit()
    flash('Article approved')
    return redirect(url_for('admin.dashboard'))

@admin.route('/admin/edit-article/<int:article_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_article(article_id):
    article = Article.query.get_or_404(article_id)
    if request.method == 'POST':
        article.title = request.form.get('title')
        article.content = request.form.get('content')
        article.video_embed = request.form.get('video_embed')
        db.session.commit()
        flash('Article updated')
        return redirect(url_for('main.article', id=article_id))
    return render_template('admin/edit_article.html', article=article)

@admin.route('/admin/delete-article/<int:article_id>')
@login_required
@admin_required
def delete_article(article_id):
    article = Article.query.get_or_404(article_id)
    db.session.delete(article)
    db.session.commit()
    flash('Article deleted')
    return redirect(url_for('admin.dashboard'))

@admin.route('/admin/edit-user/<int:user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.username = request.form.get('username')
        user.email = request.form.get('email')
        user.is_admin = 'is_admin' in request.form
        db.session.commit()
        flash('User updated')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/edit_user.html', user=user)

@admin.route('/admin/delete-user/<int:user_id>')
@login_required
@admin_required
def delete_user(user_id):
    if user_id == current_user.id:
        flash('Cannot delete your own account')
        return redirect(url_for('admin.dashboard'))
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted')
    return redirect(url_for('admin.dashboard'))
