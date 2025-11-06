"""Authentication blueprint."""
from flask import Blueprint, request, jsonify, session, render_template
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.utils import format_response, format_error
from app.services import create_user, authenticate_user, get_user_by_id, get_user_by_email
from app.services.conversational_auth_service import handle_conversational_auth
from app.extensions import db

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET'])
def login():
    """Show conversational login page."""
    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET'])
def register():
    """Show conversational registration page."""
    return render_template('auth/register.html')


@auth_bp.route('/chat', methods=['POST'])
def chat():
    """Handle conversational authentication chat."""
    data = request.get_json()
    
    message = data.get('message', '').strip()
    session_state = data.get('state')
    
    if not message:
        return jsonify(format_error('Message is required')), 400
    
    try:
        response_message, updated_state, action = handle_conversational_auth(message, session_state)
        
        result = {
            'response': response_message,
            'state': updated_state,
            'action': action
        }
        
        # If authentication is complete, generate token
        if action == 'complete' and updated_state.get('email'):
            if updated_state.get('state') == 'registering':
                # User just registered
                user = get_user_by_email(updated_state['email'])
            else:
                # User just logged in
                user = authenticate_user(
                    updated_state['email'],
                    updated_state['password']
                )
            
            if user:
                access_token = create_access_token(identity=user.id)
                result['access_token'] = access_token
                result['user'] = user.to_dict()
        
        return jsonify(format_response(result))
    
    except Exception as e:
        db.session.rollback()
        return jsonify(format_error(f'Sorry, I encountered an error: {str(e)}')), 500


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current authenticated user."""
    user_id = get_jwt_identity()
    user = get_user_by_id(user_id)
    
    if not user:
        return jsonify(format_error('User not found')), 404
    
    return jsonify(format_response(user.to_dict()))


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout user."""
    return jsonify(format_response(None, 'Logout successful'))

