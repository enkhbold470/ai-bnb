"""User service."""
from typing import Optional, Dict
from app.extensions import db
from app.models import User


def create_user(email: str, username: str, password: str, **kwargs) -> User:
    """Create a new user."""
    if User.query.filter_by(email=email).first():
        raise ValueError("Email already registered")
    
    if User.query.filter_by(username=username).first():
        raise ValueError("Username already taken")
    
    user = User(
        email=email,
        username=username,
        first_name=kwargs.get('first_name'),
        last_name=kwargs.get('last_name'),
        phone=kwargs.get('phone'),
        is_host=kwargs.get('is_host', False)
    )
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    return user


def authenticate_user(email: str, password: str) -> Optional[User]:
    """Authenticate user by email and password."""
    user = User.query.filter_by(email=email).first()
    
    if user and user.check_password(password) and user.is_active:
        return user
    
    return None


def get_user_by_id(user_id: str) -> Optional[User]:
    """Get user by ID."""
    return User.query.get(user_id)


def get_user_by_email(email: str) -> Optional[User]:
    """Get user by email."""
    return User.query.filter_by(email=email).first()


def update_user_profile(user_id: str, **kwargs) -> User:
    """Update user profile."""
    user = get_user_by_id(user_id)
    
    if not user:
        raise ValueError("User not found")
    
    allowed_fields = ['first_name', 'last_name', 'phone', 'is_host']
    
    for field in allowed_fields:
        if field in kwargs:
            setattr(user, field, kwargs[field])
    
    db.session.commit()
    
    return user

