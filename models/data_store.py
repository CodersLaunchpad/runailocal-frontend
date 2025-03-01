from datetime import datetime

class DataStore:
    def __init__(self):
        # Users data
        self.users = [
            {
                "id": 1,
                "username": "saif_r",
                "first_name":"Saif",
                "last_name":"Rana",
                "email": "demo@runai.local",
                "password": "password123",  # In a real app, this would be hashed
                "bio":"He is a good guy talking about AI",
                "profile_picture": "https://cdn.prod.website-files.com/67bd73c1ed499e586a279984/67bdbcb30e9515a8f0b92dbe_image5.jpeg",
                "followers": 1000000
            },
            {
                "id": "67c0866838bf4f1083d273df",
                "username": "asil_bastaki",
                "first_name":"Asil",
                "last_name":"Nasiri",
                "email": "demo@runai.local",
                "bio":"No bio",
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
                "author_id": "67c0866838bf4f1083d273df",
                "author_username": "asil_bastaki",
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
"author_username": "saif_r",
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
"author_username": "saif_r",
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
"author_username": "saif_r",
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
"author_username": "saif_r",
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
"author_username": "saif_r",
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
"author_username": "saif_r",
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
"author_username": "saif_r",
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
    
    # Initialize follows list
        self.follows = []
    
    # Helper methods to work with the data
    def get_user_by_id(self, user_id):
        for user in self.users:
            if user["id"] == user_id:
                return user
            if user["username"] == user_id:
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
        """
        Search for articles by query string, matching against title, excerpt, and content
        Returns articles sorted by relevance (title matches first, then excerpt, then content)
        """
        query = query.lower()
        
        # Articles where query matches title (highest priority)
        title_matches = []
        # Articles where query matches excerpt (medium priority)
        excerpt_matches = []
        # Articles where query matches content (lowest priority)
        content_matches = []
        
        for article in self.articles:
            title = article["title"].lower()
            excerpt = article["excerpt"].lower()
            content = article.get("content", "").lower()
            
            # Check for matches in priority order
            if query in title:
                title_matches.append(article)
            elif query in excerpt:
                excerpt_matches.append(article)
            elif query in content:
                content_matches.append(article)
        
        # Combine results in priority order
        return title_matches + excerpt_matches + content_matches
    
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
                "username": author["username"],
                "first_name": author["first_name"],
                "last_name": author["last_name"],
                "bio": author["bio"],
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
    
    def get_comment_by_id(self, comment_id):
        for comment in self.comments:
            if comment["id"] == comment_id:
                return comment
        return None

    def get_comments_for_article(self, article_id):
        # Check if the comments attribute exists
        if not hasattr(self, 'comments'):
            self.comments = []
        
        # Get top-level comments
        top_comments = [c for c in self.comments 
                      if c["article_id"] == article_id and c["parent_id"] is None]
        
        # Enrich comments with user info and replies
        enriched_comments = []
        for comment in top_comments:
            enriched = dict(comment)
            user = self.get_user_by_id(comment["user_id"])
            if user:
                enriched["user"] = {
                    "id": user["id"],
                    "username": user["username"],
                    "profile_picture": user["profile_picture"]
                }
            
            # Get replies for this comment
            replies = [c for c in self.comments if c["parent_id"] == comment["id"]]
            
            enriched_replies = []
            for reply in replies:
                enriched_reply = dict(reply)
                reply_user = self.get_user_by_id(reply["user_id"])
                if reply_user:
                    enriched_reply["user"] = {
                        "id": reply_user["id"],
                        "username": reply_user["username"],
                        "profile_picture": reply_user["profile_picture"]
                    }
                enriched_replies.append(enriched_reply)
            
            enriched["replies"] = enriched_replies
            enriched_comments.append(enriched)
        
        return enriched_comments
    
    def add_comment(self, content, user_id, article_id, parent_id=None):
        new_comment_id = max([c["id"] for c in self.comments]) + 1 if self.comments else 1
        
        comment = {
            "id": new_comment_id,
            "content": content,
            "date_posted": datetime.now(),
            "user_id": user_id,
            "article_id": article_id,
            "parent_id": parent_id
        }
        
        self.comments.append(comment)
        
        # Update comment count on article
        article = self.get_article_by_id(article_id)
        if article:
            article["comments"] += 1
            
        return comment
    
    def is_user_following_author(self, user_id, author_id):
        return any(f['user_id'] == user_id and f['author_id'] == author_id 
                for f in self.follows)
    
    def toggle_follow(self, user_id, author_id):
        is_following = self.is_user_following_author(user_id, author_id)
        
        if is_following:
            # Unfollow logic
            self.follows = [f for f in self.follows 
                           if not (f['user_id'] == user_id and f['author_id'] == author_id)]
            author = self.get_user_by_id(author_id)
            if author:
                author["followers"] = max(0, author["followers"] - 1)  # Ensure we don't go below 0
            return "unfollowed"
        else:
            # Follow logic
            self.follows.append({
                'user_id': user_id,
                'author_id': author_id,
                'date_followed': datetime.now()
            })
            author = self.get_user_by_id(author_id)
            if author:
                author["followers"] += 1
            return "followed"
    


# Create a singleton instance that can be imported elsewhere
data_store = DataStore()

# Make sure it's explicitly available for import
__all__ = ['DataStore', 'data_store', 'get_comments_for_article']