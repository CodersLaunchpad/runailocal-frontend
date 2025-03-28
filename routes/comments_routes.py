import base64
import re
from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, flash, current_app
from datetime import datetime
from .auth_routes import token_required
from utils import safe_api_request, handle_route_errors, is_logged_in, get_current_user
import requests
import re
from settings import settings

comment_blueprint = Blueprint('comment', __name__)

@comment_blueprint.route('/post_comment/<article_id>', methods=['POST'])
@token_required
def post_comment(article_id):
    """API endpoint to post a comment on an article"""
    
    content = request.form.get('comment_content')
    parent_id = request.form.get('parent_id')  # Optional parent comment ID for replies
    
    if not content:
        flash('Comment content is required', 'error')
        return redirect(url_for('article.article', article_id=article_id, article_category=request.form.get('article_category')))
    
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            flash('Your session has expired. Please log in again.', 'error')
            return redirect(url_for('article.article', article_id=article_id, article_category=request.form.get('article_category')))
        
        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Prepare request body
        payload = {
            'text': content,
            'article_id': article_id
        }
        
        # Add parent_comment_id if it exists
        if parent_id:
            payload['parent_comment_id'] = parent_id
        
        # Make request to backend API
        response = requests.post(
            f"{settings.API_URL}/comments/",
            json=payload,
            headers=headers
        )
        
        # Check response from backend - consider both 201 and 200 as success
        if response.status_code in [200, 201]:
            flash('Comment posted successfully!', 'success')
        else:
            # Handle API error response
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            error_message = error_data.get('detail', 'Failed to post comment')
            print(f"API Error Response: {error_data}")  # Add logging for debugging
            flash(f"Error posting comment: {error_message}", 'error')
    
    except requests.RequestException as e:
        # Handle network or request errors
        print(f"Network Error: {str(e)}")  # Add logging for debugging
        flash(f'Network error: {str(e)}', 'error')
    except Exception as e:
        # Handle any other unexpected errors
        print(f"Unexpected Error: {str(e)}")  # Add logging for debugging
        flash(f'Unexpected error: {str(e)}', 'error')
    
    return redirect(url_for('article.article', article_id=article_id, article_category=request.form.get('article_category')))

@comment_blueprint.route('/update-comment/<article_category>/<article_slug>/<comment_id>', methods=['POST'])
@token_required
def update_comment(article_category, article_slug, comment_id):
    """API endpoint to update a comment"""
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            flash('Your session has expired. Please log in again.', 'error')
            return redirect(url_for('article.article', article_id=article_slug, article_category=article_category))

        # Get JSON data from request
        data = request.get_json()
        text = data.get('text')
        
        if not text:
            flash('Comment text cannot be empty', 'error')
            return redirect(url_for('article.article', article_id=article_slug, article_category=article_category))

        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }     

        # Make request to backend API
        response = requests.put(
            f"{settings.API_URL}/comments/{article_slug}/{comment_id}?text={text}",
            headers=headers
        )   

        # Check response from backend - consider both 200 and 204 as success
        if response.status_code in [200, 204]:
            flash('Comment updated successfully!', 'success')
        else:
            # Handle API error response 
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            error_message = error_data.get('detail', 'Failed to update comment')
            print(f"API Error Response: {error_data}")  # Add logging for debugging
            flash(f"Error updating comment: {error_message}", 'error')

    except requests.RequestException as e:  
        # Handle network or request errors
        print(f"Network Error: {str(e)}")  # Add logging for debugging
        flash(f'Network error: {str(e)}', 'error')
    except Exception as e:
        # Handle any other unexpected errors
        print(f"Unexpected Error: {str(e)}")  # Add logging for debugging
        flash(f'Unexpected error: {str(e)}', 'error')

    return redirect(url_for('article.article', article_id=article_slug, article_category=article_category))

@comment_blueprint.route('/delete-comment/<article_category>/<article_slug>/<comment_id>', methods=['POST'])
@token_required
def delete_comment(article_category, article_slug, comment_id):
    """API endpoint to delete a comment"""
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            flash('Your session has expired. Please log in again.', 'error')
            return redirect(url_for('article.article', article_id=article_slug, article_category=article_category))

        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }     

        # Make request to backend API
        response = requests.delete(
            f"{settings.API_URL}/comments/{article_slug}/{comment_id}",
            headers=headers
        )   

        # Check response from backend - consider both 200 and 204 as success
        if response.status_code in [200, 204]:
            flash('Comment deleted successfully!', 'success')
        else:
            # Handle API error response 
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            error_message = error_data.get('detail', 'Failed to delete comment')
            print(f"API Error Response: {error_data}")  # Add logging for debugging
            flash(f"Error deleting comment: {error_message}", 'error')

    except requests.RequestException as e:  
        # Handle network or request errors
        print(f"Network Error: {str(e)}")  # Add logging for debugging
        flash(f'Network error: {str(e)}', 'error')
    except Exception as e:
        # Handle any other unexpected errors
        print(f"Unexpected Error: {str(e)}")  # Add logging for debugging
        flash(f'Unexpected error: {str(e)}', 'error')

    return redirect(url_for('article.article', article_id=article_slug, article_category=article_category))


