from flask import Blueprint, jsonify, request, session
from models import data_store
from utils import is_logged_in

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
    
    # Search for articles
    search_results = data_store.search_articles(query)
    
    # Limit to first 20 results for performance
    search_results = search_results[:20]
    
    # Enrich articles with author and category info
    enriched_results = data_store.enrich_articles(search_results)
    
    # Convert datetime objects to strings for JSON serialization
    for article in enriched_results:
        article['date'] = article['date'].strftime('%Y-%m-%dT%H:%M:%S')
    
    return jsonify({'articles': enriched_results})