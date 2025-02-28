import re
from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, flash, current_app
from datetime import datetime

import requests
from models import data_store
from utils import is_logged_in, get_current_user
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

@article_blueprint.route('/')
def home():
    # Get query parameters for filtering and pagination
    print("session['user_name']", session['user_id'])
    selected_category = request.args.get('category', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = 6  # Number of articles per page
    
    # Get featured articles for the slider
    featured_articles = data_store.enrich_articles(data_store.get_featured_articles())
    
    # Get popular articles
    popular_articles = data_store.enrich_articles(data_store.get_popular_articles())
    
    # Get category-specific articles with pagination
    if selected_category and selected_category != 'all':
        # Try to match category by name
        category_id = None
        for category in data_store.categories:
            if category["name"].lower().replace(' ', '-') == selected_category:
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
    
    # Get categories for the tab menu (just the names)
    categories = [category["name"] for category in data_store.categories]
    
    # Get current user info
    current_user = get_current_user()
    
    return render_template(
        "home copy.html",
        featured_articles=featured_articles,
        popular_articles=popular_articles,
        category_articles=enriched_category_articles,
        categories=categories,
        selected_category=selected_category,
        current_page=page,
        total_pages=total_pages,
        current_user=current_user
    )

@article_blueprint.route('/search')
def search():
    query = request.args.get('q', '')
    
    if query:
        # Search in title and excerpt
        search_results = data_store.search_articles(query)
        enriched_results = data_store.enrich_articles(search_results)
        
        return render_template(
            'search_results.html',
            query=query,
            articles=enriched_results
        )
    else:
        return redirect(url_for('article.home'))
    

@article_blueprint.route('/article/<int:article_id>')
def article(article_id):
    article = data_store.get_article_by_id(article_id)
    
    if not article:
        return render_template('404.html'), 404
    
    # Enrich article with author and category info
    enriched_article = data_store.enrich_article(article)
    
    # Get related articles (same category)
    related = [a for a in data_store.articles if a["category_id"] == article["category_id"] and a["id"] != article_id]
    # Sort by most recent
    related = sorted(related, key=lambda x: x["date"], reverse=True)[:3]
    enriched_related = data_store.enrich_articles(related)
    
    # Check if bookmarked by current user
    is_bookmarked = False
    if is_logged_in():
        is_bookmarked = data_store.is_article_bookmarked(session['user_id'], article_id)
    
    # Get comments for this article
    comments = data_store.get_comments_for_article(article_id)
    
    # Check if user is following the author
    is_following = False
    if is_logged_in():
        is_following = data_store.is_user_following_author(session['user_id'], article["author_id"])
    
    return render_template(
        'article.html', 
        article=enriched_article, 
        related_articles=enriched_related,
        is_bookmarked=is_bookmarked,
        comments=comments,
        is_following=is_following,
        current_user=get_current_user()
    )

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

@article_blueprint.route('/submit_article', methods=['POST'])
def submit_article():
    """Process article submission"""
    if not is_logged_in():
        flash('You need to be logged in to submit articles', 'error')
        return redirect(url_for('static.login'))
    
    try:
        # Get form data
        title = request.form.get('title')
        category_id = int(request.form.get('category_id'))
        excerpt = request.form.get('excerpt')
        content = request.form.get('content')
        read_time = int(request.form.get('read_time'))
        featured = bool(request.form.get('featured'))
        author_id = session['user_id']
        
        # Generate slug if not provided
        slug = request.form.get('slug')
        if not slug:
            slug = slugify(title)
        
        # Handle main image upload
        # In a real application, you'd save this to a file system or cloud storage
        main_image = request.files.get('main_image')
        image_url = "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bda57d9b98e98a1e544e81_vackground-com-SfDofjXtxHE-unsplash.jpg"
        
        if main_image and main_image.filename:
            # In a real app, save file to storage and get URL
            # For demo, we'll just use a placeholder URL
            # filename = secure_filename(main_image.filename)
            # file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            # main_image.save(file_path)
            # image_url = url_for('static', filename=f'uploads/{filename}')
            pass
        
        # Create new article
        # Get the highest existing article ID and increment by 1
        next_id = max([a["id"] for a in data_store.articles]) + 1 if data_store.articles else 1
        
        new_article = {
            "id": next_id,
            "title": title,
            "slug": slug,
            "excerpt": excerpt,
            "content": content,
            "image": image_url,
            "date": datetime.now(),
            "read_time": read_time,
            "likes": 0,
            "comments": 0,
            "featured": featured,
            "author_id": author_id,
            "category_id": category_id
        }
        
        # Add to data store
        data_store.articles.append(new_article)
        
        flash('Your article has been published successfully!', 'success')
        return redirect(url_for('article.article', article_id=next_id))
        
    except Exception as e:
        flash(f'Error publishing article: {str(e)}', 'error')
        return redirect(url_for('article.write_article'))
    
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

@article_blueprint.route('/post_reply/<int:comment_id>', methods=['POST'])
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

@article_blueprint.route('/like', methods=['POST'])
def like_article():
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in to like articles'}), 401
    
    data = request.json
    article_id = data.get('article_id')
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    # Check if article exists
    article = data_store.get_article_by_id(article_id)
    if not article:
        return jsonify({'success': False, 'message': 'Article not found'}), 404
    
    # In a real application, you would have a likes table
    # Here we'll just increment the likes count for simplicity
    # In a real app, you'd check if the user has already liked and toggle
    article["likes"] += 1
    
    return jsonify({'success': True, 'action': 'added', 'likes': article["likes"]})

@article_blueprint.route('/bookmark', methods=['POST'])
def bookmark_article():
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in to bookmark articles'}), 401
    
    data = request.json
    article_id = data.get('article_id')
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    # Check if article exists
    article = data_store.get_article_by_id(article_id)
    if not article:
        return jsonify({'success': False, 'message': 'Article not found'}), 404
    
    # Toggle bookmark
    result = data_store.toggle_bookmark(session['user_id'], article_id)
    return jsonify(result)

@article_blueprint.route('/follow', methods=['POST'])
def follow_author():
    if not is_logged_in():
        return jsonify({'success': False, 'message': 'You must be logged in to follow authors'}), 401
    
    data = request.json
    author_id = data.get('author_id')
    
    if not author_id:
        return jsonify({'success': False, 'message': 'Author ID is required'}), 400
    
    # Check if author exists
    author = data_store.get_user_by_id(author_id)
    if not author:
        return jsonify({'success': False, 'message': 'Author not found'}), 404
    
    # Toggle follow status
    action = data_store.toggle_follow(session['user_id'], author_id)
    
    return jsonify({
        'success': True, 
        'action': action, 
        'followers': author["followers"]
    })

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

@article_blueprint.route('/post_comment/<int:article_id>', methods=['POST'])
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