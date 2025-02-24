# app.py
from flask import Flask, render_template, request, jsonify
from datetime import datetime, timedelta
import random

app = Flask(__name__)

# Sample news data
def generate_fake_news():
    categories = ["FinTech", "Computer Vision", "LLM", "Text To Speech", "Quantum"]
    titles = [
        "Innovations in AI: Shaping the Future of Technology",
        "In A Groundbreaking Development For Consumers And Businesses Alike, The Latest Advancements In Card Payment Technology Are Set To Revolutionize The Way We Transact",
        "New Research Shows Promising Results in AI-driven Healthcare Solutions",
        "The Evolution of Natural Language Processing in Modern Applications",
        "How Quantum Computing is Transforming Data Analysis Capabilities"
    ]
    
    description = "In the ever-evolving tech landscape, artificial intelligence continues to lead the charge with groundbreaking advancements..."
    
    today = datetime.now()
    
    articles = []
    for i in range(20):
        days_ago = random.randint(0, 10)
        date = today - timedelta(days=days_ago)
        formatted_date = date.strftime("%B %d, %Y")
        
        articles.append({
            "id": i + 1,
            "title": random.choice(titles),
            "category": random.choice(categories),
            "author": "Saif Rana",
            "description": description,
            "date": formatted_date,
            "read_time": f"{random.randint(5, 20)} Minutes To Read",
            "likes": random.randint(50, 200),
            "comments": random.randint(10, 50),
            "featured": i < 3  # First 3 articles are featured
        })
    
    return articles

@app.route('/')
def home():
    articles = generate_fake_news()
    featured_articles = [article for article in articles if article["featured"]]
    popular_articles = articles[:6]  # First 6 articles as popular
    
    return render_template('index_claude.html', 
                          featured_articles=featured_articles,
                          popular_articles=popular_articles,
                          all_articles=articles,
                          categories=["All", "LLM", "Computer Vision", "Text To Speech", "FinTech", "Quantum"])

@app.route('/search')
def search():
    query = request.args.get('query', '')
    articles = generate_fake_news()
    
    if query:
        results = [article for article in articles if query.lower() in article["title"].lower() or query.lower() in article["description"].lower()]
    else:
        results = []
        
    return jsonify(results)

@app.route('/category/<category>')
def category(category):
    articles = generate_fake_news()
    
    if category.lower() == "all":
        filtered_articles = articles
    else:
        filtered_articles = [article for article in articles if article["category"].lower() == category.lower()]
        
    return render_template('category.html', 
                          category=category,
                          articles=filtered_articles,
                          categories=["All", "LLM", "Computer Vision", "Text To Speech", "FinTech", "Quantum"])

if __name__ == '__main__':
    app.run(debug=True, port=5050)