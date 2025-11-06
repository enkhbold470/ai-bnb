"""Test configuration."""
import pytest
import os
from app import create_app
from app.extensions import db


@pytest.fixture(scope='function')
def app():
    """Create test application."""
    os.environ['FLASK_ENV'] = 'testing'
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()
        db.session.remove()


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create test CLI runner."""
    return app.test_cli_runner()


@pytest.fixture
def auth_headers(client, app):
    """Create authentication headers for testing."""
    with app.app_context():
        from app.services import create_user
        user = create_user(
            email='test@example.com',
            username='testuser',
            password='password123'
        )
    
    login_response = client.post(
        '/auth/login',
        json={
            'email': 'test@example.com',
            'password': 'password123'
        },
        content_type='application/json'
    )
    
    import json
    token = json.loads(login_response.data)['data']['access_token']
    
    return {'Authorization': f'Bearer {token}'}

