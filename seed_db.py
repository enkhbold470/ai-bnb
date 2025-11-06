"""Database seeding script with mock data."""
import os
from datetime import date, timedelta
from decimal import Decimal
from app import create_app
from app.extensions import db
from app.models import User, Property, Booking, Review, Itinerary
from dotenv import load_dotenv


load_dotenv()



def seed_database():
    """Seed database with mock data."""
    app = create_app()
    
    with app.app_context():
        # Drop all tables and recreate
        db.drop_all()
        db.create_all()
        
        # Create users
        users = []
        
        # Host users
        host1 = User(
            email='john.doe@example.com',
            username='johndoe',
            first_name='John',
            last_name='Doe',
            phone='+1-555-0101',
            is_host=True
        )
        host1.set_password('password123')
        users.append(host1)
        
        host2 = User(
            email='sarah.smith@example.com',
            username='sarahsmith',
            first_name='Sarah',
            last_name='Smith',
            phone='+1-555-0102',
            is_host=True
        )
        host2.set_password('password123')
        users.append(host2)
        
        host3 = User(
            email='mike.johnson@example.com',
            username='mikejohnson',
            first_name='Mike',
            last_name='Johnson',
            phone='+1-555-0103',
            is_host=True
        )
        host3.set_password('password123')
        users.append(host3)
        
        host4 = User(
            email='emily.brown@example.com',
            username='emilybrown',
            first_name='Emily',
            last_name='Brown',
            phone='+1-555-0104',
            is_host=True
        )
        host4.set_password('password123')
        users.append(host4)
        
        host5 = User(
            email='david.wilson@example.com',
            username='davidwilson',
            first_name='David',
            last_name='Wilson',
            phone='+1-555-0105',
            is_host=True
        )
        host5.set_password('password123')
        users.append(host5)
        
        # Guest users
        guest1 = User(
            email='alice.martin@example.com',
            username='alicemartin',
            first_name='Alice',
            last_name='Martin',
            phone='+1-555-0201',
            is_host=False
        )
        guest1.set_password('password123')
        users.append(guest1)
        
        guest2 = User(
            email='bob.taylor@example.com',
            username='bobtaylor',
            first_name='Bob',
            last_name='Taylor',
            phone='+1-555-0202',
            is_host=False
        )
        guest2.set_password('password123')
        users.append(guest2)
        
        for user in users:
            db.session.add(user)
        
        db.session.commit()
        
        # Create properties
        properties = []
        
        # San Francisco properties
        prop1 = Property(
            host_id=host1.id,
            title='Modern Downtown Loft with Bay Views',
            description='Stunning modern loft in the heart of San Francisco with breathtaking bay views. This spacious 2-bedroom apartment features floor-to-ceiling windows, high-end finishes, and a fully equipped kitchen. Perfect for couples or small families looking to explore the city.',
            property_type='apartment',
            address='123 Market Street',
            city='San Francisco',
            state='California',
            country='United States',
            zip_code='94102',
            latitude=37.7749,
            longitude=-122.4194,
            price_per_night=Decimal('185.00'),
            max_guests=4,
            bedrooms=2,
            beds=2,
            bathrooms=Decimal('1.5'),
            amenities=['WiFi', 'Kitchen', 'Washer', 'Dryer', 'Air Conditioning', 'Heating', 'TV', 'Parking'],
            images=['https://placekeanu.com/500/300?random=1', 'https://placekeanu.com/500/300?random=2', 'https://placekeanu.com/500/300?random=3']
        )
        properties.append(prop1)
        
        prop2 = Property(
            host_id=host2.id,
            title='Cozy Victorian House in Mission District',
            description='Charming Victorian house in the vibrant Mission District. This beautifully restored home features original architectural details, a private garden, and is within walking distance of amazing restaurants and cafes. Experience authentic San Francisco living.',
            property_type='house',
            address='456 Valencia Street',
            city='San Francisco',
            state='California',
            country='United States',
            zip_code='94110',
            latitude=37.7594,
            longitude=-122.4217,
            price_per_night=Decimal('220.00'),
            max_guests=6,
            bedrooms=3,
            beds=4,
            bathrooms=Decimal('2.0'),
            amenities=['WiFi', 'Kitchen', 'Washer', 'Dryer', 'Heating', 'TV', 'Garden', 'Pet Friendly'],
            images=['https://placekeanu.com/500/300?random=4', 'https://placekeanu.com/500/300?random=5']
        )
        properties.append(prop2)
        
        prop3 = Property(
            host_id=host3.id,
            title='Luxury Penthouse with Rooftop Terrace',
            description='Ultra-modern penthouse apartment with private rooftop terrace offering panoramic city views. Features include a gourmet kitchen, marble bathrooms, smart home technology, and access to building amenities including gym and concierge.',
            property_type='apartment',
            address='789 California Street',
            city='San Francisco',
            state='California',
            country='United States',
            zip_code='94108',
            latitude=37.7925,
            longitude=-122.4091,
            price_per_night=Decimal('450.00'),
            max_guests=4,
            bedrooms=2,
            beds=2,
            bathrooms=Decimal('2.5'),
            amenities=['WiFi', 'Kitchen', 'Washer', 'Dryer', 'Air Conditioning', 'Heating', 'TV', 'Parking', 'Gym', 'Concierge', 'Rooftop Terrace'],
            images=['https://placekeanu.com/500/300?random=6', 'https://placekeanu.com/500/300?random=7', 'https://placekeanu.com/500/300?random=8']
        )
        properties.append(prop3)
        
        # New York properties
        prop4 = Property(
            host_id=host4.id,
            title='Stylish Brooklyn Brownstone',
            description='Beautifully renovated brownstone in trendy Brooklyn. This 3-bedroom home features modern amenities while maintaining classic architectural charm. Close to subway, parks, and Brooklyn\'s best restaurants and shops.',
            property_type='house',
            address='234 Park Slope Avenue',
            city='New York',
            state='New York',
            country='United States',
            zip_code='11215',
            latitude=40.6782,
            longitude=-73.9442,
            price_per_night=Decimal('280.00'),
            max_guests=6,
            bedrooms=3,
            beds=4,
            bathrooms=Decimal('2.0'),
            amenities=['WiFi', 'Kitchen', 'Washer', 'Dryer', 'Air Conditioning', 'Heating', 'TV', 'Garden'],
            images=['https://placekeanu.com/500/300?random=9', 'https://placekeanu.com/500/300?random=10']
        )
        properties.append(prop4)
        
        prop5 = Property(
            host_id=host5.id,
            title='Manhattan Studio Near Central Park',
            description='Bright and airy studio apartment just steps from Central Park. Perfect for solo travelers or couples. Features include a fully equipped kitchenette, high-speed WiFi, and easy access to Manhattan\'s top attractions.',
            property_type='apartment',
            address='567 Upper West Side',
            city='New York',
            state='New York',
            country='United States',
            zip_code='10024',
            latitude=40.7851,
            longitude=-73.9683,
            price_per_night=Decimal('195.00'),
            max_guests=2,
            bedrooms=0,
            beds=1,
            bathrooms=Decimal('1.0'),
            amenities=['WiFi', 'Kitchen', 'Air Conditioning', 'Heating', 'TV'],
            images=['https://placekeanu.com/500/300?random=11', 'https://placekeanu.com/500/300?random=12']
        )
        properties.append(prop5)
        
        # Los Angeles properties
        prop6 = Property(
            host_id=host1.id,
            title='Beachfront Villa in Venice',
            description='Stunning beachfront villa with direct beach access. Wake up to ocean views, enjoy the private patio, and experience the best of LA beach culture. Walking distance to Venice Beach boardwalk and Abbot Kinney.',
            property_type='house',
            address='890 Ocean Front Walk',
            city='Los Angeles',
            state='California',
            country='United States',
            zip_code='90291',
            latitude=34.0522,
            longitude=-118.2437,
            price_per_night=Decimal('350.00'),
            max_guests=8,
            bedrooms=4,
            beds=6,
            bathrooms=Decimal('3.0'),
            amenities=['WiFi', 'Kitchen', 'Washer', 'Dryer', 'Air Conditioning', 'Heating', 'TV', 'Parking', 'Beach Access', 'Patio'],
            images=['https://placekeanu.com/500/300?random=13', 'https://placekeanu.com/500/300?random=14', 'https://placekeanu.com/500/300?random=15']
        )
        properties.append(prop6)
        
        prop7 = Property(
            host_id=host2.id,
            title='Modern Hollywood Hills Retreat',
            description='Contemporary home in the Hollywood Hills with panoramic city views. Features infinity pool, outdoor kitchen, and stylish interior design. Perfect for a luxurious LA getaway.',
            property_type='house',
            address='1234 Mulholland Drive',
            city='Los Angeles',
            state='California',
            country='United States',
            zip_code='90046',
            latitude=34.1347,
            longitude=-118.3496,
            price_per_night=Decimal('520.00'),
            max_guests=6,
            bedrooms=3,
            beds=4,
            bathrooms=Decimal('3.5'),
            amenities=['WiFi', 'Kitchen', 'Washer', 'Dryer', 'Air Conditioning', 'Heating', 'TV', 'Parking', 'Pool', 'Hot Tub', 'Mountain View'],
            images=['https://placekeanu.com/500/300?random=16', 'https://placekeanu.com/500/300?random=17']
        )
        properties.append(prop7)
        
        # Seattle properties
        prop8 = Property(
            host_id=host3.id,
            title='Capitol Hill Apartment with City Views',
            description='Spacious 2-bedroom apartment in vibrant Capitol Hill neighborhood. Modern amenities, great location near restaurants and nightlife, and easy access to downtown Seattle.',
            property_type='apartment',
            address='345 Broadway East',
            city='Seattle',
            state='Washington',
            country='United States',
            zip_code='98102',
            latitude=47.6211,
            longitude=-122.3244,
            price_per_night=Decimal('165.00'),
            max_guests=4,
            bedrooms=2,
            beds=2,
            bathrooms=Decimal('1.5'),
            amenities=['WiFi', 'Kitchen', 'Washer', 'Dryer', 'Heating', 'TV'],
            images=['https://placekeanu.com/500/300?random=18', 'https://placekeanu.com/500/300?random=19']
        )
        properties.append(prop8)
        
        # Paris properties
        prop9 = Property(
            host_id=host4.id,
            title='Charming Montmartre Studio',
            description='Quaint studio apartment in the heart of Montmartre. Experience authentic Parisian living in this historic neighborhood, just steps from Sacré-Cœur and charming cafes.',
            property_type='apartment',
            address='12 Rue Lepic',
            city='Paris',
            state='Île-de-France',
            country='France',
            zip_code='75018',
            latitude=48.8867,
            longitude=2.3431,
            price_per_night=Decimal('120.00'),
            max_guests=2,
            bedrooms=0,
            beds=1,
            bathrooms=Decimal('1.0'),
            amenities=['WiFi', 'Kitchen', 'Heating', 'TV'],
            images=['https://placekeanu.com/500/300?random=20', 'https://placekeanu.com/500/300?random=21']
        )
        properties.append(prop9)
        
        # London properties
        prop10 = Property(
            host_id=host5.id,
            title='Elegant Kensington Flat',
            description='Beautifully furnished flat in prestigious Kensington. Close to museums, Hyde Park, and excellent restaurants. Perfect for a sophisticated London stay.',
            property_type='apartment',
            address='45 Kensington High Street',
            city='London',
            state='England',
            country='United Kingdom',
            zip_code='SW7 3QX',
            latitude=51.5007,
            longitude=-0.1934,
            price_per_night=Decimal('180.00'),
            max_guests=4,
            bedrooms=2,
            beds=2,
            bathrooms=Decimal('1.0'),
            amenities=['WiFi', 'Kitchen', 'Washer', 'Heating', 'TV'],
            images=['https://placekeanu.com/500/300?random=22', 'https://placekeanu.com/500/300?random=23']
        )
        properties.append(prop10)
        
        for prop in properties:
            db.session.add(prop)
        
        db.session.commit()
        
        # Create some bookings
        bookings = []
        
        # Past booking
        booking1 = Booking(
            property_id=prop1.id,
            guest_id=guest1.id,
            check_in=date.today() - timedelta(days=30),
            check_out=date.today() - timedelta(days=25),
            guests=2,
            total_price=Decimal('925.00'),
            status='completed',
            payment_status='paid',
            special_requests='Late check-in requested'
        )
        bookings.append(booking1)
        
        # Upcoming booking
        booking2 = Booking(
            property_id=prop2.id,
            guest_id=guest2.id,
            check_in=date.today() + timedelta(days=10),
            check_out=date.today() + timedelta(days=15),
            guests=4,
            total_price=Decimal('1100.00'),
            status='confirmed',
            payment_status='paid',
            special_requests='Need parking space'
        )
        bookings.append(booking2)
        
        # Pending booking
        booking3 = Booking(
            property_id=prop4.id,
            guest_id=guest1.id,
            check_in=date.today() + timedelta(days=20),
            check_out=date.today() + timedelta(days=25),
            guests=2,
            total_price=Decimal('1400.00'),
            status='pending',
            payment_status='pending'
        )
        bookings.append(booking3)
        
        for booking in bookings:
            db.session.add(booking)
        
        db.session.commit()
        
        # Create reviews
        reviews = []
        
        review1 = Review(
            property_id=prop1.id,
            author_id=guest1.id,
            booking_id=booking1.id,
            rating=5,
            comment='Amazing stay! The views were incredible and the location was perfect. Highly recommend!'
        )
        reviews.append(review1)
        
        review2 = Review(
            property_id=prop2.id,
            author_id=guest2.id,
            booking_id=booking2.id,
            rating=4,
            comment='Beautiful Victorian house with lots of character. Great neighborhood with excellent restaurants nearby.'
        )
        reviews.append(review2)
        
        for review in reviews:
            db.session.add(review)
        
        db.session.commit()
        
        # Create itineraries
        itinerary1 = Itinerary(
            user_id=guest1.id,
            title='West Coast Adventure',
            start_date=date.today() + timedelta(days=20),
            end_date=date.today() + timedelta(days=35),
            bookings=[booking3.id],
            notes='Exploring New York and planning to add more bookings'
        )
        db.session.add(itinerary1)
        
        db.session.commit()
        
        print("✅ Database seeded successfully!")
        print(f"   - Created {len(users)} users")
        print(f"   - Created {len(properties)} properties")
        print(f"   - Created {len(bookings)} bookings")
        print(f"   - Created {len(reviews)} reviews")
        print(f"   - Created 1 itinerary")


if __name__ == '__main__':
    seed_database()

