"""Conversational authentication service."""
from typing import Dict, Optional, Tuple
from app.services import create_user, authenticate_user, get_user_by_email
from app.extensions import db
import re


class ConversationState:
    """Track conversation state for auth flow."""
    REGISTERING = 'registering'
    LOGGING_IN = 'logging_in'
    COMPLETE = 'complete'


def extract_email(text: str) -> Optional[str]:
    """Extract email from text."""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    match = re.search(email_pattern, text)
    return match.group(0) if match else None


def extract_username(text: str) -> Optional[str]:
    """Extract username from text."""
    patterns = [
        r'(?:username|user name|handle)\s+(?:is\s+)?([a-zA-Z0-9_]+)',
        r'my\s+(?:username|user name|handle)\s+is\s+([a-zA-Z0-9_]+)',
        r'@([a-zA-Z0-9_]+)',
        r'(?:call me|i am|i\'m)\s+([a-zA-Z0-9_]+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            username = match.group(1)
            if username and 3 <= len(username) <= 20 and username.replace('_', '').isalnum():
                return username
    
    words = re.findall(r'\b[a-zA-Z0-9_]+\b', text)
    for word in words:
        if 3 <= len(word) <= 20 and word.replace('_', '').isalnum() and word.lower() not in ['the', 'is', 'my', 'me', 'you', 'for', 'and', 'with']:
            return word
    
    return None


def handle_conversational_auth(
    message: str,
    session_state: Optional[Dict] = None
) -> Tuple[str, Dict, Optional[str]]:
    """
    Handle conversational authentication.
    
    Returns:
        Tuple of (response_message, updated_state, action)
        action can be: 'register', 'login', 'continue', 'complete'
    """
    if session_state is None:
        session_state = {
            'state': None,
            'email': None,
            'username': None,
            'password': None,
            'first_name': None,
            'last_name': None,
            'is_host': False,
            'is_host_answered': False
        }
    
    message_lower = message.lower().strip()
    
    # Detect intent
    if any(word in message_lower for word in ['sign up', 'register', 'create account', 'new account', 'signup']):
        session_state['state'] = ConversationState.REGISTERING
        return (
            "Great! I'll help you create an account. What's your email address?",
            session_state,
            'continue'
        )
    
    if any(word in message_lower for word in ['login', 'sign in', 'log in', 'signin']):
        session_state['state'] = ConversationState.LOGGING_IN
        return (
            "I'll help you log in. What's your email address?",
            session_state,
            'continue'
        )
    
    # Handle registration flow
    if session_state['state'] == ConversationState.REGISTERING:
        # Collect email
        if not session_state['email']:
            email = extract_email(message)
            if email:
                session_state['email'] = email
                return (
                    f"Got it! Your email is {email}. What username would you like to use?",
                    session_state,
                    'continue'
                )
            else:
                return (
                    "I need a valid email address. Could you please provide your email?",
                    session_state,
                    'continue'
                )
        
        # Collect username
        if not session_state['username']:
            username = extract_username(message)
            if username:
                session_state['username'] = username
                return (
                    f"Perfect! Your username will be {username}. Now, what password would you like to use? (Make it secure!)",
                    session_state,
                    'continue'
                )
            else:
                return (
                    "I need a username. What would you like your username to be?",
                    session_state,
                    'continue'
                )
        
        # Collect password
        if not session_state['password']:
            password_match = re.search(r'["\']([^"\']+)["\']', message)
            password = password_match.group(1) if password_match else message.strip()
            password = re.sub(r'^(?:my\s+)?password\s+(?:is\s+)?', '', password, flags=re.IGNORECASE).strip()
            password = re.sub(r'^(?:it\'?s\s+|it\s+is\s+)', '', password, flags=re.IGNORECASE).strip()
            
            if len(password) >= 6:
                session_state['password'] = password
                return (
                    "Excellent! Would you like to list properties as a host? (yes/no)",
                    session_state,
                    'continue'
                )
            else:
                return (
                    "Password should be at least 6 characters. Please provide a stronger password.",
                    session_state,
                    'continue'
                )
        
        # Check if host preference has been answered
        if session_state['password'] and not session_state['is_host_answered']:
            if any(word in message_lower for word in ['yes', 'yep', 'yeah', 'sure', 'okay', 'ok']):
                session_state['is_host'] = True
                session_state['is_host_answered'] = True
            elif any(word in message_lower for word in ['no', 'nope', 'nah']):
                session_state['is_host'] = False
                session_state['is_host_answered'] = True
            else:
                return (
                    "Please answer yes or no - would you like to list properties as a host?",
                    session_state,
                    'continue'
                )
        
        # All data collected, register user
        if (session_state['email'] and session_state['username'] and 
            session_state['password'] and session_state['is_host_answered']):
            try:
                user = create_user(
                    email=session_state['email'],
                    username=session_state['username'],
                    password=session_state['password'],
                    is_host=session_state['is_host']
                )
                session_state['state'] = ConversationState.COMPLETE
                return (
                    f"🎉 Welcome to AI-BnB, {session_state['username']}! Your account has been created successfully. You can now search for properties and start booking!",
                    session_state,
                    'complete'
                )
            except ValueError as e:
                return (
                    f"I encountered an issue: {str(e)}. Let's try again - what's your email?",
                    {**session_state, 'email': None, 'username': None, 'password': None, 'is_host_answered': False},
                    'continue'
                )
    
    # Handle login flow
    elif session_state['state'] == ConversationState.LOGGING_IN:
        # Collect email
        if not session_state['email']:
            email = extract_email(message)
            if email:
                session_state['email'] = email
                return (
                    f"Thanks! I found your email: {email}. What's your password?",
                    session_state,
                    'continue'
                )
            else:
                return (
                    "I need your email address to log you in. What's your email?",
                    session_state,
                    'continue'
                )
        
        # Collect password
        if not session_state['password']:
            password_match = re.search(r'["\']([^"\']+)["\']', message)
            password = password_match.group(1) if password_match else message.strip()
            password = re.sub(r'^(?:my\s+)?password\s+(?:is\s+)?', '', password, flags=re.IGNORECASE).strip()
            password = re.sub(r'^(?:it\'?s\s+|it\s+is\s+)', '', password, flags=re.IGNORECASE).strip()
            
            if len(password) >= 6:
                session_state['password'] = password
                user = authenticate_user(session_state['email'], password)
                if user:
                    session_state['state'] = ConversationState.COMPLETE
                    return (
                        f"Welcome back, {user.username or user.email}! You're now logged in. How can I help you find your perfect stay?",
                        session_state,
                        'complete'
                    )
                else:
                    return (
                        "Hmm, that email and password combination doesn't match. Would you like to try again? (yes/no)",
                        {**session_state, 'password': None},
                        'continue'
                    )
            else:
                return (
                    "Password should be at least 6 characters. Please provide your password.",
                    session_state,
                    'continue'
                )
    
    # Default response - ask what they want to do
    return (
        "Hi! I'm your AI assistant. Would you like to **sign up** for a new account or **log in** to an existing one?",
        session_state,
        'continue'
    )
