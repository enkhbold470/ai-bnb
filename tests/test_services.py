"""Tests for service layer."""
import pytest
from datetime import date, timedelta
from decimal import Decimal
from app.services import (
    create_user,
    authenticate_user,
    get_user_by_id,
    create_property,
    search_properties,
    get_property_by_id,
    create_booking,
    get_booking_by_id,
    confirm_booking,
    cancel_booking
)
from app.models import User, Property, Booking
from app.extensions import db


class TestUserService:
    """Test user service functions."""
    
    def test_create_user_success(self, app):
        """Test successful user creation."""
        with app.app_context():
            user = create_user(
                email='test@example.com',
                username='testuser',
                password='password123',
                first_name='Test',
                last_name='User'
            )
            
            assert user.id is not None
            assert user.email == 'test@example.com'
            assert user.username == 'testuser'
    
    def test_create_user_duplicate_email(self, app):
        """Test user creation with duplicate email."""
        with app.app_context():
            create_user(
                email='test@example.com',
                username='testuser',
                password='password123'
            )
            
            with pytest.raises(ValueError, match='Email already registered'):
                create_user(
                    email='test@example.com',
                    username='anotheruser',
                    password='password123'
                )
    
    def test_create_user_duplicate_username(self, app):
        """Test user creation with duplicate username."""
        with app.app_context():
            create_user(
                email='test1@example.com',
                username='testuser',
                password='password123'
            )
            
            with pytest.raises(ValueError, match='Username already taken'):
                create_user(
                    email='test2@example.com',
                    username='testuser',
                    password='password123'
                )
    
    def test_authenticate_user_success(self, app):
        """Test successful authentication."""
        with app.app_context():
            create_user(
                email='test@example.com',
                username='testuser',
                password='password123'
            )
            
            user = authenticate_user('test@example.com', 'password123')
            
            assert user is not None
            assert user.email == 'test@example.com'
    
    def test_authenticate_user_wrong_password(self, app):
        """Test authentication with wrong password."""
        with app.app_context():
            create_user(
                email='test@example.com',
                username='testuser',
                password='password123'
            )
            
            user = authenticate_user('test@example.com', 'wrongpassword')
            
            assert user is None
    
    def test_get_user_by_id(self, app):
        """Test getting user by ID."""
        with app.app_context():
            created_user = create_user(
                email='test@example.com',
                username='testuser',
                password='password123'
            )
            
            user = get_user_by_id(created_user.id)
            
            assert user is not None
            assert user.id == created_user.id


class TestPropertyService:
    """Test property service functions."""
    
    def test_create_property(self, app):
        """Test creating a property."""
        with app.app_context():
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            
            property_obj = create_property(
                host_id=host.id,
                title='Test Property',
                description='A test property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            
            assert property_obj.id is not None
            assert property_obj.title == 'Test Property'
            assert property_obj.host_id == host.id
    
    def test_search_properties_by_city(self, app):
        """Test searching properties by city."""
        with app.app_context():
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            
            create_property(
                host_id=host.id,
                title='SF Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            
            create_property(
                host_id=host.id,
                title='NYC Property',
                address='456 Test Ave',
                city='New York',
                country='United States',
                price_per_night=Decimal('150.00'),
                max_guests=2
            )
            
            results = search_properties(city='San Francisco')
            
            assert results['total'] == 1
            assert results['properties'][0]['city'] == 'San Francisco'
    
    def test_search_properties_by_price_range(self, app):
        """Test searching properties by price range."""
        with app.app_context():
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            
            create_property(
                host_id=host.id,
                title='Cheap Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('50.00'),
                max_guests=2
            )
            
            create_property(
                host_id=host.id,
                title='Expensive Property',
                address='456 Test Ave',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('500.00'),
                max_guests=4
            )
            
            results = search_properties(city='San Francisco', min_price=100.0, max_price=300.0)
            
            assert results['total'] == 0
    
    def test_get_property_by_id(self, app):
        """Test getting property by ID."""
        with app.app_context():
            host = create_user(
                email='host@example.com',
                username='host',
                password='password123'
            )
            
            created_property = create_property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            
            property_obj = get_property_by_id(created_property.id)
            
            assert property_obj is not None
            assert property_obj.id == created_property.id


class TestBookingService:
    """Test booking service functions."""
    
    def test_create_booking(self, app):
        """Test creating a booking."""
        with app.app_context():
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
            
            check_in = date.today() + timedelta(days=10)
            check_out = date.today() + timedelta(days=13)
            
            booking = create_booking(
                property_id=property_obj.id,
                guest_id=guest.id,
                check_in=check_in,
                check_out=check_out,
                guests=2
            )
            
            assert booking.id is not None
            assert booking.status == 'pending'
            assert booking.total_price == Decimal('300.00')  # 3 nights * 100
    
    def test_create_booking_invalid_dates(self, app):
        """Test creating booking with invalid dates."""
        with app.app_context():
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
            
            check_in = date.today() + timedelta(days=10)
            check_out = date.today() + timedelta(days=5)  # Before check-in
            
            with pytest.raises(ValueError, match='Check-out must be after check-in'):
                create_booking(
                    property_id=property_obj.id,
                    guest_id=guest.id,
                    check_in=check_in,
                    check_out=check_out,
                    guests=2
                )
    
    def test_confirm_booking(self, app):
        """Test confirming a booking."""
        with app.app_context():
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
            
            booking = create_booking(
                property_id=property_obj.id,
                guest_id=guest.id,
                check_in=date.today() + timedelta(days=10),
                check_out=date.today() + timedelta(days=13),
                guests=2
            )
            
            confirmed_booking = confirm_booking(booking.id, 'payment_intent_123')
            
            assert confirmed_booking.status == 'confirmed'
            assert confirmed_booking.payment_status == 'paid'
            assert confirmed_booking.payment_intent_id == 'payment_intent_123'
    
    def test_cancel_booking(self, app):
        """Test cancelling a booking."""
        with app.app_context():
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
            
            booking = create_booking(
                property_id=property_obj.id,
                guest_id=guest.id,
                check_in=date.today() + timedelta(days=10),
                check_out=date.today() + timedelta(days=13),
                guests=2
            )
            
            cancelled_booking = cancel_booking(booking.id, guest.id)
            
            assert cancelled_booking.status == 'cancelled'
            assert cancelled_booking.payment_status == 'refunded'

