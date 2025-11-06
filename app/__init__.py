"""Application factory."""
import os
from flask import Flask
from app.config import config
from app.extensions import db, migrate, jwt, cors


def create_app(config_name=None):
    """Create and configure Flask application."""
    app = Flask(__name__, static_folder='../public', static_url_path='/static')
    
    # Load configuration
    config_name = config_name or os.environ.get('FLASK_ENV', 'default')
    config_class = config[config_name]
    
    # Handle ProductionConfig specially to validate DATABASE_URL
    if config_name == 'production':
        database_url = os.environ.get('DATABASE_URL')
        if not database_url:
            raise ValueError("DATABASE_URL environment variable must be set in production")
        app.config.from_object(config_class)
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    else:
        app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app)
    
    # Register blueprints
    from app.blueprints.main import main_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.api import api_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {'error': 'Internal server error'}, 500
    
    return app

