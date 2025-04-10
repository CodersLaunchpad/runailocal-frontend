from flask import Blueprint, request, jsonify, session, render_template
import requests
from settings import settings
from utils import get_current_user
from routes.auth_routes import token_required

message_bp = Blueprint('messages', __name__)

@message_bp.route('/messages', methods=['GET'])
@token_required
def message_page():
    """Render the message page"""
    return render_template('messages/index.html', current_user=get_current_user())

@message_bp.route('/messages/new', methods=['GET'])
@token_required
def new_conversation_page():
    """Render the new conversation page"""
    return render_template('messages/new.html', current_user=get_current_user())

@message_bp.route('/messages', methods=['POST'])
@token_required
def send_message():
    """Send a new message"""
    try:
        data = request.json
        response = requests.post(
            f"{settings.API_URL}/messages",
            json=data,
            headers={'Authorization': f"Bearer {session.get('access_token')}"}
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/conversations', methods=['GET'])
@token_required
def get_conversations():
    """Get all conversations for the current user"""
    try:
        response = requests.get(
            f"{settings.API_URL}/conversations",
            headers={'Authorization': f"Bearer {session.get('access_token')}"}
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/conversations/<other_user_id>', methods=['GET'])
@token_required
def get_conversation(other_user_id):
    """Get conversation with a specific user"""
    try:
        response = requests.get(
            f"{settings.API_URL}/conversations/{other_user_id}",
            headers={'Authorization': f"Bearer {session.get('access_token')}"}
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/conversations/<other_user_id>/messages', methods=['GET'])
@token_required
def get_messages(other_user_id):
    """Get messages with a specific user"""
    try:
        skip = request.args.get('skip', default=0, type=int)
        limit = request.args.get('limit', default=50, type=int)
        
        response = requests.get(
            f"{settings.API_URL}/conversations/{other_user_id}/messages",
            params={'skip': skip, 'limit': limit},
            headers={'Authorization': f"Bearer {session.get('access_token')}"}
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/conversations/<other_user_id>/read', methods=['POST'])
@token_required
def mark_messages_as_read(other_user_id):
    """Mark messages as read"""
    try:
        response = requests.post(
            f"{settings.API_URL}/conversations/{other_user_id}/read",
            headers={'Authorization': f"Bearer {session.get('access_token')}"}
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/users/search', methods=['GET'])
@token_required
def search_users():
    """Search for users"""
    try:
        query = request.args.get('q', '')
        response = requests.get(
            f"{settings.API_URL}/users/search",
            params={'q': query},
            headers={'Authorization': f"Bearer {session.get('access_token')}"}
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500
