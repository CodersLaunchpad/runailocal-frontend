from flask import Blueprint, jsonify, request, session
from models import data_store
from utils import is_logged_in
import requests
from settings import settings

api_blueprint = Blueprint('api', __name__)

@api_blueprint.route('/api/articles')
def api_articles():
    """API endpoint to get articles by category for AJAX requests"""
    # Get query parameters for filtering and pagination
    selected_category = request.args.get('category', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = 6  # Number of articles per page
    
    # Get category-specific articles with pagination
    if selected_category and selected_category != 'all':
        # Try to match category by name
        category_id = None
        for category in data_store.categories:
            category_slug = category["name"].lower().replace(' ', '-')
            if category_slug == selected_category:
                category_id = category["id"]
                break
        
        if category_id:
            category_articles = data_store.get_articles_by_category(category_id)
        else:
            category_articles = data_store.articles
    else:
        category_articles = data_store.articles
    
    # Sort by date (newest first)
    category_articles = sorted(category_articles, key=lambda x: x["date"], reverse=True)
    
    # Paginate the results
    total_articles = len(category_articles)
    total_pages = (total_articles + per_page - 1) // per_page  # Ceiling division
    
    start_idx = (page - 1) * per_page
    end_idx = min(start_idx + per_page, total_articles)
    
    paginated_articles = category_articles[start_idx:end_idx]
    enriched_category_articles = data_store.enrich_articles(paginated_articles)
    
    # Convert datetime objects to strings for JSON serialization
    for article in enriched_category_articles:
        article['date'] = article['date'].strftime('%B %d, %Y')
    
    # Return JSON response
    response_data = {
        'articles': enriched_category_articles,
        'total_articles': total_articles,
        'current_page': page,
        'total_pages': total_pages
    }
    
    return jsonify(response_data)

@api_blueprint.route('/api/follow', methods=['POST'])
def follow_user():
    """API endpoint to follow/unfollow a user"""
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in'}), 401
    
    data = request.json
    user_id = data.get('user_id')
    action = data.get('action')
    
    if not user_id or not action:
        return jsonify({'success': False, 'message': 'Missing parameters'}), 400
    
    target_user = data_store.get_user_by_id(int(user_id))
    if not target_user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    # Update follower count
    if action == 'follow':
        target_user['followers'] += 1
    elif action == 'unfollow':
        target_user['followers'] = max(0, target_user['followers'] - 1)
    else:
        return jsonify({'success': False, 'message': 'Invalid action'}), 400
    
    # In a real app, you would update a followers table
    
    return jsonify({
        'success': True,
        'action': action,
        'new_count': target_user['followers']
    })

@api_blueprint.route('/api/user_articles')
def api_user_articles():
    """API endpoint to get paginated user articles for AJAX requests"""
    user_id = request.args.get('user_id', type=int)
    page = request.args.get('page', 1, type=int)
    view = request.args.get('view', 'grid')
    
    if not user_id:
        return jsonify({'success': False, 'message': 'User ID is required'}), 400
    
    # Get articles by this user
    user_articles = [a for a in data_store.articles if a["author_id"] == user_id]
    user_articles = sorted(user_articles, key=lambda x: x["date"], reverse=True)
    
    # Determine page size based on view type
    page_size = 6 if view == 'grid' else 10
    
    # Calculate pagination
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    
    paginated_articles = user_articles[start_idx:end_idx]
    enriched_articles = data_store.enrich_articles(paginated_articles)
    
    # Convert datetime objects to strings for JSON serialization
    for article in enriched_articles:
        article['date'] = article['date'].strftime('%B %d, %Y')
    
    return jsonify({
        'success': True,
        'articles': enriched_articles,
        'has_more': end_idx < len(user_articles)
    })

# Add this to your api_routes.py file

@api_blueprint.route('/api/search')
def api_search():
    """API endpoint for search with JSON response for AJAX requests"""
    query = request.args.get('q', '')
    
    if not query or len(query) < 2:
        return jsonify({'articles': []})
    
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
            # This assumes the backend has a search endpoint, which it might not
            response = requests.get(
                f"{settings.API_URL}/articles/search?q={query}", 
                headers=headers
            )
            
            if response.status_code == 200:
                search_results = response.json()
                # Return the results directly if the API provides them in the right format
                return jsonify({'articles': search_results})
        except Exception as e:
            print(f"API search failed, falling back to local search: {str(e)}")
            # Continue to local search if API search fails
        
        # Fallback to local search in data_store
        search_results = data_store.search_articles(query)
        
        # Limit to first 20 results for performance
        search_results = search_results[:20]
        
        # Enrich articles with author and category info
        enriched_results = data_store.enrich_articles(search_results)
        
        # Convert datetime objects to strings for JSON serialization
        for article in enriched_results:
            if 'date' in article and hasattr(article['date'], 'strftime'):
                article['date'] = article['date'].strftime('%Y-%m-%dT%H:%M:%S')
        
        return jsonify({'articles': enriched_results})
        
    except Exception as e:
        print(f"Search error: {str(e)}")
        # In case of error, return empty results
        return jsonify({'articles': []})
    
@api_blueprint.route('/api/all-articles')
def get_all_articles():
    """API endpoint to get all published articles data for search functionality"""
    try:
        # Set up headers for API request
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Add authorization if user is logged in
        if 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
        
        # Make the request to the backend API
        response = requests.get(f"{settings.API_URL}/articles/?article_status=published", headers=headers)
        
        if response.status_code == 200:
            articles = response.json()
            
            # Format articles to include only necessary data for search
            search_articles = []
            for article in articles:
                search_articles.append({
                    'id': article.get('id'),
                    'slug': article.get('slug'),
                    'name': article.get('name'),
                    'excerpt': article.get('excerpt'),
                    'image': article.get('image'),
                    'main_image_file': article.get('main_image_file'),
                    'date': article.get('created_at'),
                    'category': {
                        'name': article.get('category', {}).get('name', ''),
                        'slug': article.get('category', {}).get('slug', ''),
                        'color': article.get('category', {}).get('color', '#b8e986')
                    },
                    'author': {
                        'username': article.get('author', {}).get('username', ''),
                        'profile_picture_base64': article.get('author', {}).get('profile_picture_base64', ''),
                        'profile_file': article.get('author', {}).get('profile_file', '')
                    }
                })
                
            return jsonify({'success': True, 'articles': search_articles})
        else:
            # Fall back to local data if API fails
            error_data = response.json() if response.content else {'detail': 'Unknown error'}
            print(f"Error fetching articles: {error_data.get('detail', 'Unknown error')}")
            
            # Return local data as fallback
            local_articles = data_store.articles
            local_articles = sorted(local_articles, key=lambda x: x.get("date", ""), reverse=True)
            enriched_articles = data_store.enrich_articles(local_articles)
            
            # Format in the same way as API data
            for article in enriched_articles:
                if 'date' in article and hasattr(article['date'], 'strftime'):
                    article['date'] = article['date'].strftime('%Y-%m-%dT%H:%M:%S.%f')
            
            return jsonify({'success': True, 'articles': enriched_articles})
            
    except Exception as e:
        print(f"Error in get_all_articles: {str(e)}")
        return jsonify({'success': False, 'message': f"Error: {str(e)}"}), 500