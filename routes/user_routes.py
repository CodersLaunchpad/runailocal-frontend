from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import data_store
from utils import is_logged_in, get_current_user

user_blueprint = Blueprint('user', __name__)

@user_blueprint.route('/profile')
def profile():
    """View the current user's profile"""
    if not is_logged_in():
        return redirect(url_for('static.login'))
    
    user_id = session['user_id']
    user = data_store.get_user_by_id(user_id)
    
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('article.home'))
    
    # Get user's articles
    user_articles = [a for a in data_store.articles if a["author_id"] == user_id]
    user_articles = sorted(user_articles, key=lambda x: x["date"], reverse=True)
    enriched_articles = data_store.enrich_articles(user_articles)
    
    # Get bookmarked articles
    bookmarked_articles = data_store.get_bookmarks_by_user(user_id)
    bookmarked_articles = data_store.enrich_articles(bookmarked_articles)
    
    return render_template(
        'profile.html',
        user=user,
        user_articles=enriched_articles,
        bookmarked_articles=bookmarked_articles,
        is_own_profile=True,
        current_user=user
    )

@user_blueprint.route('/profile/<int:user_id>')
def view_profile(user_id):
    """View another user's profile"""
    user = data_store.get_user_by_id(user_id)
    
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('article.home'))
    
    # Get user's articles
    user_articles = [a for a in data_store.articles if a["author_id"] == user_id]
    user_articles = sorted(user_articles, key=lambda x: x["date"], reverse=True)
    enriched_articles = data_store.enrich_articles(user_articles)
    
    # Check if current user is following this user
    is_following = False
    is_own_profile = False
    
    if is_logged_in():
        current_user_id = session['user_id']
        is_own_profile = current_user_id == user_id
        
        # Check if following
        is_following = data_store.is_user_following_author(current_user_id, user_id)
    
    return render_template(
        'profile.html',
        user=user,
        user_articles=enriched_articles,
        bookmarked_articles=[],
        is_following=is_following,
        is_own_profile=is_own_profile,
        current_user=get_current_user()
    )

@user_blueprint.route('/author/<int:author_id>')
def author(author_id):
    author = data_store.get_user_by_id(author_id)
    if not author:
        return render_template('404.html'), 404
    
    # Get articles by this author
    author_articles = [a for a in data_store.articles if a["author_id"] == author_id]
    enriched_articles = data_store.enrich_articles(author_articles)
    
    # Check if current user is following this author
    is_following = False
    if is_logged_in():
        is_following = data_store.is_user_following_author(session['user_id'], author_id)
    
    return render_template(
        'author.html', 
        author=author, 
        articles=enriched_articles,
        is_following=is_following,
        current_user=get_current_user()
    )

@user_blueprint.route('/settings', methods=['GET', 'POST'])
def settings():
    if not is_logged_in():
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        # Update user settings
        user_id = session['user_id']
        user = data_store.get_user_by_id(user_id)
        
        if user:
            # Update basic info
            user['name'] = request.form.get('name', user['name'])
            user['email'] = request.form.get('email', user['email'])
            user['profile_picture'] = request.form.get('profile_picture', user['profile_picture'])
            
            # Handle password update
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            if current_password and new_password and confirm_password:
                if current_password == user['password'] and new_password == confirm_password:
                    user['password'] = new_password
                    flash('Password updated successfully', 'success')
                else:
                    flash('Password update failed. Please check your entries.', 'error')
            
            flash('Profile updated successfully', 'success')
            return redirect(url_for('user.profile'))
    
    return render_template('settings.html', user=get_current_user())

@user_blueprint.route('/update_settings', methods=['POST'])
def update_settings():
    # This route is handled by the settings route, but we're adding it
    # for consistency with the form action in the template
    return redirect(url_for('user.settings'))

@user_blueprint.route('/writers')
def writers():
    # Get users who have written articles
    writers = [user for user in data_store.users if any(article["author_id"] == user["id"] for article in data_store.articles)]
    
    return render_template('writers.html', writers=writers)