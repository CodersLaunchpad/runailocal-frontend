from flask import Blueprint, render_template, request, redirect, url_for
from models import data_store
from utils import get_current_user

category_blueprint = Blueprint('category', __name__)

@category_blueprint.route('/categories')
def categories():
    all_categories = data_store.categories
    
    # For each category, count articles
    for category in all_categories:
        category["article_count"] = len(data_store.get_articles_by_category(category["id"]))
    
    return render_template('categories.html', categories=all_categories)

@category_blueprint.route('/search-categories')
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
                return redirect(url_for('article.home', category=matched["name"].lower().replace(' ', '-')))
            
            # Otherwise show search results
            return render_template('category_search.html', 
                                 query=category, 
                                 categories=matching_categories)
    
    # If no query or no results, redirect home
    return redirect(url_for('article.home'))