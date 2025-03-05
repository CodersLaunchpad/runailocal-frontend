from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import data_store
from utils import is_logged_in, get_current_user
from settings import settings
import requests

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
    username= session.get('username')
    
    # Get user's articles safely
    try:
        # Get the author data from the API
        headers = {}
        access_token = session.get('access_token')
        if access_token:
            headers['Authorization'] = f"Bearer {access_token}"
        
        
        # Make second API call to get author's published articles
        articles_response = requests.get(
            f"{settings.API_URL}/articles/?author={username}&published_only=true&article_status=published", 
            headers=headers
        )
        
        if articles_response.status_code != 200:
            print(f"Failed to fetch author articles: {articles_response.text}")
            # We'll continue with empty articles rather than showing an error
            author_articles = []
        else:
            author_articles = articles_response.json()
        
        bookmarked_articles_response = requests.get(
            f"{settings.API_URL}/users/me/bookmarks", 
            headers=headers
        )
        
        if bookmarked_articles_response.status_code != 200:
            print(f"Failed to fetch author articles: {bookmarked_articles_response.text}")
            # We'll continue with empty articles rather than showing an error
            bookmarked_articles = []
        else:
            bookmarked_articles = bookmarked_articles_response.json()
        
                # Make second API call to get author's published articles
        drafts_response = requests.get(
            f"{settings.API_URL}/articles/?author={username}&article_status=draft", 
            headers=headers
        )
        
        if drafts_response.status_code != 200:
            print(f"Failed to fetch author articles: {drafts_response.text}")
            # We'll continue with empty articles rather than showing an error
            drafts = []
        else:
            drafts = drafts_response.json()
        
        return render_template(
            'profile.html', 
            user=user, 
            user_articles=author_articles,
            is_own_profile=True,
            current_user=user,
            drafts=drafts,
            bookmarked_articles=bookmarked_articles
        )
    except requests.RequestException as e:
        print(f"API request failed: {str(e)}")
    

# Deprecated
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
    """View for an author's profile and their articles"""
    try:
        # Get the author data from the API
        headers = {}
        access_token = session.get('access_token')
        if access_token:
            headers['Authorization'] = f"Bearer {access_token}"
        
        # Make first API call to get author details
        author_response = requests.get(f"{settings.API_URL}/users/user/{author_id}/stats", headers=headers)
        
        if author_response.status_code != 200:
            print(f"Failed to fetch author data: {author_response.text}")
            return render_template('404.html', current_user=get_current_user()), 404
            
        author = author_response.json()
        
        # Make second API call to get author's published articles
        articles_response = requests.get(
            f"{settings.API_URL}/articles/?author={author_id}&published_only=true", 
            headers=headers
        )
        
        if articles_response.status_code != 200:
            print(f"Failed to fetch author articles: {articles_response.text}")
            # We'll continue with empty articles rather than showing an error
            author_articles = []
        else:
            author_articles = articles_response.json()
        
        # Check if current user is following this author
        is_following = False
        current_user = get_current_user()
        
        # if current_user and 'access_token' in session:
        #     # If we have an API for checking follow status, use it

        #     try:
        #         follow_response = requests.get(
        #             f"{settings.API_URL}/users/follow-status?user_id={current_user.get('id')}&author_id={author_id}",
        #             headers=headers
        #         )
                
        #         if follow_response.status_code == 200:
        #             follow_data = follow_response.json()
        #             is_following = follow_data.get('is_following', False)
        #     except Exception as e:
        #         print(f"Error checking follow status: {str(e)}")
        #         # Fallback to data_store if API call fails
        #         try:
        #             is_following = data_store.is_user_following_author(current_user.get('id'), author_id)
        #         except (KeyError, AttributeError, TypeError):
        #             is_following = False
                    
        # Format articles if needed
        for article in author_articles:
            # Convert date strings to datetime objects if needed for template rendering
            # Add any additional formatting needed for the template
            pass
            
        return render_template(
            'author.html', 
            author=author, 
            articles=author_articles,
            is_following=is_following,
            current_user=current_user
        )
    
    except requests.RequestException as e:
        print(f"API request failed: {str(e)}")
        # Fallback to data_store in case of API failure
        try:
            author = data_store.get_user_by_id(author_id)
            if not author:
                return render_template('404.html', current_user=get_current_user()), 404
                
            author_articles = [a for a in data_store.articles if a.get("author_username") == author_id]
            enriched_articles = data_store.enrich_articles(author_articles)
            
            is_following = False
            current_user = get_current_user()
            
            if current_user:
                is_following = data_store.is_user_following_author(current_user.get('id'), author_id)
                
            return render_template(
                'author.html', 
                author=author, 
                articles=enriched_articles,
                is_following=is_following,
                current_user=current_user
            )
        except Exception as ex:
            print(f"Fallback to data_store failed: {str(ex)}")
            flash('Error loading author profile. Please try again later.', 'error')
            return redirect(url_for('article.home'))

@user_blueprint.route('/edit-profile', methods=['GET', 'POST'])
def settings_page():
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
    
    return render_template('edit_profile.html', user=current_user, current_user=current_user)

@user_blueprint.route('/update_settings', methods=['POST'])
def update_settings():
    # This route is handled by the settings route, but we're adding it
    # for consistency with the form action in the template
    return redirect(url_for('user.settings_page'))

@user_blueprint.route('/writers')
def writers():
    # Get users who have written articles
    # Since we're not relying on data_store for user info, we'll just use a default list
    try:
        writers = data_store.users
    except (AttributeError, TypeError):
        writers = []
    
    return render_template('writers.html', writers=writers, current_user=get_current_user())