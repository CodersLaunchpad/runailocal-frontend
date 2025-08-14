from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from .auth_routes import token_required
from models import data_store
from utils import is_logged_in, get_current_user
from settings import settings
import requests

user_blueprint = Blueprint('user', __name__)

@user_blueprint.route('/profile')
@token_required
def profile():
    """View the current user's profile"""
    
        # Get user from session only, bypassing data_store completely
    user = get_current_user()
    
    # Debug: Print user data to see what we're getting
    print(f"DEBUG PROFILE: User data keys: {list(user.keys()) if user else 'None'}")
    print(f"DEBUG PROFILE: Full user data: {user}")
    
    if user:
        # Handle social_media_links field
        social_links = user.get('social_media_links', [])
        print(f"DEBUG PROFILE: social_media_links raw: {social_links}")
        print(f"DEBUG PROFILE: social_media_links type: {type(social_links)}")
        
        # Handle case where social_media_links might be a JSON string
        if isinstance(social_links, str) and social_links.strip():
            try:
                import json
                user['social_media_links'] = json.loads(social_links)
                print(f"DEBUG PROFILE: Parsed JSON string to: {user['social_media_links']}")
            except json.JSONDecodeError as e:
                print(f"DEBUG PROFILE: Failed to parse JSON: {e}")
                user['social_media_links'] = []
        elif not social_links:
            user['social_media_links'] = []
        
        # Handle bio field
        bio = user.get('bio', '')
        print(f"DEBUG PROFILE: bio raw: '{bio}'")
        if not bio:
            user['bio'] = ""
    
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('article.home'))
    
    # Still need to get articles from data_store for now
    user_id = session.get('user_id')
    username= session.get('username')
    
    # Get user's articles safely
    try:
        # Get the author data from the API
        headers = {}
        access_token = session.get('access_token')
        if access_token:
            headers['Authorization'] = f"Bearer {access_token}"
        
        
        # Make second API call to get author's published articles
        articles_response = requests.get(
            f"{settings.API_URL}/articles/?author={username}&published_only=true&article_status=published", 
            headers=headers
        )
        
        if articles_response.status_code != 200:
            print(f"Failed to fetch author articles: {articles_response.text}")
            # We'll continue with empty articles rather than showing an error
            author_articles = []
        else:
            author_articles = articles_response.json()
        
        bookmarked_articles_response = requests.get(
            f"{settings.API_URL}/users/me/bookmarks", 
            headers=headers
        )
        
        if bookmarked_articles_response.status_code != 200:
            print(f"Failed to fetch author articles: {bookmarked_articles_response.text}")
            # We'll continue with empty articles rather than showing an error
            bookmarked_articles = []
        else:
            bookmarked_articles = bookmarked_articles_response.json()
        
                # Make second API call to get author's published articles
        drafts_response = requests.get(
            f"{settings.API_URL}/articles/?author={username}&article_status=draft", 
            headers=headers
        )
        
        if drafts_response.status_code != 200:
            print(f"Failed to fetch author articles: {drafts_response.text}")
            # We'll continue with empty articles rather than showing an error
            drafts = []
        else:
            drafts = drafts_response.json()
        
        archived_response = requests.get(
            f"{settings.API_URL}/articles/?author={username}&article_status=archived", 
            headers=headers
        )
        
        if archived_response.status_code != 200:
            print(f"Failed to fetch author articles: {archived_response.text}")
            # We'll continue with empty articles rather than showing an error
            archived = []
        else:
            archived = archived_response.json()
        
        print('archived: ', archived)
        
        return render_template(
            'profile.html', 
            user=user, 
            user_articles=author_articles,
            is_own_profile=True,
            current_user=user,
            drafts=drafts,
            archived=archived,
            bookmarked_articles=bookmarked_articles
        )
    except requests.RequestException as e:
        print(f"API request failed: {str(e)}")
    

@user_blueprint.route('/user/<author_id>')
def author(author_id):
    """View for an author's profile and their articles"""
    try:
        # Get the author data from the API
        headers = {}
        access_token = session.get('access_token')
        if access_token:
            headers['Authorization'] = f"Bearer {access_token}"
        
        # Make first API call to get author details
        author_response = requests.get(f"{settings.API_URL}/users/user/{author_id}/stats", headers=headers)
        
        if author_response.status_code != 200:
            print(f"Failed to fetch author data: {author_response.text}")
            return render_template('404.html', current_user=get_current_user()), 404
            
        author = author_response.json()
        
        # Debug: Print author data to see what we're getting
        print(f"DEBUG AUTHOR: Author data keys: {list(author.keys()) if author else 'None'}")
        print(f"DEBUG AUTHOR: Full author data: {author}")
        
        if author:
            # Handle social_media_links field
            social_links = author.get('social_media_links', [])
            print(f"DEBUG AUTHOR: social_media_links raw: {social_links}")
            print(f"DEBUG AUTHOR: social_media_links type: {type(social_links)}")
            
            # Handle case where social_media_links might be a JSON string
            if isinstance(social_links, str) and social_links.strip():
                try:
                    import json
                    author['social_media_links'] = json.loads(social_links)
                    print(f"DEBUG AUTHOR: Parsed JSON string to: {author['social_media_links']}")
                except json.JSONDecodeError as e:
                    print(f"DEBUG AUTHOR: Failed to parse JSON: {e}")
                    author['social_media_links'] = []
            elif not social_links:
                author['social_media_links'] = []
            
            # Handle bio field
            bio = author.get('bio', '')
            print(f"DEBUG AUTHOR: bio raw: '{bio}'")
            if not bio:
                author['bio'] = ""
        
        # Make second API call to get author's published articles
        articles_response = requests.get(
            f"{settings.API_URL}/articles/?author={author_id}&article_status=published", 
            headers=headers
        )
        
        if articles_response.status_code != 200:
            print(f"Failed to fetch author articles: {articles_response.text}")
            # We'll continue with empty articles rather than showing an error
            author_articles = []
        else:
            author_articles = articles_response.json()
        
        # Check if current user is following this author
        is_following = False
        current_user = get_current_user()
        
        # if current_user and 'access_token' in session:
        #     # If we have an API for checking follow status, use it

        #     try:
        #         follow_response = requests.get(
        #             f"{settings.API_URL}/users/follow-status?user_id={current_user.get('id')}&author_id={author_id}",
        #             headers=headers
        #         )
                
        #         if follow_response.status_code == 200:
        #             follow_data = follow_response.json()
        #             is_following = follow_data.get('is_following', False)
        #     except Exception as e:
        #         print(f"Error checking follow status: {str(e)}")
        #         # Fallback to data_store if API call fails
        #         try:
        #             is_following = data_store.is_user_following_author(current_user.get('id'), author_id)
        #         except (KeyError, AttributeError, TypeError):
        #             is_following = False
                    
        # Format articles if needed
        for article in author_articles:
            # Convert date strings to datetime objects if needed for template rendering
            # Add any additional formatting needed for the template
            pass
            
        return render_template(
            'author.html', 
            author=author, 
            articles=author_articles,
            is_following=is_following,
            current_user=current_user
        )
    
    except requests.RequestException as e:
        print(f"API request failed: {str(e)}")
        # Fallback to data_store in case of API failure
        try:
            author = data_store.get_user_by_id(author_id)
            if not author:
                return render_template('404.html', current_user=get_current_user()), 404
                
            author_articles = [a for a in data_store.articles if a.get("author_username") == author_id]
            enriched_articles = data_store.enrich_articles(author_articles)
            
            is_following = False
            current_user = get_current_user()
            
            if current_user:
                is_following = data_store.is_user_following_author(current_user.get('id'), author_id)
                
            return render_template(
                'author.html', 
                author=author, 
                articles=enriched_articles,
                is_following=is_following,
                current_user=current_user
            )
        except Exception as ex:
            print(f"Fallback to data_store failed: {str(ex)}")
            flash('Error loading author profile. Please try again later.', 'error')
            return redirect(url_for('article.home'))

@user_blueprint.route('/edit-profile', methods=['GET', 'POST'])
@token_required
def settings_page():
    
    current_user = get_current_user()
    
    if not current_user:
        flash('User not found', 'error')
        return redirect(url_for('article.home'))
    
    if request.method == 'POST':
        # Since we're not relying on data_store, just flash a message
        # In a real application, this would call an API to update the user data
        flash('Profile updated successfully', 'success')
        return redirect(url_for('user.profile'))
    
    return render_template('edit_profile.html', user=current_user, current_user=current_user)

@user_blueprint.route('/update_settings', methods=['POST'])
def update_settings():
    try:
        # Access token for authorization
        access_token = session.get('access_token')
        if not access_token:
            flash('Your session has expired. Please log in again.', 'error')
            return redirect(url_for('user.settings_page'))
        
        headers = {
            'Authorization': f'Bearer {access_token}'
        }
        
        # Initialize empty dict for updated fields
        update_data = {}
        
        # Check each field and only add if it's provided
        username = request.form.get('username')
        if username:
            update_data['username'] = username
            
        email = request.form.get('email')
        if email:
            update_data['email'] = email
            
        first_name = request.form.get('first_name')
        if first_name:
            update_data['first_name'] = first_name
            
        last_name = request.form.get('last_name')
        if last_name:
            update_data['last_name'] = last_name
            
        bio = request.form.get('bio')
        if bio:
            update_data['bio'] = bio
            
        date_of_birth = request.form.get('date_of_birth')
        if date_of_birth:
            update_data['date_of_birth'] = date_of_birth
        
        # Handle social media links
        social_media_links = []
        platform_count = int(request.form.get('social_platform_count', 0))
        
        print(f"DEBUG: social_platform_count = {platform_count}")
        
        for i in range(platform_count):
            label = request.form.get(f'social_label_{i}')
            icon = request.form.get(f'social_icon_{i}')
            url = request.form.get(f'social_url_{i}')
            
            print(f"DEBUG: social_label_{i} = {label}")
            print(f"DEBUG: social_icon_{i} = {icon}")
            print(f"DEBUG: social_url_{i} = {url}")
            
            if label and icon and url:
                social_media_links.append({
                    "label": label,
                    "icon": icon,
                    "url": url
                })
        
        print(f"DEBUG: Final social_media_links = {social_media_links}")
        
        if social_media_links:
            import json
            json_data = json.dumps(social_media_links)
            update_data['social_media_links'] = json_data
            print(f"DEBUG: JSON string sent to API = {json_data}")
        else:
            # Explicitly set empty array if no social media links
            update_data['social_media_links'] = "[]"
        
        # Prepare files dict only if profile picture is uploaded
        files = {}
        if 'profile_picture' in request.files and request.files['profile_picture'].filename:
            profile_picture = request.files['profile_picture']
            files['profile_picture'] = (profile_picture.filename, profile_picture, profile_picture.content_type)
        
        # Only make the API call if there are changes
        if update_data or files:
            update_response = requests.put(
                f"{settings.API_URL}/users/me",
                data=update_data,
                files=files if files else None,  # Only include files if they exist
                headers=headers,
                timeout=300  # 5 minutes timeout for large uploads
            )
            
            # Handle response
            if update_response.status_code in [200, 201]:
                flash('Profile updated successfully', 'success')
            else:
                error_data = update_response.json() if update_response.content else {'detail': 'Unknown error'}
                error_message = error_data.get('detail', 'Unknown error')
                flash(f"Error updating profile: {error_message}", "error")
        else:
            flash('No changes were made to your profile', 'info')
        
        return redirect(url_for('user.settings_page'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        print(f'Error: {str(e)}', 'error')
        return redirect(url_for('user.settings_page'))


@user_blueprint.route('/writers')
def writers():
    # Get search query from URL parameter
    query = request.args.get('q', '')
    
    # Pagination parameters
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 10))
    
    # Initialize users and filters
    users = []
    suggested_users = []
    trending_users = []
    filters = {}
    
    # Process filters from request arguments
    if 'location' in request.args and request.args.get('location'):
        filters['location'] = request.args.get('location')
    
    if 'expertise' in request.args and request.args.get('expertise'):
        filters['expertise'] = request.args.get('expertise')
    
    if 'verified' in request.args:
        filters['verified'] = True
    
    if 'contributors' in request.args:
        filters['contributors'] = True
    
    if 'researchers' in request.args:
        filters['researchers'] = True
    
    
    # Get access token if user is logged in
    access_token = session.get('access_token')
    
    # Prepare headers with access token if available
    headers = {}
    if access_token:
        headers['Authorization'] = f'Bearer {access_token}'
    
    # If there's a search query, fetch matching users from API
    if query:
        try:
            # Build parameters for API request
            params = {
                'query': query,
                'skip': skip,
                'limit': limit
            }
            
            # Add filters to params if any
            for key, value in filters.items():
                params[key] = value
            
            # Make API request with headers
            print('query: ', query)
            response = requests.get(
                f"{settings.API_URL}/search/users?query={query}",
                headers=headers
            )
            
            if response.status_code == 200:
                response_data = response.json()
                users = response_data.get('users', [])
                total_users = response_data.get('total', 0)
                
                # Get suggested users from API
                suggested_response = requests.get(
                    f"{settings.API_URL}/search/users/suggested",
                    params={'limit': 8},
                    headers=headers
                )
                
                if suggested_response.status_code == 200:
                    suggested_users = suggested_response.json().get('users', [])
            else:
                # Handle API error
                users = []
                suggested_users = []
                total_users = 0
                
        except requests.RequestException:
            # Handle request exception
            users = []
            suggested_users = []
            total_users = 0
    else:
        # If no query, fetch trending users from API
        try:
            trending_response = requests.get(
                f"{settings.API_URL}/users/trending",
                params={'limit': 12},
                headers=headers
            )
            
            if trending_response.status_code == 200:
                trending_users = trending_response.json().get('users', [])
            else:
                trending_users = []
                
        except requests.RequestException:
            trending_users = []
    
    # Get current user
    current_user = get_current_user()
    print('users:\n', users)
    return render_template(
        'user_search.html', 
        query=query,
        users=users, 
        suggested_users=suggested_users,
        trending_users=trending_users,
        filters=filters,
        current_user=current_user
    )