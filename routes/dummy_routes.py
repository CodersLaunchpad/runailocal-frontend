"""
THIS FILE IS A DUMMY PAGE FOR CREATING DUMMY FETCH REQUESTS THAT CAN BE HOSTED HERE

FEEL FREE TO MAKE MORE DUMMY BLUEPRINTS BUT PREPEND "dummy_" TO THE FILE NAME

E.G. 'dummy_auth_routes.py', 'dummy_article_routes.py', dummy_user_routes.py'

THE PURPOSE OF THESE ROUTES IS LARGELY TO RETURN DUMMY DATA AND ALSO CONFIRM THE FRONTEND FETCH ARE SENDING THE DATA CORRECTLY, IT HELPS TO BE NON BLOCK TO THOSE WORKING ON THE WEBPAGES

WHEN YOU DO THE ROUTES PROPERLY AND HAVE THEN CONNECT TO THE BACKEND YOU WOULD COMMENT THE ROUTES OUT HERE AND MOVE THEM TO THE PROPER ROUTES FILE

E.G. 'auth_routes.py', 'article_routes.py', user_routes.py'
"""
from flask import Blueprint, current_app, jsonify
from routes.auth_routes import token_required, check_role

dummy_blueprint = Blueprint('dummy', __name__)

@dummy_blueprint.route('/quote_data')
def quote_data_global_access_route():
    """
    THIS IS AN UNPROTECTED ROUTE, SO ANYONE CAN ACCESS
    """
    # data = dummydata.get_quote_data()
    data = {"foo" : "bar"}
    return jsonify(data)

@dummy_blueprint.route('/quote_data')
@token_required
def quote_data_token_required_route():
    """
    THE '@token_required' DECORATOR MEANS THIS IS A PROTECTED ROUTE, IF NOT LOGGED IN WITH A VALID TOKEN THEN WILL BE REFUSED ENTRY TO THE ROUTE
    """
    # data = dummydata.get_quote_data()
    data = {"foo" : "bar"}
    return jsonify(data)

@dummy_blueprint.route('/quote_data')
@check_role('admin')
def quote_data_admin_only_route():
    """
    THIS ROUTE ALLOWS ONLY FOR AN ADMIN TO ACCESS IN THIS CASE, YOU CAN SPECIFY THE USER ROLE YOU WANT TO ONLY HAVE ACCESS TO THIS ROUTE
    """
    # data = dummydata.get_quote_data()
    data = {"foo" : "bar"}
    return jsonify(data)

@dummy_blueprint.route('/quote_data')
@token_required
@check_role('admin')
def quote_data_admin_and_valid_token_route():
    """
    THIS ROUTE ONLY ALLOWS FOR USERS WHO ARE ADMINS AND ALSO HAVE A VALID, NON EXPIRED TOKEN
    """
    # data = dummydata.get_quote_data()
    data = {"foo" : "bar"}
    return jsonify(data)

# @dummy_blueprint.route('/featured')
# def featured():
#     featured_articles = data_store.get_featured_articles()
#     enriched_featured = data_store.enrich_articles(featured_articles)
    
#     return render_template('featured.html', featured_articles=enriched_featured)

# @dummy_blueprint.route('/saved_posts')
# def saved_posts():
#     if not is_logged_in():
#         return redirect(url_for('static.login'))
    
#     bookmarked_articles = data_store.get_bookmarks_by_user(session['user_id'])
#     enriched_bookmarks = data_store.enrich_articles(bookmarked_articles)
    
#     return render_template('saved_posts.html', bookmarked_articles=enriched_bookmarks)