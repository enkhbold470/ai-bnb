"""Tests for database models."""
import pytest
from datetime import date, timedelta
from decimal import Decimal
from app.models import User, Property, Booking, Review, Itinerary
from app.extensions import db


class TestUser:
    """Test User model."""
    
    def test_create_user(self, app):
        """Test creating a user."""
        with app.app_context():
            user = User(
                email='test@example.com',
                username='testuser',
                first_name='Test',
                last_name='User'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            assert user.id is not None
            assert user.email == 'test@example.com'
            assert user.username == 'testuser'
            assert user.is_active is True
            assert user.is_host is False
    
    def test_password_hashing(self, app):
        """Test password hashing."""
        with app.app_context():
            user = User(email='test@example.com', username='testuser')
            user.set_password('password123')
            
            assert user.check_password('password123') is True
            assert user.check_password('wrongpassword') is False
    
    def test_user_to_dict(self, app):
        """Test user serialization."""
        with app.app_context():
            user = User(
                email='test@example.com',
                username='testuser',
                first_name='Test',
                last_name='User'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            user_dict = user.to_dict()
            
            assert 'id' in user_dict
            assert user_dict['email'] == 'test@example.com'
            assert user_dict['username'] == 'testuser'
            assert 'password_hash' not in user_dict


class TestProperty:
    """Test Property model."""
    
    def test_create_property(self, app):
        """Test creating a property."""
        with app.app_context():
            host = User(email='host@example.com', username='host')
            host.set_password('password123')
            db.session.add(host)
            db.session.commit()
            
            property_obj = Property(
                host_id=host.id,
                title='Test Property',
                description='A test property',
                property_type='apartment',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4,
                bedrooms=2,
                beds=2,
                bathrooms=Decimal('1.0'),
                amenities=['WiFi', 'Kitchen'],
                images=['https://example.com/image.jpg']
            )
            db.session.add(property_obj)
            db.session.commit()
            
            assert property_obj.id is not None
            assert property_obj.title == 'Test Property'
            assert property_obj.host_id == host.id
            assert property_obj.is_active is True
    
    def test_property_to_dict(self, app):
        """Test property serialization."""
        with app.app_context():
            host = User(email='host@example.com', username='host')
            host.set_password('password123')
            db.session.add(host)
            db.session.commit()
            
            property_obj = Property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            db.session.add(property_obj)
            db.session.commit()
            
            prop_dict = property_obj.to_dict()
            
            assert 'id' in prop_dict
            assert prop_dict['title'] == 'Test Property'
            assert prop_dict['price_per_night'] == 100.0


class TestBooking:
    """Test Booking model."""
    
    def test_create_booking(self, app):
        """Test creating a booking."""
        with app.app_context():
            host = User(email='host@example.com', username='host')
            host.set_password('password123')
            guest = User(email='guest@example.com', username='guest')
            guest.set_password('password123')
            db.session.add(host)
            db.session.add(guest)
            db.session.commit()
            
            property_obj = Property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            db.session.add(property_obj)
            db.session.commit()
            
            booking = Booking(
                property_id=property_obj.id,
                guest_id=guest.id,
                check_in=date.today(),
                check_out=date.today() + timedelta(days=3),
                guests=2,
                total_price=Decimal('300.00'),
                status='pending'
            )
            db.session.add(booking)
            db.session.commit()
            
            assert booking.id is not None
            assert booking.status == 'pending'
            assert booking.payment_status == 'pending'
    
    def test_booking_to_dict(self, app):
        """Test booking serialization."""
        with app.app_context():
            host = User(email='host@example.com', username='host')
            host.set_password('password123')
            guest = User(email='guest@example.com', username='guest')
            guest.set_password('password123')
            db.session.add(host)
            db.session.add(guest)
            db.session.commit()
            
            property_obj = Property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            db.session.add(property_obj)
            db.session.commit()
            
            booking = Booking(
                property_id=property_obj.id,
                guest_id=guest.id,
                check_in=date.today(),
                check_out=date.today() + timedelta(days=3),
                guests=2,
                total_price=Decimal('300.00')
            )
            db.session.add(booking)
            db.session.commit()
            
            booking_dict = booking.to_dict()
            
            assert 'id' in booking_dict
            assert booking_dict['status'] == 'pending'


class TestReview:
    """Test Review model."""
    
    def test_create_review(self, app):
        """Test creating a review."""
        with app.app_context():
            host = User(email='host@example.com', username='host')
            host.set_password('password123')
            guest = User(email='guest@example.com', username='guest')
            guest.set_password('password123')
            db.session.add(host)
            db.session.add(guest)
            db.session.commit()
            
            property_obj = Property(
                host_id=host.id,
                title='Test Property',
                address='123 Test St',
                city='San Francisco',
                country='United States',
                price_per_night=Decimal('100.00'),
                max_guests=4
            )
            db.session.add(property_obj)
            db.session.commit()
            
            review = Review(
                property_id=property_obj.id,
                author_id=guest.id,
                rating=5,
                comment='Great stay!'
            )
            db.session.add(review)
            db.session.commit()
            
            assert review.id is not None
            assert review.rating == 5
            assert review.comment == 'Great stay!'


class TestItinerary:
    """Test Itinerary model."""
    
    def test_create_itinerary(self, app):
        """Test creating an itinerary."""
        with app.app_context():
            user = User(email='user@example.com', username='user')
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            itinerary = Itinerary(
                user_id=user.id,
                title='My Trip',
                start_date=date.today(),
                end_date=date.today() + timedelta(days=7),
                bookings=['booking-id-1', 'booking-id-2'],
                notes='Exciting trip!'
            )
            db.session.add(itinerary)
            db.session.commit()
            
            assert itinerary.id is not None
            assert itinerary.title == 'My Trip'
            assert len(itinerary.bookings) == 2

