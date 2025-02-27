from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from settings import settings
from datetime import datetime
import json
import os
import random
from routes import dummy_blueprint, auth_blueprint

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'

app.register_blueprint(dummy_blueprint)
app.register_blueprint(auth_blueprint)

# Dictionary-based data storage
class DataStore:
    def __init__(self):
        # Users data
        self.users = [
            {
                "id": 1,
                "name": "Saif Rana",
                "email": "demo@runai.local",
                "password": "password123",  # In a real app, this would be hashed
                "profile_picture": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bdbcb30e9515a8f0b92dbe_image5.jpeg",
                "followers": 1000000
            },
            {
                "id": 2,
                "name": "Asil Nasiri",
                "email": "demo@runai.local",
                "password": "password123",  # In a real app, this would be hashed
                "profile_picture": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bdbcb30e9515a8f0b92dbe_image5.jpeg",
                "followers": 8000
            }
        ]
        
        # Categories data
        self.categories = [
            {"id": 1, "name": "AI News", "color": "#b8e986"},
            {"id": 2, "name": "Environment", "color": "#50e3c2"},
            {"id": 3, "name": "Education", "color": "#b8e986"},
            {"id": 4, "name": "Dev", "color": "#bd10e0"},
            {"id": 5, "name": "LLM", "color": "#4a90e2"},
            {"id": 6, "name": "Robotics", "color": "#f5a623"},
            {"id": 7, "name": "Cognitive Tech", "color": "#d0021b"},
            {"id": 8, "name": "Self-Evolved", "color": "#9013fe"}
        ]
        
        # Articles data
        self.articles = [
            {
                "id": 1,
                "title": "A designer’s guide to writing effective copy (& why it matters more than you think)",
                "excerpt": "The dashboard is the hub for millions of businesses to take action. We’ve launched dozens of new features in the Dashboard...",
                "content": """<div><div><h2>What’s a Rich Text element?</h2><p>The rich text element allows you to create and format headings, paragraphs, blockquotes, images, and video all in one place instead of having to add and format them individually. Just double-click and easily create content.</p><h4>Static and dynamic content editing</h4><p>A rich text element can be used with static or dynamic content. For static content, just drop it into any page and begin editing. For dynamic content, add a rich text field to any collection and then connect a rich text element to that field in the settings panel. Voila!</p><h4>How to customize formatting for each rich text</h4><p>Headings, paragraphs, blockquotes, figures, images, and figure captions can all be styled after a class is added to the <a href="http://google.com">rich text</a> element using the "When inside of" nested selector system.</p></div><div ><p>Believe it or not, copywriting is one of the most important content-creation skills a designer can possess. If you think about it, design exists to support and deliver content—not the other way aroderstand the purpose that it serves), you’ll be able to better serve your clients and ultimately create better designs. In this article, we’ll cover some helpful copywriting tips for designers to help you build better experiences.</p><p><strong>First things first, understand the nature of the copy you’re writing for. There are some subtle differences between sales (or persuasive) copywriting and UX writing.</strong></p><p>‍</p><ul role="list"><li>Why consistent writing makes you a better designer</li><li>5 soft skills every product designer should master</li><li>The UX Writing Starter-Kit</li></ul><p>‍</p><figure><div><img src="https://cdn.prod.website-files.com/633da0dadd112e64795ba9e1/637b59790376a8662fa4e6de_image%202.png" loading="lazy" alt=""></div><figcaption>illustration by Camille Pagni</figcaption></figure><p>‍</p></div></div>""",
                "image": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bd8c124044d94fd0c4d519_sumup-W3q_BxS5_68-unsplash%20(1).jpg",
                "date": datetime(2025, 2, 25),
                "read_time": 20,
                "likes": 156,
                "comments": 42,
                "featured": True,
                "author_id": 2,
                "category_id": 3  # Education
            },
            {
                "id": 2,
                "title": "New Advancements in Natural Language Processing",
                "excerpt": "Natural Language Processing is bridging the gap between humans and machines. Recent breakthroughs are enabling AI to understand context and nuance in human communication like never before.",
                "content": "Full article content here...",
                "image": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bda57d9b98e98a1e544e81_vackground-com-SfDofjXtxHE-unsplash.jpg",
                "date": datetime(2025, 2, 20),
                "read_time": 15,
                "likes": 89,
                "comments": 23,
                "featured": True,
                "author_id": 1,
                "category_id": 5  # LLM
            },
            {
                "id": 3,
                "title": "Self-Evolved AI Systems: The Future of Autonomous Learning",
                "excerpt": "Explore the new wave of AI-driven personalization and self-adaptive systems that learn and evolve without human intervention.",
                "content": "Full article content here...",
                "image": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bda57d9b98e98a1e544e81_vackground-com-SfDofjXtxHE-unsplash.jpg",
                "date": datetime(2025, 2, 15),
                "read_time": 10,
                "likes": 120,
                "comments": 35,
                "featured": True,
                "author_id": 1,
                "category_id": 8  # Self-Evolved
            },
            {
                "id": 4,
                "title": "AI in Cognitive Technologies is Reshaping Data Interaction",
                "excerpt": "AI in cognitive technologies is reshaping how we interact with data, providing unprecedented insights and automation capabilities.",
                "content": "Full article content here...",
                "image": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bd8c124044d94fd0c4d519_sumup-W3q_BxS5_68-unsplash%20(1).jpg",
                "date": datetime(2025, 2, 10),
                "read_time": 12,
                "likes": 95,
                "comments": 18,
                "featured": False,
                "author_id": 1,
                "category_id": 7  # Cognitive Tech
            },
            {
                "id": 5,
                "title": "Developers Leveraging AI to Automate Coding Tasks",
                "excerpt": "Developers are leveraging AI to automate repetitive coding tasks, increasing productivity and reducing errors.",
                "content": "Full article content here...",
                "image": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bda57d9b98e98a1e544e81_vackground-com-SfDofjXtxHE-unsplash.jpg",
                "date": datetime(2025, 2, 5),
                "read_time": 8,
                "likes": 75,
                "comments": 12,
                "featured": False,
                "author_id": 1,
                "category_id": 4  # Dev
            },
            {
                "id": 6,
                "title": "Environmental Impact of Running Large Language Models",
                "excerpt": "As AI models grow in size and complexity, researchers are exploring ways to minimize their environmental footprint.",
                "content": "Full article content here...",
                "image": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bda57d9b98e98a1e544e81_vackground-com-SfDofjXtxHE-unsplash.jpg",
                "date": datetime(2025, 2, 1),
                "read_time": 18,
                "likes": 110,
                "comments": 28,
                "featured": False,
                "author_id": 1,
                "category_id": 2  # Environment
            },
            {
                "id": 7,
                "title": "Robotics Advancements in Healthcare",
                "excerpt": "Surgical robots and care assistants are transforming patient outcomes and healthcare delivery models.",
                "content": "Full article content here...",
                "image": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bd8c124044d94fd0c4d519_sumup-W3q_BxS5_68-unsplash%20(1).jpg",
                "date": datetime(2025, 1, 25),
                "read_time": 14,
                "likes": 88,
                "comments": 19,
                "featured": False,
                "author_id": 1,
                "category_id": 6  # Robotics
            },
            {
                "id": 8,
                "title": "Breaking News: New AI Research Center Opens in Singapore",
                "excerpt": "A state-of-the-art research facility dedicated to artificial intelligence has opened its doors in Singapore.",
                "content": "Full article content here...",
                "image": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bda57d9b98e98a1e544e81_vackground-com-SfDofjXtxHE-unsplash.jpg",
                "date": datetime(2025, 1, 20),
                "read_time": 7,
                "likes": 65,
                "comments": 8,
                "featured": False,
                "author_id": 1,
                "category_id": 1  # AI News
            }
        ]
        
        # Bookmarks data
        self.bookmarks = [
            {"id": 1, "user_id": 1, "article_id": 2, "date_bookmarked": datetime.now()}
        ]
        
        # Comments data - initialize with sample comments for the first article
        self.comments = [
            {
                "id": 1, 
                "content": "Great article! I especially liked the part about contactless payments and how they've become more important post-pandemic.", 
                "date_posted": datetime(2025, 2, 25, 15, 30), 
                "user_id": 1, 
                "article_id": 1,
                "parent_id": None
            },
            {
                "id": 2, 
                "content": "I'm curious about how blockchain might impact payment processing in the next few years. Any thoughts on this?", 
                "date_posted": datetime(2025, 2, 25, 16, 45), 
                "user_id": 1, 
                "article_id": 1,
                "parent_id": None
            },
            {
                "id": 3, 
                "content": "Blockchain has huge potential for reducing transaction fees and increasing security. I think we'll see major adoption by banks within 2-3 years.", 
                "date_posted": datetime(2025, 2, 25, 17, 20), 
                "user_id": 1, 
                "article_id": 1,
                "parent_id": 2
            }
        ]
    
    # Helper methods to work with the data
    def get_user_by_id(self, user_id):
        for user in self.users:
            if user["id"] == user_id:
                return user
        return None
    
    def get_user_by_email(self, email):
        for user in self.users:
            if user["email"].lower() == email.lower():
                return user
        return None
    
    def get_category_by_id(self, category_id):
        for category in self.categories:
            if category["id"] == category_id:
                return category
        return None
    
    def get_article_by_id(self, article_id):
        for article in self.articles:
            if article["id"] == article_id:
                return article
        return None
    
    def get_articles_by_category(self, category_id):
        return [article for article in self.articles if article["category_id"] == category_id]
    
    def get_featured_articles(self):
        return [article for article in self.articles if article["featured"]]
    
    def get_popular_articles(self, limit=3):
        # Sort by likes and return top N
        return sorted(self.articles, key=lambda x: x["likes"], reverse=True)[:limit]
    
    def get_latest_articles(self, limit=10):
        # Sort by date and return top N
        return sorted(self.articles, key=lambda x: x["date"], reverse=True)[:limit]
    
    def get_bookmarks_by_user(self, user_id):
        bookmarked_ids = [b["article_id"] for b in self.bookmarks if b["user_id"] == user_id]
        return [a for a in self.articles if a["id"] in bookmarked_ids]
    
    def search_articles(self, query):
        query = query.lower()
        return [
            article for article in self.articles 
            if query in article["title"].lower() or query in article["excerpt"].lower()
        ]
    
    def is_article_bookmarked(self, user_id, article_id):
        return any(b["user_id"] == user_id and b["article_id"] == article_id for b in self.bookmarks)
    
    def toggle_bookmark(self, user_id, article_id):
        # Check if bookmark exists
        for i, bookmark in enumerate(self.bookmarks):
            if bookmark["user_id"] == user_id and bookmark["article_id"] == article_id:
                # Remove bookmark
                self.bookmarks.pop(i)
                return {"success": True, "action": "removed"}
        
        # Add new bookmark
        new_id = max([b["id"] for b in self.bookmarks]) + 1 if self.bookmarks else 1
        self.bookmarks.append({
            "id": new_id,
            "user_id": user_id,
            "article_id": article_id,
            "date_bookmarked": datetime.now()
        })
        return {"success": True, "action": "added"}
    
    # Add methods to enrich data with related info
    def enrich_article(self, article):
        # Deep copy to avoid modifying the original
        enriched = dict(article)
        
        # Add author info
        author = self.get_user_by_id(article["author_id"])
        if author:
            enriched["author"] = {
                "id": author["id"],
                "name": author["name"],
                "profile_picture": author["profile_picture"],
                "followers": author["followers"]
            }
        
        # Add category info
        category = self.get_category_by_id(article["category_id"])
        if category:
            enriched["category"] = {
                "id": category["id"],
                "name": category["name"],
                "color": category["color"]
            }
        
        return enriched
    
    def enrich_articles(self, articles):
        return [self.enrich_article(article) for article in articles]

# Initialize data store
data_store = DataStore()

# Session management functions
def is_logged_in():
    return 'user_id' in session

def get_current_user():
    if is_logged_in():
        return data_store.get_user_by_id(session['user_id'])
    return None

# Routes
@app.route("/")
def new_home():
    # Get query parameters for filtering and pagination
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

@app.route('/search')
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
        return redirect(url_for('new_home'))

@app.route('/article/<int:article_id>')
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
    
    # Get comments for this article - using the fixed function
    comments = get_comments_for_article(article_id)
    
    # Check if user is following the author
    is_following = False
    if is_logged_in():
        is_following = is_user_following_author(session['user_id'], article["author_id"])
    
    return render_template(
        'article.html', 
        article=enriched_article, 
        related_articles=enriched_related,
        is_bookmarked=is_bookmarked,
        comments=comments,
        is_following=is_following,
        current_user=get_current_user()
    )

@app.route('/post_comment/<int:article_id>', methods=['POST'])
def post_comment(article_id):
    if not is_logged_in():
        return redirect(url_for('login'))
    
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
    
    return redirect(url_for('article', article_id=article_id))

@app.route('/post_reply/<int:comment_id>', methods=['POST'])
def post_reply(comment_id):
    if not is_logged_in():
        return redirect(url_for('login'))
    
    comment = get_comment_by_id(comment_id)
    if not comment:
        flash('Comment not found', 'error')
        return redirect(url_for('new_home'))
    
    content = request.form.get('reply_content')
    if content:
        # Add reply to data store
        new_reply_id = max([c["id"] for c in data_store.comments]) + 1 if data_store.comments else 1
        data_store.comments.append({
            "id": new_reply_id,
            "content": content,
            "date_posted": datetime.now(),
            "user_id": session['user_id'],
            "article_id": comment["article_id"],
            "parent_id": comment_id
        })
        
        # Update comment count on article
        article = data_store.get_article_by_id(comment["article_id"])
        if article:
            article["comments"] += 1
    
    return redirect(url_for('article', article_id=comment["article_id"]))

@app.route('/like', methods=['POST'])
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

@app.route('/follow', methods=['POST'])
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
    
    # In a real application, you would have a follows table
    # Here we'll simulate following status with a new attribute in data_store
    if not hasattr(data_store, 'follows'):
        data_store.follows = []
    
    # Check if already following
    is_following = is_user_following_author(session['user_id'], author_id)
    
    if is_following:
        # Unfollow logic
        data_store.follows = [f for f in data_store.follows 
                             if not (f['user_id'] == session['user_id'] and f['author_id'] == author_id)]
        author["followers"] = max(0, author["followers"] - 1)  # Ensure we don't go below 0
        action = 'unfollowed'
    else:
        # Follow logic
        data_store.follows.append({
            'user_id': session['user_id'],
            'author_id': author_id,
            'date_followed': datetime.now()
        })
        author["followers"] += 1
        action = 'followed'
    
    return jsonify({
        'success': True, 
        'action': action, 
        'followers': author["followers"]
    })

# Helper functions for the article page
def get_comments_for_article(article_id):
    # Check if the comments data structure exists and has the expected keys
    if not hasattr(data_store, 'comments'):
        data_store.comments = []
    
    # Get top-level comments
    top_comments = []
    for c in data_store.comments:
        # Make sure we have all required keys and matching article_id
        if (isinstance(c, dict) and 
            "article_id" in c and 
            "parent_id" in c and 
            c["article_id"] == article_id and 
            c["parent_id"] is None):
            top_comments.append(c)
    
    # Enrich comments with user info and replies
    enriched_comments = []
    for comment in top_comments:
        enriched = dict(comment)
        user = data_store.get_user_by_id(comment["user_id"])
        if user:
            enriched["user"] = {
                "id": user["id"],
                "name": user["name"],
                "profile_picture": user["profile_picture"]
            }
        
        # Get replies for this comment
        replies = []
        for c in data_store.comments:
            if (isinstance(c, dict) and 
                "parent_id" in c and 
                c["parent_id"] == comment["id"]):
                replies.append(c)
        
        enriched_replies = []
        for reply in replies:
            enriched_reply = dict(reply)
            reply_user = data_store.get_user_by_id(reply["user_id"])
            if reply_user:
                enriched_reply["user"] = {
                    "id": reply_user["id"],
                    "name": reply_user["name"],
                    "profile_picture": reply_user["profile_picture"]
                }
            enriched_replies.append(enriched_reply)
        
        enriched["replies"] = enriched_replies
        enriched_comments.append(enriched)
    
    return enriched_comments

def get_comment_by_id(comment_id):
    if not hasattr(data_store, 'comments'):
        return None
        
    for comment in data_store.comments:
        if isinstance(comment, dict) and "id" in comment and comment["id"] == comment_id:
            return comment
    return None

def is_user_following_author(user_id, author_id):
    # If follows attribute doesn't exist yet, create it
    if not hasattr(data_store, 'follows'):
        data_store.follows = []
        
    # Check if user is following the author
    return any(f['user_id'] == user_id and f['author_id'] == author_id 
              for f in data_store.follows)

@app.route('/bookmark', methods=['POST'])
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

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/search-categories')
def search_categories():
    category = request.args.get('category', '')
    if category:
        matching_categories = [c for c in data_store.categories 
                             if category.lower() in c["name"].lower()]
        
        for category in matching_categories:
            category["article_count"] = len(data_store.get_articles_by_category(category["id"]))
        
        if matching_categories:
            # If exact match found, redirect to that category
            if any(c["name"].lower() == category.lower() for c in matching_categories):
                matched = next(c for c in matching_categories if c["name"].lower() == category.lower())
                return redirect(url_for('new_home', category=matched["name"].lower().replace(' ', '-')))
            
            # Otherwise show search results
            return render_template('category_search.html', 
                                 query=category, 
                                 categories=matching_categories)
    
    # If no query or no results, redirect home
    return redirect(url_for('new_home'))

@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        # In a real application, you would save this to a database
        # or send an email to the site administrators
        
        flash('Thank you for your message! We will get back to you soon.', 'success')
        return redirect(url_for('contact'))
    
    return redirect(url_for('contact'))

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if not is_logged_in():
        return redirect(url_for('login'))
    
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
            return redirect(url_for('profile'))
    
    return render_template('settings.html', user=get_current_user())

@app.route('/update_settings', methods=['POST'])
def update_settings():
    # This route is handled by the settings route, but we're adding it
    # for consistency with the form action in the template
    return redirect(url_for('settings'))

# Add this API endpoint to app.py

@app.route('/api/articles')
def api_articles():
    """API endpoint to get articles by category for AJAX requests"""
    # Get query parameters for filtering and pagination
    selected_category = request.args.get('category', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = 6  # Number of articles per page
    
    # For debugging
    app.logger.info(f"API call: category={selected_category}, page={page}")
    
    # Get category-specific articles with pagination
    if selected_category and selected_category != 'all':
        # Try to match category by name
        category_id = None
        for category in data_store.categories:
            category_slug = category["name"].lower().replace(' ', '-')
            app.logger.info(f"Comparing: {category_slug} with {selected_category}")
            if category_slug == selected_category:
                category_id = category["id"]
                break
        
        if category_id:
            app.logger.info(f"Found category ID: {category_id}")
            category_articles = data_store.get_articles_by_category(category_id)
        else:
            app.logger.info(f"No matching category found: {selected_category}")
            category_articles = data_store.articles
    else:
        app.logger.info("Using all articles")
        category_articles = data_store.articles
    
    # Sort by date (newest first)
    category_articles = sorted(category_articles, key=lambda x: x["date"], reverse=True)
    
    # Paginate the results
    total_articles = len(category_articles)
    total_pages = (total_articles + per_page - 1) // per_page  # Ceiling division
    
    app.logger.info(f"Total articles: {total_articles}, Total pages: {total_pages}")
    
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
    
    app.logger.info(f"Returning {len(enriched_category_articles)} articles")
    return jsonify(response_data)

@app.route('/author/<int:author_id>')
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
        is_following = is_user_following_author(session['user_id'], author_id)
    
    return render_template(
        'author.html', 
        author=author, 
        articles=enriched_articles,
        is_following=is_following,
        current_user=get_current_user()
    )


@app.route('/disclaimer')
def disclaimer():
    return render_template('disclaimer.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if is_logged_in():
        return redirect(url_for('new_home'))
    
    error = None
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = data_store.get_user_by_email(email)
        
        if user and user["password"] == password:  # In a real app, use proper password checking
            session['user_id'] = user["id"]
            return redirect(url_for('new_home'))
        else:
            error = 'Invalid email or password'
    
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('new_home'))

@app.route('/saved_posts')
def saved_posts():
    if not is_logged_in():
        return redirect(url_for('login'))
    
    bookmarked_articles = data_store.get_bookmarks_by_user(session['user_id'])
    enriched_bookmarks = data_store.enrich_articles(bookmarked_articles)
    
    return render_template('saved_posts.html', bookmarked_articles=enriched_bookmarks)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/profile')
def profile():
    """View the current user's profile"""
    if not is_logged_in():
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user = data_store.get_user_by_id(user_id)
    
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('new_home'))
    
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

@app.route('/profile/<int:user_id>')
def view_profile(user_id):
    """View another user's profile"""
    user = data_store.get_user_by_id(user_id)
    
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('new_home'))
    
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
        
        # In a real app, you would check a followers table
        # This is just a placeholder
        is_following = False
    
    return render_template(
        'profile.html',
        user=user,
        user_articles=enriched_articles,
        bookmarked_articles=[],
        is_following=is_following,
        is_own_profile=is_own_profile,
        current_user=get_current_user()
    )

@app.route('/api/follow', methods=['POST'])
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

@app.route('/api/user_articles')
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

@app.route('/categories')
def categories():
    all_categories = data_store.categories
    
    # For each category, count articles
    for category in all_categories:
        category["article_count"] = len(data_store.get_articles_by_category(category["id"]))
    
    return render_template('categories.html', categories=all_categories)

@app.route('/writers')
def writers():
    # For a simple implementation, just return the user who has written articles
    writers = [user for user in data_store.users if any(article["author_id"] == user["id"] for article in data_store.articles)]
    
    return render_template('writers.html', writers=writers)

@app.route('/featured')
def featured():
    featured_articles = data_store.get_featured_articles()
    enriched_featured = data_store.enrich_articles(featured_articles)
    
    return render_template('featured.html', featured_articles=enriched_featured)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == "__main__":
    app.run(debug=True, port=5050)