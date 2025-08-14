from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, flash
import requests
from models import data_store
from utils import is_logged_in, get_current_user
from routes.auth_routes import token_required, check_role
from functools import wraps
from settings import settings

admin_blueprint = Blueprint('admin', __name__)

@admin_blueprint.route('/admin')
@check_role('admin')
def admin_dashboard():
    """Admin Dashboard - Home page for admins"""
    current_user = get_current_user()
    
    # Set up headers for API requests
    headers = {'Content-Type': 'application/json'}
    if 'access_token' in session:
        headers['Authorization'] = f"Bearer {session['access_token']}"
    
    # Initialize data containers
    pending_articles = []
    users = []
    all_articles = []
    categories = []
    spotlight_articles = []
    featured_articles = []
    
    # Fetch pending articles from API
    try:
        pending_response = requests.get(f"{settings.API_URL}/articles/?article_status=pending", headers=headers)
        if pending_response.status_code == 200:
            pending_articles = pending_response.json()
        else:
            print(f"Error fetching pending articles: {pending_response.status_code}")
    except Exception as e:
        print(f"Error fetching pending articles: {str(e)}")
    
    # Fetch all users from API
    try:
        users_response = requests.get(f"{settings.API_URL}/users/", headers=headers)
        if users_response.status_code == 200:
            users = users_response.json()
            
            # Fetch article counts for each user
            for user in users:
                # Initialize counts
                user['post_count'] = 0
                user['pending_count'] = 0
                
                # Get user's published article count
                try:
                    published_count_response = requests.get(
                        f"{settings.API_URL}/articles/?author={user.get('username')}&article_status=published", 
                        headers=headers
                    )
                    if published_count_response.status_code == 200:
                        published_articles = published_count_response.json()
                        user['post_count'] = len(published_articles)
                except Exception as e:
                    print(f"Error fetching published count for user {user.get('username')}: {str(e)}")
                
                # Get user's pending article count
                try:
                    pending_count_response = requests.get(
                        f"{settings.API_URL}/articles/?author={user.get('username')}&article_status=pending", 
                        headers=headers
                    )
                    if pending_count_response.status_code == 200:
                        pending_user_articles = pending_count_response.json()
                        user['pending_count'] = len(pending_user_articles)
                except Exception as e:
                    print(f"Error fetching pending count for user {user.get('username')}: {str(e)}")
                
                # Set default role if not specified
                if 'role' not in user:
                    user['role'] = 'admin' if user.get('username') in ['admin', 'asil_test'] else 'writer'
        else:
            print(f"Error fetching users: {users_response.status_code}")
    except Exception as e:
        print(f"Error fetching users: {str(e)}")
    
    # Fetch all articles (published + rejected)
    try:
        # Get published articles
        published_response = requests.get(f"{settings.API_URL}/articles/?article_status=published", headers=headers)
        published_articles = []
        if published_response.status_code == 200:
            published_articles = published_response.json()
            for article in published_articles:
                article['status'] = 'approved'  # Set status for template
        
        # Get rejected articles
        rejected_response = requests.get(f"{settings.API_URL}/articles/?article_status=rejected", headers=headers)
        rejected_articles = []
        if rejected_response.status_code == 200:
            rejected_articles = rejected_response.json()
            for article in rejected_articles:
                article['status'] = 'rejected'  # Set status for template
        
        # Combine all articles
        all_articles = published_articles + rejected_articles
        
        # Filter spotlight articles from published articles
        spotlight_articles = [article for article in published_articles if article.get('is_spotlight')]
        
        # Filter featured/popular articles from published articles
        featured_articles = [article for article in published_articles if article.get('is_popular')]
    except Exception as e:
        print(f"Error fetching articles: {str(e)}")
    
    # Fetch categories from the API
    try:
        categories_response = requests.get(f"{settings.API_URL}/categories", headers=headers)
        if categories_response.status_code == 200:
            categories = categories_response.json()
            
            # Get article counts for each category
            for category in categories:
                try:
                    category_id = category.get('id')
                    category_articles_response = requests.get(
                        f"{settings.API_URL}/articles/?category={category_id}", 
                        headers=headers
                    )
                    if category_articles_response.status_code == 200:
                        category_articles = category_articles_response.json()
                        category['article_count'] = len(category_articles)
                    else:
                        category['article_count'] = 0
                except Exception as e:
                    print(f"Error fetching article count for category {category.get('id')}: {str(e)}")
                    category['article_count'] = 0
        else:
            print(f"Error fetching categories: {categories_response.status_code}")
    except Exception as e:
        print(f"Error fetching categories: {str(e)}")
    return render_template(
        'admin.html',
        pending_articles=pending_articles,
        users=users,
        all_articles=all_articles,
        categories=categories,
        spotlight_articles=spotlight_articles,
        featured_articles=featured_articles,
        current_user=current_user
    )

@admin_blueprint.route('/admin/approve-article', methods=['POST'])
@check_role('admin')
def approve_article():
    """API endpoint to approve an article"""
    data = request.json
    article_id = data.get('article_id')
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    # Find the article
    article = data_store.get_article_by_id(article_id)
    if not article:
        return jsonify({'success': False, 'message': 'Article not found'}), 404
    
    # Update the article status
    article['status'] = 'approved'
    
    return jsonify({'success': True, 'message': 'Article approved successfully'})

@admin_blueprint.route('/admin/reject-article', methods=['POST'])
@check_role('admin')
def reject_article():
    """API endpoint to reject an article"""
    data = request.json
    article_id = data.get('article_id')
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    # Find the article
    article = data_store.get_article_by_id(article_id)
    if not article:
        return jsonify({'success': False, 'message': 'Article not found'}), 404
    
    # Update the article status
    article['status'] = 'rejected'
    
    return jsonify({'success': True, 'message': 'Article rejected successfully'})

@admin_blueprint.route('/admin/delete-article', methods=['POST'])
@check_role('admin')
def delete_article():
    """API endpoint to delete an article"""
    data = request.json
    article_id = data.get('article_id')
    
    if not article_id:
        return jsonify({'success': False, 'message': 'Article ID is required'}), 400
    
    # Find the article index
    article_index = None
    for i, article in enumerate(data_store.articles):
        if article.get('id') == article_id:
            article_index = i
            break
    
    if article_index is None:
        return jsonify({'success': False, 'message': 'Article not found'}), 404
    
    # Remove the article
    data_store.articles.pop(article_index)
    
    return jsonify({'success': True, 'message': 'Article deleted successfully'})

@admin_blueprint.route('/admin/delete-user', methods=['POST'])
@check_role('admin')
def delete_user():
    """API endpoint to delete a user"""
    data = request.json
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'success': False, 'message': 'User ID is required'}), 400
    
    # Don't allow deleting your own account
    current_user = get_current_user()
    if current_user and current_user.get('id') == user_id:
        return jsonify({'success': False, 'message': 'You cannot delete your own account'}), 400
    
    # Set up headers for API request
    headers = {'Content-Type': 'application/json'}
    if 'access_token' in session:
        headers['Authorization'] = f"Bearer {session['access_token']}"
    
    try:
        # Make DELETE request to API
        response = requests.delete(f"{settings.API_URL}/users/{user_id}", headers=headers)
        
        if response.status_code == 200 or response.status_code == 204:
            return jsonify({'success': True, 'message': 'User deleted successfully'})
        else:
            try:
                error_data = response.json()
                message = error_data.get('detail', 'Failed to delete user')
            except:
                message = f"Failed to delete user (Status code: {response.status_code})"
            return jsonify({'success': False, 'message': message}), response.status_code
            
    except Exception as e:
        print(f"Error deleting user: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@admin_blueprint.route('/admin/edit-user/<user_id>', methods=['GET', 'POST'])
@token_required
@check_role('admin')
def edit_user(user_id):
    """Page to edit user details"""
    # Set up headers for API requests
    headers = {}
    if 'access_token' in session:
        headers['Authorization'] = f"Bearer {session['access_token']}"
    
    try:
        # Get user data from API
        response = requests.get(f"{settings.API_URL}/users/{user_id}", headers=headers)
        
        if response.status_code != 200:
            flash('User not found', 'error')
            return redirect(url_for('admin.admin_dashboard'))
            
        user = response.json()
        
        if request.method == 'POST':
            # Prepare form data
            form_data = {
                "username": request.form.get('username', user.get('username')),
                "email": request.form.get('email', user.get('email')),
                "first_name": request.form.get('first_name', user.get('first_name')),
                "last_name": request.form.get('last_name', user.get('last_name')),
                "bio": request.form.get('bio', user.get('bio', '')),
                "date_of_birth": request.form.get('date_of_birth', user.get('date_of_birth', ''))
            }
            
            # Handle social media links
            social_media_links = []
            platform_count = int(request.form.get('social_platform_count', 0))
            
            print(f"DEBUG ADMIN: social_platform_count = {platform_count}")
            
            for i in range(platform_count):
                label = request.form.get(f'social_label_{i}')
                icon = request.form.get(f'social_icon_{i}')
                url = request.form.get(f'social_url_{i}')
                
                print(f"DEBUG ADMIN: social_label_{i} = {label}")
                print(f"DEBUG ADMIN: social_icon_{i} = {icon}")
                print(f"DEBUG ADMIN: social_url_{i} = {url}")
                
                if label and icon and url:
                    social_media_links.append({
                        "label": label,
                        "icon": icon,
                        "url": url
                    })
            
            print(f"DEBUG ADMIN: Final social_media_links = {social_media_links}")
            
            if social_media_links:
                import json
                json_data = json.dumps(social_media_links)
                form_data['social_media_links'] = json_data
                print(f"DEBUG ADMIN: JSON string sent to API = {json_data}")
            
            # Prepare files for upload
            files = {}
            if 'profile_picture' in request.files:
                profile_picture = request.files['profile_picture']
                if profile_picture.filename:
                    files['profile_picture'] = (
                        profile_picture.filename,
                        profile_picture.stream,
                        profile_picture.content_type
                    )
            
            # Update user via API
            update_response = requests.put(
                f"{settings.API_URL}/users/{user_id}",
                data=form_data,
                files=files,
                headers=headers
            )
            
            if update_response.status_code == 200:
                flash('User updated successfully', 'success')
                return redirect(url_for('admin.admin_dashboard'))
            else:
                try:
                    error_data = update_response.json()
                    error_msg = error_data.get('detail', 'Failed to update user')
                except:
                    error_msg = f"Failed to update user (Status code: {update_response.status_code})"
                    
                flash(f'Error: {error_msg}', 'error')
        
        return render_template(
            'edit_user.html',
            user=user,
            current_user=get_current_user()
        )
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin.admin_dashboard'))

# DEPRICATED
# @admin_blueprint.route('/admin/edit-article/<article_id>', methods=['GET', 'POST'])
# @check_role('admin')
# def edit_article(article_id):
#     """Page to edit article details"""
#     try:
#         # Set up headers for API requests
#         headers = {'Content-Type': 'application/json'}
#         if 'access_token' in session:
#             headers['Authorization'] = f"Bearer {session['access_token']}"
        
#         # Get article data from API
#         article_response = requests.get(
#             f"{settings.API_URL}/articles/{article_id}",
#             headers=headers
#         )
        
#         if article_response.status_code != 200:
#             flash('Article not found', 'error')
#             return redirect(url_for('admin.admin_dashboard'))
            
#         article = article_response.json()
        
#         # Get categories for the form
#         categories_response = requests.get(
#             f"{settings.API_URL}/categories",
#             headers=headers
#         )
#         categories = categories_response.json() if categories_response.status_code == 200 else []
        
#         if request.method == 'POST':
#             # Collect form data
#             updated_article = {
#                 'name': request.form.get('title', article.get('name')),
#                 'excerpt': request.form.get('excerpt', article.get('excerpt')),
#                 'content': request.form.get('content', article.get('content')),
#                 'read_time': int(request.form.get('read_time', article.get('read_time', 0))),
#                 'category_id': request.form.get('category_id', article.get('category_id')),
#                 'status': request.form.get('status', article.get('status')),
#                 'is_spotlight': 'is_spotlight' in request.form,
#                 'is_popular': 'is_popular' in request.form
#             }
            
#             # Only update slug if provided and changed
#             new_slug = request.form.get('slug')
#             if new_slug and new_slug != article.get('slug'):
#                 updated_article['slug'] = new_slug
            
#             # Prepare files dict if image is uploaded
#             files = {}
#             if 'main_image' in request.files and request.files['main_image'].filename:
#                 main_image = request.files['main_image']
#                 files['image_file'] = (main_image.filename, main_image, main_image.content_type)
            
#             # Make the update request to the API
#             update_response = requests.put(
#                 f"{settings.API_URL}/articles/{article_id}",
#                 data=updated_article,
#                 files=files,
#                 headers=headers,
#                 timeout=300  # 5 minutes timeout for large uploads
#             )
            
#             if update_response.status_code in [200, 201]:
#                 flash('Article updated successfully', 'success')
#                 return redirect(url_for('admin.admin_dashboard'))
#             else:
#                 error_data = update_response.json() if update_response.content else {'detail': 'Unknown error'}
#                 error_message = error_data.get('detail', 'Unknown error')
#                 flash(f"Error updating article: {error_message}", "error")
        
#         return render_template(
#             'article_update.html',
#             article=article,
#             categories=categories,
#             current_user=get_current_user(),
#             is_admin=True
#         )
        
#     except Exception as e:
#         flash(f'Error: {str(e)}', 'error')
#         return redirect(url_for('admin.admin_dashboard'))

@admin_blueprint.route('/admin/get-category/<int:category_id>')
@check_role('admin')
def get_category(category_id):
    """API endpoint to get a single category by ID"""
    try:
        headers = {'Content-Type': 'application/json'}
        if 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
            
        response = requests.get(f"{settings.API_URL}/categories/{category_id}", headers=headers)
        
        if response.status_code == 200:
            category_data = response.json()
            return jsonify({'success': True, 'category': category_data})
        else:
            return jsonify({'success': False, 'message': 'Category not found'}), 404
    except Exception as e:
        print(f"Error fetching category: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@admin_blueprint.route('/admin/add-category', methods=['POST'])
@check_role('admin')
def add_category():
    """API endpoint to add a new category"""
    try:
        # Get the data from the request
        data = request.json
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({'success': False, 'message': 'Category name is required'}), 400
        
        if not data.get('slug'):
            return jsonify({'success': False, 'message': 'Category slug is required'}), 400
        
        # Create the API request to your backend
        access_token = session.get('access_token')
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Prepare the data for the API
        category_data = {
            'name': data.get('name'),
            'slug': data.get('slug')
        }
        
        # Add optional fields if they exist
        if data.get('description'):
            category_data['description'] = data.get('description')
        
        if data.get('icon_url'):
            category_data['icon_url'] = data.get('icon_url')
        
        if data.get('color'):
            category_data['color'] = data.get('color')
        
        # Make the request to the backend API
        response = requests.post(f"{settings.API_URL}/categories/", json=category_data, headers=headers)
        
        # Handle the response
        if response.status_code == 201 or response.status_code == 200:
            return jsonify({
                'success': True,
                'message': 'Category added successfully',
                'category': response.json()
            })
        else:
            error_data = response.json()
            return jsonify({
                'success': False, 
                'message': error_data.get('detail', 'Failed to add category')
            }), response.status_code
            
    except Exception as e:
        print(f"Error adding category: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@admin_blueprint.route('/admin/add-admin', methods=['POST'])
@check_role('admin')
def add_admin():
    """API endpoint to add a new admin user"""
    try:
        # Get the data from the request
        data = request.json
        
        # Validate required fields
        if not data.get('username'):
            return jsonify({'success': False, 'message': 'Username is required'}), 400
        
        if not data.get('email'):
            return jsonify({'success': False, 'message': 'Email is required'}), 400
        
        if not data.get('password'):
            return jsonify({'success': False, 'message': 'Password is required'}), 400
            
        if not data.get('date_of_birth'):
            return jsonify({'success': False, 'message': 'Date of birth is required'}), 400
        
        # Create the API request to your backend
        access_token = session.get('access_token')
        headers = {
            'Accept': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Prepare form data
        form_data = {
            'username': data.get('username'),
            'email': data.get('email'),
            'password': data.get('password'),
            'date_of_birth': data.get('date_of_birth'),
            'user_type': 'admin'  # Set user_type as admin
        }
        
        # Add optional fields if they exist
        if data.get('first_name'):
            form_data['first_name'] = data.get('first_name')
        if data.get('last_name'):
            form_data['last_name'] = data.get('last_name')
        if data.get('region'):
            form_data['region'] = data.get('region')
            
        # Handle profile picture if provided
        files = {}
        if data.get('profile_picture'):
            files['profile_picture'] = data.get('profile_picture')
        
        # Make the request to the backend API
        response = requests.post(
            f"{settings.API_URL}/users/register",
            data=form_data,
            files=files,
            headers=headers
        )
        
        # Handle the response
        if response.status_code == 201 or response.status_code == 200:
            return jsonify({
                'success': True,
                'message': 'Admin added successfully',
                'user': response.json()
            })
        else:
            error_data = response.json()
            return jsonify({
                'success': False, 
                'message': error_data.get('detail', 'Failed to add admin')
            }), response.status_code
            
    except Exception as e:
        print(f"Error adding admin: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@admin_blueprint.route('/admin/update-category/<category_id>', methods=['POST'])
@check_role('admin')
def update_category(category_id):
    """API endpoint to update category details"""
    try:
        # Get headers for API requests
        headers = {'Content-Type': 'application/json'}
        if 'access_token' in session:
            headers['Authorization'] = f"Bearer {session['access_token']}"
        
        # Get the data from the request
        data = request.form.to_dict()
        
        # Validate required fields
        if not data.get('name'):
            flash('Category name is required', 'error')
            return redirect(url_for('admin.admin_dashboard'))
        
        if not data.get('slug'):
            flash('Category slug is required', 'error')
            return redirect(url_for('admin.admin_dashboard'))
        
        # Prepare the category data
        category_data = {
            'name': data.get('name'),
            'slug': data.get('slug'),
            'description': data.get('description', ''),
            'icon_url': data.get('icon_url', ''),
            'color': data.get('color', '#b8e986')
        }
        
        # Determine if this is a new category or an update
        if category_id == 'new':
            # Create new category
            response = requests.post(
                f"{settings.API_URL}/categories/", 
                json=category_data, 
                headers=headers
            )
        else:
            # Update existing category
            response = requests.put(
                f"{settings.API_URL}/categories/{category_id}", 
                json=category_data, 
                headers=headers
            )
        
        if response.status_code in [200, 201]:
            flash('Category saved successfully', 'success')
            return redirect(url_for('admin.admin_dashboard'))
        else:
            try:
                error_data = response.json()
                error_msg = error_data.get('detail', 'Failed to save category')
            except:
                error_msg = f"Failed to save category (Status code: {response.status_code})"
            
            flash(f'Error: {error_msg}', 'error')
            return redirect(url_for('admin.admin_dashboard'))
            
    except Exception as e:
        print(f"Error saving category: {str(e)}")
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin.admin_dashboard'))

@admin_blueprint.route('/admin/delete-category', methods=['POST'])
@check_role('admin')
def delete_category():
    """API endpoint to delete a category"""
    try:
        data = request.json
        category_id = data.get('category_id')
        
        if not category_id:
            return jsonify({'success': False, 'message': 'Category ID is required'}), 400
        
        # Create the API request to your backend
        access_token = session.get('access_token')
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
        
        # Make the request to the backend API with category_id as a URL parameter
        response = requests.delete(f"{settings.API_URL}/categories/{category_id}", headers=headers)
        
        # Handle the response
        if response.status_code == 200 or response.status_code == 204:
            return jsonify({
                'success': True,
                'message': 'Category deleted successfully'
            })
        else:
            try:
                error_data = response.json()
                message = error_data.get('detail', 'Failed to delete category')
            except:
                # Handle case where response might not contain JSON
                message = f"Failed to delete category (Status code: {response.status_code})"
                
            return jsonify({
                'success': False, 
                'message': message
            }), response.status_code
            
    except Exception as e:
        print(f"Error deleting category: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500