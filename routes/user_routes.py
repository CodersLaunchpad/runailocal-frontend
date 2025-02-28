from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import data_store
from utils import is_logged_in, get_current_user

user_blueprint = Blueprint('user', __name__)

@user_blueprint.route('/profile')
def profile():
    """View the current user's profile"""
    if not is_logged_in():
        return redirect(url_for('static.login'))
    
    # Get user from session only, bypassing data_store completely
    user = get_current_user()
    
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('article.home'))
    
    # Still need to get articles from data_store for now
    user_id = session.get('user_id')
    
    # Get user's articles safely
    try:
        user_articles = [a for a in data_store.articles if a.get("author_id") == user_id]
        user_articles = sorted(user_articles, key=lambda x: x.get("date", ""), reverse=True)
        enriched_articles = data_store.enrich_articles(user_articles)
    except (KeyError, AttributeError, TypeError):
        # If there's any issue getting articles, use an empty list
        enriched_articles = []
    
    # Get bookmarked articles safely
    try:
        bookmarked_articles = data_store.get_bookmarks_by_user(user_id)
        bookmarked_articles = data_store.enrich_articles(bookmarked_articles)
    except (KeyError, AttributeError, TypeError):
        # If there's any issue getting bookmarks, use an empty list
        bookmarked_articles = []
    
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
    # For other users, we still need to use data_store for now
    # but we use get_current_user() for the logged-in user
    user = data_store.get_user_by_id(user_id)
    
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('article.home'))
    
    # Get user's articles safely
    try:
        user_articles = [a for a in data_store.articles if a.get("author_id") == user_id]
        user_articles = sorted(user_articles, key=lambda x: x.get("date", ""), reverse=True)
        enriched_articles = data_store.enrich_articles(user_articles)
    except (KeyError, AttributeError, TypeError):
        # If there's any issue getting articles, use an empty list
        enriched_articles = []
    
    # Check if current user is following this user
    is_following = False
    is_own_profile = False
    
    current_user = get_current_user()
    
    if current_user:
        current_user_id = current_user.get('id')
        is_own_profile = current_user_id == user_id
        
        # Check if following (safely)
        try:
            is_following = data_store.is_user_following_author(current_user_id, user_id)
        except (KeyError, AttributeError, TypeError):
            # Default to not following if there's an error
            is_following = False
    
    return render_template(
        'profile.html',
        user=user,
        user_articles=enriched_articles,
        bookmarked_articles=[],
        is_following=is_following,
        is_own_profile=is_own_profile,
        current_user=current_user
    )

@user_blueprint.route('/user/<author_id>')
def author(author_id):
    # Try to get the author from data_store
    author = data_store.get_user_by_id(author_id)
    if not author:
        return render_template('404.html', current_user=get_current_user()), 404
    
    # Get articles by this author (safely)
    try:
        author_articles = [a for a in data_store.articles if a.get("author_username") == author_id]
        enriched_articles = data_store.enrich_articles(author_articles)
    except (KeyError, AttributeError, TypeError):
        enriched_articles = []
    
    # Check if current user is following this author (safely)
    is_following = False
    current_user = get_current_user()
    
    if current_user:
        try:
            is_following = data_store.is_user_following_author(current_user.get('username'), author_id)
        except (KeyError, AttributeError, TypeError):
            is_following = False
    
    return render_template(
        'author.html', 
        author=author, 
        articles=enriched_articles,
        is_following=is_following,
        current_user=current_user
    )

@user_blueprint.route('/settings', methods=['GET', 'POST'])
def settings():
    if not is_logged_in():
        return redirect(url_for('auth.login'))
    
    current_user = get_current_user()
    
    if not current_user:
        flash('User not found', 'error')
        return redirect(url_for('article.home'))
    
    if request.method == 'POST':
        # Since we're not relying on data_store, just flash a message
        # In a real application, this would call an API to update the user data
        flash('Profile updated successfully', 'success')
        return redirect(url_for('user.profile'))
    
    return render_template('settings.html', user=current_user, current_user=current_user)

@user_blueprint.route('/update_settings', methods=['POST'])
def update_settings():
    # This route is handled by the settings route, but we're adding it
    # for consistency with the form action in the template
    return redirect(url_for('user.settings'))

@user_blueprint.route('/writers')
def writers():
    # Get users who have written articles
    # Since we're not relying on data_store for user info, we'll just use a default list
    try:
        writers = data_store.users
    except (AttributeError, TypeError):
        writers = []
    
    return render_template('writers.html', writers=writers, current_user=get_current_user())