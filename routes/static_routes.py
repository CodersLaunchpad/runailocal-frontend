from flask import Blueprint, render_template, request, redirect, url_for, flash, send_from_directory
from utils import get_current_user
from datetime import datetime

static_blueprint = Blueprint('static', __name__)

@static_blueprint.route('/about')
def about():
    return render_template('about.html', current_user=get_current_user())

@static_blueprint.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        # In a real application, you would save this to a database
        # or send an email to the site administrators
        
        flash('Thank you for your message! We will get back to you soon.', 'success')
        return redirect(url_for('static.contact'))
    
    return render_template('contact.html', current_user=get_current_user())

@static_blueprint.route('/disclaimer')
def disclaimer():
    return render_template('disclaimer.html', current_user=get_current_user())

@static_blueprint.route('/privacy-policy')
def privacy_policy():
    return render_template('pages/privacy_policy.html', 
                         current_user=get_current_user(),
                         current_date=datetime.now())

@static_blueprint.route('/cookie-policy')
def cookie_policy():
    return render_template('pages/cookie_policy.html', 
                         current_user=get_current_user(),
                         current_date=datetime.now())

@static_blueprint.route('/login')
def login():
    return render_template('login.html')

@static_blueprint.route('/register')
def register():
    return render_template('register.html')

# Add these routes to the static_blueprint to handle browser icon requests

@static_blueprint.route('/more.svg')
def more_icon():
    """Serve the more/options icon for the admin dashboard"""
    return send_from_directory('static/icons', 'more.svg')

@static_blueprint.route('/user-check.svg')
def user_check_icon():
    """Serve the user-check icon for the admin dashboard"""
    return send_from_directory('static/icons', 'user-check.svg')