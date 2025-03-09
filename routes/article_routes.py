import base64
import re
from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, flash, current_app
from datetime import datetime

import requests
from models import data_store
from utils import is_logged_in, get_current_user
from utils.admin_helper import maybe_redirect_admin
import re
from settings import settings

article_blueprint = Blueprint('article', __name__)

# Simple slug function if you don't want to install python-slugify
def slugify(text):
    # Convert to lowercase
    text = text.lower()
    # Replace spaces with hyphens
    text = re.sub(r'\s+', '-', text)
    # Remove non-word characters (but keep hyphens)
    text = re.sub(r'[^\w\-]', '', text)
    # Replace multiple hyphens with a single hyphen
    text = re.sub(r'\-+', '-', text)
    # Remove leading/trailing hyphens
    text = text.strip('-')
    return text

def is_admin(user):
    # If username is explicitly 'admin' or 'saif_r'
    if user and (user.get('username') in ['admin', 'asil_test']):
        return True
    # If the role field exists and is 'admin'
    if user and user.get('role') == 'admin':
        return True
    return False

@article_blueprint.route('/')
def home():
    """Home page view with conditional redirect for admins"""
    # Get current user info
    current_user = get_current_user()
    
    # Check if this is a normal user request or if we're being redirected from admin
    from_admin = request.args.get('from_admin', '0') == '1'
    
    # Get query parameters for filtering and pagination
    selected_category = request.args.get('category', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = 6  # Number of articles per page
    
    # Get featured articles for the slider
    featured_articles = data_store.enrich_articles(data_store.get_featured_articles())
    
    # Get popular articles
    popular_articles = data_store.enrich_articles(data_store.get_popular_articles())
    
    # Default articles from data store (will be used as fallback if API fails)
    local_articles = data_store.articles
    
    # Sort by date (newest first)
    local_articles = sorted(local_articles, key=lambda x: x["date"], reverse=True)
    
    # Enrich all articles with author and category information
    enriched_local_articles = data_store.enrich_articles(local_articles)
    
    # Get categories for the tab menu (just the names)
    categories = [category["name"] for category in data_store.categories]

    # Initialize all_articles with the local data as fallback
    all_articles = enriched_local_articles

    try:
        # API request to get articles
        headers = {
            'Content-Type': 'application/json',
        }

        access_token = session.get('access_token')
        if access_token:
            headers['Authorization'] = f'Bearer {access_token}'
            
        response = requests.get(f"{settings.API_URL}/articles/home/", headers=headers)
        
        if response.status_code == 200:
            # Update all_articles with the data from API
            all_articles = response.json()
            print("Successfully fetched articles from API")
        else:
            error_data = response.json()
            error_message = error_data.get('detail', 'Unknown error')
            print(f"Error fetching articles: {error_message}", "error")
                
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to API service: {str(e)}", "error")
    
    return render_template(
        "home.html",
        featured_articles=featured_articles,
        popular_articles=popular_articles,
        category_articles=enriched_local_articles,
        categories=categories,
        selected_category=selected_category,
        current_page=page,
        total_pages=1,  # This will be calculated client-side now
        current_user=current_user,  # Added missing comma here
        all_articles=all_articles  # This sends the API data to the template
    )

@article_blueprint.route('/category/<category_slug>')
def category_page(category_slug):
    try:
        # Set up headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        current_user = get_current_user()
        all_articles_url = f"{settings.API_URL}/articles/?category={category_slug}&article_status=published"
        related_response = requests.get(all_articles_url, headers=headers)
        category_name = category_slug.replace('-', ' ')
        if related_response.status_code == 200:
            all_articles = related_response.json()
        else:
            # If related articles can't be fetched, use an empty list
            all_articles = []

        return render_template(
            "category.html",
            category_name=category_name,
            current_user=current_user,  # Added missing comma here
            all_articles=all_articles
        )
    except requests.exceptions.RequestException as e:
        # Handle any request errors
        print(f"API request failed: {str(e)}")
        return render_template('404.html', current_user=current_user), 404

@article_blueprint.route('/search')
def search():
    """Full page search results view"""
    query = request.args.get('q', '')
    
    if not query or len(query) < 2:
        # Redirect to home if no query provided
        return redirect(url_for('article.home'))
    
    try:
        # Set up headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Add authorization if user is logged in
        if 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
        
        # Try to use backend API for search if available
        try:
            # This assumes the backend has a search endpoint
            response = requests.get(
                f"{settings.API_URL}/articles/search?q={query}", 
                headers=headers
            )
            
            if response.status_code == 200:
                search_results = response.json()
                return render_template(
                    'search_results.html',
                    query=query,
                    articles=search_results,
                    current_user=get_current_user()
                )
                
        except Exception as e:
            print(f"API search failed, falling back to local search: {str(e)}")
            # Continue to local search if API search fails
        
        # Fallback to local search in data_store
        search_results = data_store.search_articles(query)
        
        # Enrich articles with author and category info
        enriched_results = data_store.enrich_articles(search_results)
        
        # Check if user has bookmarked these articles
        if is_logged_in():
            user_id = session.get('user_id')
            bookmarked_articles = data_store.get_bookmarks_by_user(user_id)
            bookmarked_ids = [a.get('id') for a in bookmarked_articles]
            
            for article in enriched_results:
                article['is_bookmarked'] = article.get('id') in bookmarked_ids
        
        return render_template(
            'search_results.html',
            query=query,
            articles=enriched_results,
            current_user=get_current_user()
        )
        
    except Exception as e:
        print(f"Error during search: {str(e)}")
        # In case of error, show empty results
        return render_template(
            'search_results.html',
            query=query,
            articles=[],
            current_user=get_current_user()
        )
    

@article_blueprint.route('/article/<article_category>/<article_id>')
def article(article_id, article_category):
    """Render the article page with data fetched from the API."""
    current_user = get_current_user()
    is_bookmarked = False
    is_following = False
    
    try:
        # Set up headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Add authorization if user is logged in
        if current_user and 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
        
        # API URL for fetching article data
        api_url = f"{settings.API_URL}/articles/{article_id}?published_only=true&article_status=published"
        # print(f"Making API request to: {api_url}")
        
        # Fetch article data from API
        response = requests.get(api_url, headers=headers)
        
        # Log response for debugging
        # print(f"API Response Status: {response.status_code}")
        
        if response.status_code != 200:
            # If API request fails, log the error and render 404 page
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            error_message = error_data.get('detail', 'Unknown error')
            print(f"Error fetching article from API: {error_message}")
            return render_template('404.html', current_user=current_user), 404
            
        # Parse article data from API response
        article_data = response.json()
        
        # Format the article data based on expected structure in template
        enriched_article = article_data
        
        # If the user is logged in, check if they've bookmarked this article
        if is_logged_in():
            # Make API call to check bookmark status
            bookmark_url = f"{settings.API_URL}/users/bookmarks/check/{article_id}"
            bookmark_response = requests.get(bookmark_url, headers=headers)
            
            if bookmark_response.status_code == 200:
                bookmark_data = bookmark_response.json()
                is_bookmarked = bookmark_data.get('is_bookmarked', False)
        
        # Now fetch related articles from the API
        category_id = article_data.get("category", {}).get("id")

        #related_url = f"{settings.API_URL}/articles/related/{article_id}"
        related_url = f"{settings.API_URL}/articles/?category={category_id}&limit=3&article_status=published"
        related_response = requests.get(related_url, headers=headers)
        
        if related_response.status_code == 200:
            related_articles = related_response.json()
        else:
            # If related articles can't be fetched, use an empty list
            related_articles = []
            
        # Fetch comments for this article
        comments_url = f"{settings.API_URL}/articles/{article_id}/comments"
        comments_response = requests.get(comments_url, headers=headers)
        
        if comments_response.status_code == 200:
            comments = comments_response.json()
        else:
            # If comments can't be fetched, use an empty list
            comments = []
            
        # If user is logged in, check if following the author
        if current_user and 'access_token' in session:
            author_id = enriched_article.get("author", {}).get("username")
            if author_id:
                # Get user statistics which includes following status
                stats_url = f"{settings.API_URL}/users/user/{author_id}/stats"
                stats_response = requests.get(stats_url, headers=headers)
                
                if stats_response.status_code == 200:
                    stats_data = stats_response.json()
                    is_following = stats_data.get('is_following', False)
                    
                    # Update the author data with following status
                    if 'author' in enriched_article:
                        enriched_article['author']['is_following'] = is_following
                        
        return render_template(
            'article.html', 
            article=enriched_article, 
            related_articles=related_articles,
            is_bookmarked=is_bookmarked,
            comments=comments,
            is_following=is_following,
            current_user=current_user
        )
        
    except requests.exceptions.RequestException as e:
        # Handle any request errors
        print(f"API request failed: {str(e)}")
        return render_template('404.html', current_user=current_user), 404
    
@article_blueprint.route('/draft/<article_category>/<article_id>')
def draft_article(article_id, article_category):
    """Render the article page with data fetched from the API."""
    current_user = get_current_user()

    try:
        # Set up headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Add authorization if user is logged in
        if current_user and 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
        
        # API URL for fetching article data
        api_url = f"{settings.API_URL}/articles/{article_id}?published_only=false&article_status=draft"
        # print(f"Making API request to: {api_url}")
        
        # Fetch article data from API
        response = requests.get(api_url, headers=headers)
        
        # Log response for debugging
        # print(f"API Response Status: {response.status_code}")
        
        if response.status_code != 200:
            # If API request fails, log the error and render 404 page
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            error_message = error_data.get('detail', 'Unknown error')
            print(f"Error fetching article from API: {error_message}")
            return render_template('404.html', current_user=current_user), 404
        
        
        # Parse article data from API response
        article_data = response.json()

        if session.get('user_id') != article_data['author']['id']:
            return render_template('404.html', current_user=current_user), 404
        

        return render_template(
            'article_draft.html', 
            article=article_data, 
            current_user=current_user
        )

        
    except requests.exceptions.RequestException as e:
        # Handle any request errors
        print(f"API request failed: {str(e)}")
        return render_template('404.html', current_user=current_user), 404

@article_blueprint.route('/write')
def write_article():
    """Render the article writing form"""
    if not is_logged_in():
        flash('You need to be logged in to write articles', 'error')
        return redirect(url_for('static.login'))
    
    # Get all categories for the dropdown
    categories = data_store.categories
    
    return render_template(
        'write_article.html',
        categories=categories,
        current_user=get_current_user()
    )

@article_blueprint.route('/save_article', methods=['POST'])
def submit_article():
    """Process article submission - forwards file directly to backend API"""
    if not is_logged_in():
        flash('You need to be logged in to submit articles', 'error')
        return redirect(url_for('static.login'))
    
    try:
        # Get form data
        print("Saving article")
        title = request.form.get('title')
        category_id = request.form.get('category_id')
        excerpt = request.form.get('excerpt')
        content = request.form.get('content')
        read_time = request.form.get('read_time')
        slug = request.form.get('slug')
        
        if not slug:
            slug = slugify(title)
        
        # Access token for authorization
        access_token = session.get('access_token')
        if not access_token:
            flash('Your session has expired. Please log in again.', 'error')
            return jsonify({
                'success': False,
                'message': 'Session expired'
            }), 401
        
        # Send the form data and file directly to the backend API
        try:
            # Prepare headers with authorization
            headers = {
                'Authorization': f'Bearer {access_token}'
            }
            
            # Create form data with all the fields
            form_data = {
                'name': title,
                'slug': slug,
                'excerpt': excerpt,
                'content': content,
                'category_id': category_id,
                'read_time': read_time,
                'user_id': session.get('user_id')
            }
            
            # Prepare files dict for the requests library
            files = {}
            
            # Add the image file if it exists
            if 'main_image' in request.files and request.files['main_image'].filename:
                main_image = request.files['main_image']
                files['image'] = (main_image.filename, main_image, main_image.content_type)
            
            # Make request to backend API
            response = requests.post(
                # f"{settings.API_URL}/articles", # main url
                f"{settings.API_URL}/test/submit-article", #url test
                data=form_data,
                files=files,
                headers=headers
            )
            
            # Handle the response
            if response.status_code == 201:
                flash("Article successfully saved!", "success")
                print("Article successfully saved!", "success")
                return jsonify({
                    'success': True,
                    'message': 'Article successfully saved!',
                    'article': response.json()
                }), 200
            else:
                error_data = response.json()
                error_message = error_data.get('detail', 'Unknown error')
                flash(f"Error saving article: {error_message}", "error")
                print(f"Error saving article: {error_message}", "error")
                return jsonify({
                    'success': False,
                    'message': f"Error saving article: {error_message}"
                }), response.status_code
                
        except requests.exceptions.RequestException as e:
            error_message = f"Error connecting to API service: {str(e)}"
            flash(error_message, "error")
            print(error_message, "error")
            return jsonify({
                'success': False,
                'message': error_message
            }), 500
        
    except Exception as e:
        error_message = f'Error publishing article: {str(e)}'
        flash(error_message, 'error')
        print(error_message, 'error')
        return jsonify({
            'success': False,
            'message': error_message
        }), 500
    
@article_blueprint.route('/upload', methods=['POST'])
def upload_file():
    """Handle image uploads from the Quill editor"""
    if not is_logged_in():
        return jsonify({'error': 'Unauthorized'}), 401
    
    if 'file' not in request.files:
        return jsonify({'location': ''})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'location': ''})
    
    # Check if file extension is allowed
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
    if '.' not in file.filename or file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
        return jsonify({'location': ''})
    
    try:
        # In a real app, save file to storage and get URL
        # For demo, we'll just use a placeholder URL
        # filename = secure_filename(file.filename)
        # import time
        # unique_filename = f"{int(time.time())}_{filename}"
        # file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        # file.save(file_path)
        # file_url = url_for('static', filename=f'uploads/{unique_filename}', _external=True)
        
        # For demonstration, return a placeholder image URL
        file_url = "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bda57d9b98e98a1e544e81_vackground-com-SfDofjXtxHE-unsplash.jpg"
        
        return jsonify({'location': file_url})
    except Exception as e:
        print(f"Error uploading file: {str(e)}")
        return jsonify({'location': ''})
# @article_blueprint.route('/post_comment/<int:article_id>', methods=['POST'])
# def post_comment(article_id):
#     if not is_logged_in():
#         return redirect(url_for('auth.login'))
    
#     content = request.form.get('comment_content')
#     if content:
#         # Add comment to data store
#         data_store.add_comment(content, session['user_id'], article_id)
    
#     return redirect(url_for('article.article', article_id=article_id))

@article_blueprint.route('/post_reply/<comment_id>', methods=['POST'])
def post_reply(comment_id):
    if not is_logged_in():
        return redirect(url_for('auth.login'))
    
    comment = data_store.get_comment_by_id(comment_id)
    if not comment:
        flash('Comment not found', 'error')
        return redirect(url_for('article.home'))
    
    content = request.form.get('reply_content')
    if content:
        # Add reply to data store
        data_store.add_comment(content, session['user_id'], comment['article_id'], comment_id)
    
    return redirect(url_for('article.article', article_id=comment['article_id']))

@article_blueprint.route('/like/<article_id>', methods=['POST'])
def like_article(article_id):
    """API endpoint to like/unlike an article"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in to like articles'}), 401
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            return jsonify({'success': False, 'message': 'Invalid session'}), 401
        
        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Make request to backend API
        response = requests.post(
            f"{settings.API_URL}/articles/{article_id}/like", 
            headers=headers
        )
        
        # Check response from backend
        if response.status_code == 200:
            # Successfully toggled like status
            result = response.json()
            
            # Determine action type from response 
            action = result.get('action', 'liked')
            likes_count = result.get('likes_count', 0)
            
            return jsonify({
                'success': True,
                'action': action,
                'likes': likes_count,
                'message': result.get('message', 'Like status updated')
            })
        else:
            # Handle API error response
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            return jsonify({
                'success': False,
                'message': error_data.get('detail', 'Failed to update like status')
            }), response.status_code
    
    except requests.RequestException as e:
        # Handle network or request errors
        return jsonify({
            'success': False,
            'message': f'Network error: {str(e)}'
        }), 500
    
    except Exception as e:
        # Handle any other unexpected errors
        return jsonify({
            'success': False,
            'message': f'Unexpected error: {str(e)}'
        }), 500
    
@article_blueprint.route('/unlike/<article_id>', methods=['POST'])
def unlike_article(article_id):
    """API endpoint to unlike an article"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in to unlike articles'}), 401
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            return jsonify({'success': False, 'message': 'Invalid session'}), 401
        
        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Make request to backend API
        response = requests.post(
            f"{settings.API_URL}/articles/{article_id}/unlike", 
            headers=headers
        )
        
        # Check response from backend
        if response.status_code == 200:
            # Successfully unliked
            result = response.json()
            
            # Get the updated likes count
            likes_count = result.get('likes_count', 0)
            
            return jsonify({
                'success': True,
                'action': 'unliked',
                'likes': likes_count,
                'message': result.get('message', 'Article unliked successfully')
            })
        else:
            # Handle API error response
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            return jsonify({
                'success': False,
                'message': error_data.get('detail', 'Failed to unlike article')
            }), response.status_code
    
    except requests.RequestException as e:
        # Handle network or request errors
        return jsonify({
            'success': False,
            'message': f'Network error: {str(e)}'
        }), 500
    
    except Exception as e:
        # Handle any other unexpected errors
        return jsonify({
            'success': False,
            'message': f'Unexpected error: {str(e)}'
        }), 500

@article_blueprint.route('/bookmark', methods=['POST'])
def bookmark_article():
    """API endpoint to bookmark/unbookmark an article"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in to bookmark articles'}), 401
    
    data = request.json
    article_id = data.get('article_id')
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            return jsonify({'success': False, 'message': 'Invalid session'}), 401
        
        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Make request to backend API - using the articles/:article_id/favorite endpoint
        response = requests.post(
            f"{settings.API_URL}/users/bookmark/{article_id}", 
            headers=headers
        )
        
        # Check response from backend
        if response.status_code == 200:
            # Successfully toggled bookmark status
            result = response.json()
            
            # Determine action type from response
            action = result.get('action', 'toggled')
            is_favorited = result.get('is_favorited', True)
            
            return jsonify({
                'success': True,
                'action': 'added' if is_favorited else 'removed',
                'message': result.get('message', 'Bookmark status updated')
            })
        else:
            # Handle API error response
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            return jsonify({
                'success': False,
                'message': error_data.get('detail', 'Failed to update bookmark status')
            }), response.status_code
    
    except requests.RequestException as e:
        # Handle network or request errors
        return jsonify({
            'success': False,
            'message': f'Network error: {str(e)}'
        }), 500
    
    except Exception as e:
        # Handle any other unexpected errors
        return jsonify({
            'success': False,
            'message': f'Unexpected error: {str(e)}'
        }), 500
    
@article_blueprint.route('/bookmark/delete', methods=['POST'])
def remove_bookmark_article():
    """API endpoint to bookmark/unbookmark an article"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in to bookmark articles'}), 401
    
    data = request.json
    article_id = data.get('article_id')
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            return jsonify({'success': False, 'message': 'Invalid session'}), 401
        
        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Make request to backend API - using the articles/:article_id/favorite endpoint
        response = requests.delete(
            f"{settings.API_URL}/users/bookmark/{article_id}", 
            headers=headers
        )
        
        # Check response from backend
        if response.status_code == 200:
            # Successfully toggled bookmark status
            result = response.json()
            
            # Determine action type from response
            action = result.get('action', 'toggled')
            is_favorited = result.get('is_favorited', True)
            
            return jsonify({
                'success': True,
                'action': 'added' if is_favorited else 'removed',
                'message': result.get('message', 'Bookmark status updated')
            })
        else:
            # Handle API error response
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            return jsonify({
                'success': False,
                'message': error_data.get('detail', 'Failed to update bookmark status')
            }), response.status_code
    
    except requests.RequestException as e:
        # Handle network or request errors
        return jsonify({
            'success': False,
            'message': f'Network error: {str(e)}'
        }), 500
    
    except Exception as e:
        # Handle any other unexpected errors
        return jsonify({
            'success': False,
            'message': f'Unexpected error: {str(e)}'
        }), 500

@article_blueprint.route('/follow/<author_id>', methods=['POST'])
def follow_author(author_id):
    """API endpoint to follow/unfollow a user"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in'}), 401
    
    if not author_id:
        return jsonify({'success': False, 'message': 'Missing author ID'}), 400
    
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            return jsonify({'success': False, 'message': 'Invalid session'}), 401
        
        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Make request to backend API
        response = requests.post(f"{settings.API_URL}/users/follow/{author_id}", headers=headers)
        
        # Check response from backend
        if response.status_code == 200:
            result = response.json()
            
            # Determine action type from response
            action_type = 'followed'
            if result.get('status') == 'info' and 'unfollowed' in result.get('message', '').lower():
                action_type = 'unfollowed'
            
            # Get updated follower count directly from API response
            follower_count = result.get('follower_count', 0)
            
            # If the API doesn't provide a follower count, we'll use 0 as default
            # The frontend will update with the correct value on page refresh
            
            return jsonify({
                'success': True,
                'action': action_type,
                'followers': follower_count,
                'message': result.get('message', 'Follow action completed')
            }), 200
        else:
            # Handle API error response
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            return jsonify({
                'success': False,
                'message': error_data.get('detail', 'Failed to follow author')
            }), response.status_code
    
    except requests.RequestException as e:
        # Handle network or request errors
        return jsonify({
            'success': False,
            'message': f'Network error: {str(e)}'
        }), 500
    except Exception as e:
        # Handle any other unexpected errors
        return jsonify({
            'success': False,
            'message': f'Unexpected error: {str(e)}'
        }), 500
    
@article_blueprint.route('/unfollow/<author_id>', methods=['POST'])
def unfollow_author(author_id):
    """API endpoint to unfollow a user"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in'}), 401
    
    if not author_id:
        return jsonify({'success': False, 'message': 'Missing author ID'}), 400
    
    try:
        # Get the access token from session
        access_token = session.get('access_token')
        
        if not access_token:
            return jsonify({'success': False, 'message': 'Invalid session'}), 401
        
        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Make request to backend API unfollow endpoint
        response = requests.post(f"{settings.API_URL}/users/unfollow/{author_id}", headers=headers)
        
        # Check response from backend
        if response.status_code == 200:
            result = response.json()
            
            # Get updated follower count directly from API response
            follower_count = result.get('follower_count', 0)
            
            return jsonify({
                'success': True,
                'action': 'unfollowed',
                'followers': follower_count,
                'message': result.get('message', 'Unfollowed successfully')
            }), 200
        else:
            # Handle API error response
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            return jsonify({
                'success': False,
                'message': error_data.get('detail', 'Failed to unfollow author')
            }), response.status_code
    
    except requests.RequestException as e:
        # Handle network or request errors
        return jsonify({
            'success': False,
            'message': f'Network error: {str(e)}'
        }), 500
    except Exception as e:
        # Handle any other unexpected errors
        return jsonify({
            'success': False,
            'message': f'Unexpected error: {str(e)}'
        }), 500

@article_blueprint.route('/featured')
def featured():
    featured_articles = data_store.get_featured_articles()
    enriched_featured = data_store.enrich_articles(featured_articles)
    
    return render_template('featured.html', featured_articles=enriched_featured)

@article_blueprint.route('/saved_posts')
def saved_posts():
    if not is_logged_in():
        return redirect(url_for('static.login'))
    
    bookmarked_articles = data_store.get_bookmarks_by_user(session['user_id'])
    enriched_bookmarks = data_store.enrich_articles(bookmarked_articles)
    
    return render_template('saved_posts.html', bookmarked_articles=enriched_bookmarks)

# @article_blueprint.route('/post_comment/<int:article_id>', methods=['POST'])
# def post_comment(article_id):
#     if not is_logged_in():
#         return redirect(url_for('auth.login'))
    
#     content = request.form.get('comment_content')
#     if content:
#         # Add comment to data store
#         data_store.add_comment(content, session['user_id'], article_id)
    
#     return redirect(url_for('article.article', article_id=article_id))

@article_blueprint.route('/post_comment/<article_id>', methods=['POST'])
def post_comment(article_id):
    if not is_logged_in():
        return redirect(url_for('static.login'))
    
    content = request.form.get('comment_content')
    if content:
        # Add comment to data store
        new_comment_id = max([c["id"] for c in data_store.comments]) + 1 if data_store.comments else 1
        data_store.comments.append({
            "id": new_comment_id,
            "content": content,
            "date_posted": datetime.now(),
            "user_id": session['user_id'],
            "article_id": article_id,
            "parent_id": None  # Top-level comment
        })
        
        # Update comment count on article
        article = data_store.get_article_by_id(article_id)
        if article:
            article["comments"] += 1
    
    return redirect(url_for('article.article', article_id=article_id))


def get_comment_by_id(comment_id):
    if not hasattr(data_store, 'comments'):
        return None
        
    for comment in data_store.comments:
        if isinstance(comment, dict) and "id" in comment and comment["id"] == comment_id:
            return comment
    return None

# @article_blueprint.route('/post_reply/<int:comment_id>', methods=['POST'])
# def post_reply(comment_id):
#     if not is_logged_in():
#         return redirect(url_for('login'))
    
#     comment = get_comment_by_id(comment_id)
#     if not comment:
#         flash('Comment not found', 'error')
#         return redirect(url_for('article.home'))
    
#     content = request.form.get('reply_content')
#     if content:
#         # Add reply to data store
#         new_reply_id = max([c["id"] for c in data_store.comments]) + 1 if data_store.comments else 1
#         data_store.comments.append({
#             "id": new_reply_id,
#             "content": content,
#             "date_posted": datetime.now(),
#             "user_id": session['user_id'],
#             "article_id": comment["article_id"],
#             "parent_id": comment_id
#         })
        
#         # Update comment count on article
#         article = data_store.get_article_by_id(comment["article_id"])
#         if article:
#             article["comments"] += 1
    
#     return redirect(url_for('article', article_id=comment["article_id"]))