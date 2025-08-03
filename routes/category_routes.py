from flask import Blueprint, current_app, jsonify, render_template, request, redirect, url_for
import requests
from models import data_store
from utils import get_current_user
from settings import settings

category_blueprint = Blueprint('category', __name__)

@category_blueprint.route('/categories')
def categories():
    all_categories = data_store.categories
    
    # For each category, count articles and add metadata
    for category in all_categories:
        category["article_count"] = len(data_store.get_articles_by_category(category["id"]))
        # Add default description if not present
        if "description" not in category:
            category["description"] = f"Explore articles and insights in the {category['name']} category."
        # Add slug if not present
        if "slug" not in category:
            category["slug"] = category["name"].lower().replace(' ', '-')
    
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

@category_blueprint.route('/categories/list', methods=['GET'])
def get_all_categories():
    """API endpoint to get categories from FastAPI."""
    try:
        print("getting categories")
        headers = {'Content-Type': 'application/json'}
        print("settings url: ", settings.API_URL)
        # Fix the URL to correctly point to the /categories endpoint on FastAPI
        response = requests.get(f"{settings.API_URL}/categories", headers=headers)
        print("category response", response.json())
        response.raise_for_status()
        return jsonify(response.json())
    except requests.RequestException as e:
        current_app.logger.error(f"Error fetching categories: {str(e)}")
        return jsonify({"error": "Failed to fetch categories"}), 500