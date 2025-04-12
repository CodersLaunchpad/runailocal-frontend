import base64
import re
from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, flash, current_app
from datetime import datetime
from .auth_routes import token_required
from utils import safe_api_request, handle_route_errors, is_logged_in, get_current_user
import requests
from models import data_store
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
        access_token = session.get('access_token')
        if access_token:
            headers['Authorization'] = f'Bearer {access_token}'
            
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
    """Full page search results view with filter parameters"""
    # Get search query and filters from request parameters
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    author = request.args.get('author', '')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    # if not query or len(query) < 2:
    #     # Redirect to home if no query provided
    #     return redirect(url_for('article.home'))
    
    try:
        # Set up headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Add authorization if user is logged in
        if 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
        
        # Build API request URL with parameters
        api_url = f"{settings.API_URL}/search/articles?query={query}&skip=0"
        
        # Add optional filter parameters if they exist
        if category:
            api_url += f"&category={category}"
        if author:
            api_url += f"&author={author}"
        if start_date:
            api_url += f"&start_date={start_date}"
        if end_date:
            api_url += f"&end_date={end_date}"
        
        # Try to use backend API for search if available
        try:
            response = requests.get(api_url, headers=headers)
            
            if response.status_code == 200:
                search_results = response.json()
                return render_template(
                    'search_results.html',
                    query=query,
                    articles=search_results,
                    current_user=get_current_user(),
                    # Pass filter parameters to template for UI updates
                    filters={
                        'category': category,
                        'author': author,
                        'start_date': start_date,
                        'end_date': end_date
                    }
                )
                
        except Exception as e:
            print(f"API search failed, falling back to local search: {str(e)}")
            # Continue to local search if API search fails
        
    except Exception as e:
        print(f"Error during search: {str(e)}")
        # In case of error, show empty results
        return render_template(
            'search_results.html',
            query=query,
            articles=[],
            current_user=get_current_user(),
            filters={
                'category': category,
                'author': author,
                'start_date': start_date,
                'end_date': end_date
            }
        )
    

@article_blueprint.route('/article/<article_category>/<article_id>')
@handle_route_errors(fallback_route='article.home')
def article(article_id, article_category):
    """Render the article page with data fetched from the API."""
    current_user = get_current_user()
    is_following = False
    
    # Set up headers for API request
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    # Add authorization if user is logged in
    if current_user and 'access_token' in session:
        headers['Authorization'] = f"Bearer {session['access_token']}"
    
    # Fetch main article data - this is critical for the page
    response = safe_api_request(
        f"{settings.API_URL}/articles/{article_id}",
        headers=headers,
        timeout=10,
        critical=True  # This will raise exceptions for the decorator to catch
    )
    
    # If we got a 404, handle it specifically for better UX
    if response.status_code == 404:
        flash("The article you're looking for doesn't exist or has been removed.", 'error')
        return render_template('404.html', current_user=current_user), 404
        
    # Parse article data from API response
    article_data = response.json()
    enriched_article = article_data
    
    # Fetch related articles - not critical for the page
    category_id = article_data.get("category", {}).get("id")
    related_articles = []
    related_response = safe_api_request(
        f"{settings.API_URL}/articles/?category={category_id}&limit=3&article_status=published",
        headers=headers
    )
    if related_response:
        related_articles = related_response.json()
    
    # Fetch comments - not critical for the page
    comments = []
    comments_response = safe_api_request(
        f"{settings.API_URL}/comments/{article_id}?as_tree=true",
        headers=headers
    )
    if comments_response:
        comments = comments_response.json()
    
    # If user is logged in, check if following the author - not critical
    if current_user and 'access_token' in session:
        author_id = enriched_article.get("author", {}).get("username")
        if author_id:
            stats_response = safe_api_request(
                f"{settings.API_URL}/users/user/{author_id}/stats",
                headers=headers
            )
            if stats_response:
                stats_data = stats_response.json()
                is_following = stats_data.get('is_following', False)
                
                # Update the author data with following status
                if 'author' in enriched_article:
                    enriched_article['author']['is_following'] = is_following
    print(comments)
    return render_template(
        'article.html', 
        article=enriched_article, 
        related_articles=related_articles,
        comments=comments,
        is_following=is_following,
        current_user=current_user
    )

@article_blueprint.route('/draft/<article_category>/<article_id>')
@token_required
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
        # if session.get('user_id') != article_data['user_id']:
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
@token_required
def write_article():
    """Render the article writing form"""
    
    # Get all categories for the dropdown
    categories = data_store.categories
    
    return render_template(
        'write_article.html',
        categories=categories,
        current_user=get_current_user()
    )

@article_blueprint.route('/save_article', methods=['POST'])
@token_required
def submit_article():
    """Process article submission - forwards file directly to backend API"""  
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
                'read_time': read_time
            }
            
            # Prepare files dict for the requests library
            files = {}
            
            # Add the image file if it exists
            if 'main_image' in request.files and request.files['main_image'].filename:
                main_image = request.files['main_image']
                files['image'] = (main_image.filename, main_image.stream, main_image.content_type)
            
            # Make request to backend API with increased timeout
            response = requests.post(
                f"{settings.API_URL}/articles/",
                data=form_data,
                files=files,
                headers=headers,
                timeout=300  # 5 minutes timeout for large uploads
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
                error_data = response.json() if response.content else {'detail': 'Unknown error'}
                error_message = error_data.get('detail', 'Unknown error')
                flash(f"Error saving article: {error_message}", "error")
                print(f"Error saving article: {error_message}", "error")
                return jsonify({
                    'success': False,
                    'message': f"Error saving article: {error_message}"
                }), response.status_code
                
        except requests.exceptions.Timeout:
            error_message = "Request timed out while uploading the file. Please try again."
            flash(error_message, "error")
            print(error_message, "error")
            return jsonify({
                'success': False,
                'message': error_message
            }), 504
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
@token_required
def upload_file():
    """Handle image uploads from the Quill editor"""
    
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

@article_blueprint.route('/post_reply/<comment_id>', methods=['POST'])
@token_required
def post_reply(comment_id):
    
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
@token_required
def like_article(article_id):
    """API endpoint to like/unlike an article"""
    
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
@token_required
def unlike_article(article_id):
    """API endpoint to unlike an article"""
    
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
@token_required
def bookmark_article():
    """API endpoint to bookmark/unbookmark an article"""
    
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
@token_required
def remove_bookmark_article():
    """API endpoint to bookmark/unbookmark an article"""
    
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
@token_required
def follow_author(author_id):
    """API endpoint to follow/unfollow a user"""
    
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
@token_required
def unfollow_author(author_id):
    """API endpoint to unfollow a user"""
    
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




def get_comment_by_id(comment_id):
    if not hasattr(data_store, 'comments'):
        return None
        
    for comment in data_store.comments:
        if isinstance(comment, dict) and "id" in comment and comment["id"] == comment_id:
            return comment
    return None


@article_blueprint.route('/publish-article/<article_id>', methods=['POST'])
@token_required
def publish_article(article_id):
    """Endpoint to request publishing of an article"""
    
    try:
        # Get access token from session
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
            f"{settings.API_URL}/articles/{article_id}/request-publish", 
            headers=headers
        )
        
        # Check response from backend
        if response.status_code == 200:
            result = response.json()
            print('publishing article: ', result)
            return jsonify({
                'success': True,
                'message': result.get('message', 'Article has been submitted for review'),
                'status': result.get('status', 'pending')
            })
        else:
            # Handle API error response
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            return jsonify({
                'success': False,
                'message': error_data.get('detail', 'Failed to submit article for review')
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
    
@article_blueprint.route('/update/<article_id>', methods=['GET', 'POST'])
@token_required
def update_article(article_id):
    """Page to view and update an article"""
    try:
        # Access token for authorization
        access_token = session.get('access_token')
        if not access_token:
            flash('Your session has expired. Please log in again.', 'error')
            return redirect(url_for('static.login'))
        
        headers = {
            'Authorization': f'Bearer {access_token}'
        }
        
        # Get article data from API
        article_response = requests.get(
            f"{settings.API_URL}/articles/{article_id}",
            headers=headers
        )
        
        if article_response.status_code != 200:
            flash('Article not found or you do not have permission to edit it.', 'error')
            return redirect(url_for('article.home'))
            
        article = article_response.json()
        
        # Get categories for the form
        categories_response = requests.get(
            f"{settings.API_URL}/categories",
            headers=headers
        )
        categories = categories_response.json() if categories_response.status_code == 200 else []
        
        # Handle form submission
        if request.method == 'POST':
            # Initialize empty dict for updated fields
            updated_article = {}
            
            # Check each field and only add if it's different from current value
            title = request.form.get('title')
            if title and title != article.get('name'):
                updated_article['name'] = title
                
            excerpt = request.form.get('excerpt')
            if excerpt and excerpt != article.get('excerpt'):
                updated_article['excerpt'] = excerpt
                
            content = request.form.get('content')
            if content and content != article.get('content'):
                updated_article['content'] = content
                
            read_time = request.form.get('read_time')
            if read_time and int(read_time) != article.get('read_time', 0):
                updated_article['read_time'] = int(read_time)
                
            category_id = request.form.get('category_id')
            if category_id and category_id != article.get('category_id'):
                updated_article['category_id'] = category_id
            
            # Check user role for additional permissions
            user_role = session.get('role', 'user')
            if user_role == 'admin':
                # Admin-only fields
                status = request.form.get('status')
                if status and status != article.get('status'):
                    updated_article['status'] = status
                    
                is_spotlight = 'is_spotlight' in request.form
                if is_spotlight != article.get('is_spotlight', False):
                    updated_article['is_spotlight'] = is_spotlight
                    
                is_popular = 'is_popular' in request.form
                if is_popular != article.get('is_popular', False):
                    updated_article['is_popular'] = is_popular
                
                # Only update slug if provided and changed
                new_slug = request.form.get('slug')
                if new_slug and new_slug != article.get('slug'):
                    updated_article['slug'] = new_slug
            
            # Prepare files dict only if image is uploaded
            files = {}
            if 'main_image' in request.files and request.files['main_image'].filename:
                main_image = request.files['main_image']
                files['image_file'] = (main_image.filename, main_image, main_image.content_type)
            
            # Only make the API call if there are changes
            if updated_article or files:
                update_response = requests.put(
                    f"{settings.API_URL}/articles/{article_id}",
                    data=updated_article,
                    files=files if files else None,  # Only include files if they exist
                    headers=headers,
                    timeout=300  # 5 minutes timeout for large uploads
                )
                
                # Handle response
                if update_response.status_code in [200, 201]:
                    flash('Article updated successfully', 'success')
                    
                    # Get the updated article data
                    updated_article_data = update_response.json()
                    
                    # Check article status and redirect accordingly
                    if updated_article_data.get('status') == 'published':
                        # For published articles, redirect to the article page
                        category_slug = updated_article_data.get('category', {}).get('slug', 'uncategorized')
                        article_slug = updated_article_data.get('slug')
                        return redirect(url_for('article.article', 
                                               article_category=category_slug, 
                                               article_id=article_slug))
                    else:
                        # For draft articles, redirect to the draft article page
                        category_slug = updated_article_data.get('category', {}).get('slug', 'uncategorized')
                        article_slug = updated_article_data.get('slug')
                        return redirect(url_for('article.draft_article', 
                                               article_category=category_slug,
                                               article_id=article_slug))
                else:
                    error_data = update_response.json() if update_response.content else {'detail': 'Unknown error'}
                    error_message = error_data.get('detail', 'Unknown error')
                    flash(f"Error updating article: {error_message}", "error")
            else:
                flash('No changes were made to the article', 'info')
        print('user role: ', session.get('role'))
        # Render the update form template
        return render_template(
            'article_update.html',
            article=article,
            categories=categories,
            current_user = get_current_user(),
            is_admin=(session.get('role') == 'admin')
        )
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        print(f'Error: {str(e)}', 'error')
        return redirect(url_for('article.home'))

@article_blueprint.route('/archive/<article_id>', methods=['POST'])
@token_required
def archive_article(article_id):
    """Archive an article by updating its status to 'archived'"""
    try:
        # Access token for authorization
        access_token = session.get('access_token')
        if not access_token:
            return jsonify({
                'success': False,
                'message': 'Session expired'
            }), 401
        
        try:
            # Prepare headers with authorization
            headers = {
                'Authorization': f'Bearer {access_token}'
            }
            
            # For archiving, we're just updating the status
            data = {
                'status': 'archived'
            }
            
            # Make request to backend API
            response = requests.put(
                f"{settings.API_URL}/articles/{article_id}",
                json=data,
                headers=headers,
                timeout=60
            )
            
            # Handle the response
            if response.status_code in [200, 201]:
                print("Article successfully archived!")
                return jsonify({
                    'success': True,
                    'message': 'Article successfully archived!'
                }), 200
            else:
                error_data = response.json() if response.content else {'detail': 'Unknown error'}
                error_message = error_data.get('detail', 'Unknown error')
                print(f"Error archiving article: {error_message}")
                return jsonify({
                    'success': False,
                    'message': f"Error archiving article: {error_message}"
                }), response.status_code
                
        except requests.exceptions.RequestException as e:
            error_message = f"Error connecting to API service: {str(e)}"
            print(error_message)
            return jsonify({
                'success': False,
                'message': error_message
            }), 500
        
    except Exception as e:
        error_message = f'Error archiving article: {str(e)}'
        print(error_message)
        return jsonify({
            'success': False,
            'message': error_message
        }), 500

@article_blueprint.route('/update-status/<article_id>', methods=['POST'])
@token_required
def update_article_status(article_id):
    """Update an article's status"""
    try:
        # Get access token from session
        access_token = session.get('access_token')
        if not access_token:
            return jsonify({
                'success': False,
                'message': 'Invalid session'
            }), 401
            
        # Get status from request body
        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({
                'success': False,
                'message': 'Status is required'
            }), 400
            
        new_status = data['status']
            
        # Prepare headers for API request
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # First, get the current article status
        article_response = requests.get(
            f"{settings.API_URL}/articles/{article_id}",
            headers=headers
        )
        
        if article_response.status_code != 200:
            print(f"Error fetching article: {article_response.status_code} - {article_response.text}")
            return jsonify({
                'success': False,
                'message': 'Failed to fetch article details'
            }), article_response.status_code
            
        article_data = article_response.json()
        current_status = article_data.get('status')
        
        # Check if article can be updated to the new status
        if current_status == new_status:
            return jsonify({
                'success': False,
                'message': f'Article is already {new_status}'
            }), 400
        
        # Make request to FastAPI backend with new status
        response = requests.put(
            f"{settings.API_URL}/articles/{article_id}/status",
            data=f'status={new_status}',
            headers=headers
        )
        
        # Print detailed error information
        if response.status_code != 200:
            print(f"API Error Response:")
            print(f"Status Code: {response.status_code}")
            print(f"Response Headers: {response.headers}")
            print(f"Response Body: {response.text}")
        
        # Handle response
        if response.status_code == 200:
            updated_article = response.json()
            return jsonify({
                'success': True,
                'message': f'Article {new_status} successfully',
                'article': updated_article
            })
        else:
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            return jsonify({
                'success': False,
                'message': error_data.get('detail', f'Failed to {new_status} article')
            }), response.status_code
            
    except requests.RequestException as e:
        print(f"Request Exception: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Network error: {str(e)}'
        }), 500
    except Exception as e:
        print(f"Unexpected Error: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Unexpected error: {str(e)}'
        }), 500