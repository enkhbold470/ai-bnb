"""Tests for route blueprints."""
import pytest
import json
from datetime import date, timedelta
from decimal import Decimal
from app.services import create_user, create_property, create_booking
from app.models import User, Property


class TestAuthRoutes:
    """Test authentication routes."""
    
    def test_register_get(self, client):
        """Test GET /auth/register shows form."""
        response = client.get('/auth/register')
        
        assert response.status_code == 200
        assert b'Create Account' in response.data
    
    def test_register_post_success(self, client):
        """Test POST /auth/register creates user."""
        response = client.post(
            '/auth/register',
            json={
                'email': 'newuser@example.com',
                'username': 'newuser',
                'password': 'password123',
                'first_name': 'New',
                'last_name': 'User'
            },
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert 'access_token' in data['data']
    
    def test_register_post_missing_fields(self, client):
        """Test POST /auth/register with missing fields."""
        response = client.post(
            '/auth/register',
            json={'email': 'test@example.com'},
            content_type='application/json'
        )
        
        assert response.status_code == 400
    
    def test_login_get(self, client):
        """Test GET /auth/login shows form."""
        response = client.get('/auth/login')
        
        assert response.status_code == 200
        assert b'Login' in response.data
    
    def test_login_post_success(self, client, app):
        """Test POST /auth/login authenticates user."""
        with app.app_context():
            create_user(
                email='test@example.com',
                username='testuser',
                password='password123'
            )
        
        response = client.post(
            '/auth/login',
            json={
                'email': 'test@example.com',
                'password': 'password123'
            },
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert 'access_token' in data['data']
    
    def test_login_post_invalid_credentials(self, client):
        """Test POST /auth/login with invalid credentials."""
        response = client.post(
            '/auth/login',
            json={
                'email': 'nonexistent@example.com',
                'password': 'wrongpassword'
            },
            content_type='application/json'
        )
        
        assert response.status_code == 401
    
    def test_get_current_user(self, client, app):
        """Test GET /auth/me returns current user."""
        with app.app_context():
            user = create_user(
                email='test@example.com',
                username='testuser',
                password='password123'
            )
        
        # Login first
        login_response = client.post(
            '/auth/login',
            json={
                'email': 'test@example.com',
                'password': 'password123'
            },
            content_type='application/json'
        )
        token = json.loads(login_response.data)['data']['access_token']
        
        # Get current user
        response = client.get(
            '/auth/me',
            headers={'Authorization': f'Bearer {token}'}
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['data']['email'] == 'test@example.com'


class TestMainRoutes:
    """Test main routes."""
    
    def test_index(self, client):
        """Test GET / returns home page."""
        response = client.get('/')
        
        assert response.status_code == 200
        assert b'Find Your Perfect Stay' in response.data
    
    def test_search_no_results(self, client):
        """Test GET /search with no properties."""
        response = client.get('/search?city=Nowhere')
        
        assert response.status_code == 200
    
    def test_search_with_results(self, client, app):
        """Test GET /search returns properties."""
        property_id = None
        with app.app_context():
            from app.services import create_user, create_property
            from decimal import Decimal
            
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            
            property_obj = create_property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            property_id = property_obj.id
        
        response = client.get('/search?city=San Francisco')
        
        assert response.status_code == 200
        assert b'Test Property' in response.data
    
    def test_property_detail(self, client, app):
        """Test GET /property/<id> shows property details."""
        property_id = None
        with app.app_context():
            from app.services import create_user, create_property
            from decimal import Decimal
            
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            
            property_obj = create_property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            property_id = property_obj.id
        
        response = client.get(f'/property/{property_id}')
        
        assert response.status_code == 200
        assert b'Test Property' in response.data
    
    def test_property_detail_not_found(self, client):
        """Test GET /property/<id> with invalid ID."""
        response = client.get('/property/invalid-id')
        
        assert response.status_code == 404
    
    def test_ai_recommendations_parse_only(self, client):
        """Test POST /ai-recommendations with parse_only."""
        response = client.post(
            '/ai-recommendations',
            json={
                'query': 'I want to stay in SF from 11/11/2025 to 11/26/2025 for 1 guest',
                'parse_only': True
            },
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert 'city' in data['data']


class TestAPIRoutes:
    """Test API routes."""
    
    def test_create_property(self, client, app):
        """Test POST /api/properties creates property."""
        with app.app_context():
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
        
        login_response = client.post(
            '/auth/login',
            json={
                'email': 'host@example.com',
                'password': 'password123'
            },
            content_type='application/json'
        )
        token = json.loads(login_response.data)['data']['access_token']
        
        response = client.post(
            '/api/properties',
            json={
                'title': 'New Property',
                'address': '123 Test St',
                'city': 'San Francisco',
                'country': 'United States',
                'price_per_night': 150.00,
                'max_guests': 4
            },
            headers={'Authorization': f'Bearer {token}'},
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert data['data']['title'] == 'New Property'
    
    def test_create_property_unauthorized(self, client):
        """Test POST /api/properties without auth."""
        response = client.post(
            '/api/properties',
            json={'title': 'Test'},
            content_type='application/json'
        )
        
        assert response.status_code == 401
    
    def test_get_property(self, client, app):
        """Test GET /api/properties/<id> returns property."""
        property_id = None
        with app.app_context():
            from app.services import create_user, create_property
            from decimal import Decimal
            
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            
            property_obj = create_property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            property_id = property_obj.id
        
        response = client.get(f'/api/properties/{property_id}')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['data']['title'] == 'Test Property'
    
    def test_create_booking(self, client, app):
        """Test POST /api/bookings creates booking."""
        property_id = None
        with app.app_context():
            from app.services import create_user, create_property
            from decimal import Decimal
            
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            guest = create_user(
                email='guest@example.com',
                username='guest',
                password='password123'
            )
            
            property_obj = create_property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            property_id = property_obj.id
        
        login_response = client.post(
            '/auth/login',
            json={
                'email': 'guest@example.com',
                'password': 'password123'
            },
            content_type='application/json'
        )
        token = json.loads(login_response.data)['data']['access_token']
        
        check_in = date.today() + timedelta(days=10)
        check_out = date.today() + timedelta(days=13)
        
        response = client.post(
            '/api/bookings',
            json={
                'property_id': property_id,
                'check_in': check_in.isoformat(),
                'check_out': check_out.isoformat(),
                'guests': 2
            },
            headers={'Authorization': f'Bearer {token}'},
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['status'] == 'success'
    
    def test_create_review(self, client, app):
        """Test POST /api/properties/<id>/reviews creates review."""
        property_id = None
        with app.app_context():
            from app.services import create_user, create_property
            from decimal import Decimal
            
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            guest = create_user(
                email='guest@example.com',
                username='guest',
                password='password123'
            )
            
            property_obj = create_property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            property_id = property_obj.id
        
        login_response = client.post(
            '/auth/login',
            json={
                'email': 'guest@example.com',
                'password': 'password123'
            },
            content_type='application/json'
        )
        token = json.loads(login_response.data)['data']['access_token']
        
        response = client.post(
            f'/api/properties/{property_id}/reviews',
            json={
                'rating': 5,
                'comment': 'Great stay!'
            },
            headers={'Authorization': f'Bearer {token}'},
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert data['data']['rating'] == 5
    
    def test_create_itinerary(self, client, app):
        """Test POST /api/itineraries creates itinerary."""
        with app.app_context():
            user = create_user(
                email='user@example.com',
                username='user',
                password='password123'
            )
        
        login_response = client.post(
            '/auth/login',
            json={
                'email': 'user@example.com',
                'password': 'password123'
            },
            content_type='application/json'
        )
        token = json.loads(login_response.data)['data']['access_token']
        
        response = client.post(
            '/api/itineraries',
            json={
                'title': 'My Trip',
                'start_date': date.today().isoformat(),
                'end_date': (date.today() + timedelta(days=7)).isoformat(),
                'bookings': []
            },
            headers={'Authorization': f'Bearer {token}'},
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert data['data']['title'] == 'My Trip'

