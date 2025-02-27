from flask import Blueprint, render_template, request, redirect, url_for, flash
from utils import get_current_user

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

@static_blueprint.route('/login')
def login():
    return render_template('login.html')

@static_blueprint.route('/register')
def register():
    return render_template('register.html')