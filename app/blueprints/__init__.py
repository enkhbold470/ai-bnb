"""Blueprint exports."""
from app.blueprints.main import main_bp
from app.blueprints.auth import auth_bp
from app.blueprints.api import api_bp

__all__ = ['main_bp', 'auth_bp', 'api_bp']

