"""Property service."""
from typing import List, Optional, Dict
from datetime import date
from app.extensions import db
from app.models import Property, Booking


def create_property(host_id: str, **kwargs) -> Property:
    """Create a new property listing."""
    property_obj = Property(
        host_id=host_id,
        title=kwargs.get('title'),
        description=kwargs.get('description'),
        property_type=kwargs.get('property_type'),
        address=kwargs.get('address'),
        city=kwargs.get('city'),
        state=kwargs.get('state'),
        country=kwargs.get('country'),
        zip_code=kwargs.get('zip_code'),
        latitude=kwargs.get('latitude'),
        longitude=kwargs.get('longitude'),
        price_per_night=kwargs.get('price_per_night'),
        max_guests=kwargs.get('max_guests', 1),
        bedrooms=kwargs.get('bedrooms'),
        beds=kwargs.get('beds'),
        bathrooms=kwargs.get('bathrooms'),
        amenities=kwargs.get('amenities', []),
        images=kwargs.get('images', [])
    )
    
    db.session.add(property_obj)
    db.session.commit()
    
    return property_obj


def search_properties(
    city: Optional[str] = None,
    country: Optional[str] = None,
    check_in: Optional[date] = None,
    check_out: Optional[date] = None,
    guests: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    property_type: Optional[str] = None,
    page: int = 1,
    per_page: int = 20
) -> Dict:
    """Search properties with filters."""
    query = Property.query.filter_by(is_active=True)
    
    if city:
        query = query.filter(Property.city.ilike(f'%{city}%'))
    
    if country:
        query = query.filter(Property.country.ilike(f'%{country}%'))
    
    if min_price:
        query = query.filter(Property.price_per_night >= min_price)
    
    if max_price:
        query = query.filter(Property.price_per_night <= max_price)
    
    if property_type:
        query = query.filter(Property.property_type == property_type)
    
    if guests:
        query = query.filter(Property.max_guests >= guests)
    
    # Check availability
    if check_in and check_out:
        from sqlalchemy import and_
        # Get property IDs with conflicting bookings
        conflicting_property_ids = [
            booking.property_id for booking in 
            db.session.query(Booking.property_id).filter(
                and_(
                    Booking.status.in_(['confirmed', 'pending']),
                    Booking.check_in < check_out,
                    Booking.check_out > check_in
                )
            ).distinct().all()
        ]
        
        if conflicting_property_ids:
            query = query.filter(~Property.id.in_(conflicting_property_ids))
    
    total = query.count()
    properties = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return {
        'properties': [p.to_dict() for p in properties.items],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': properties.pages
    }


def get_property_by_id(property_id: str) -> Optional[Property]:
    """Get property by ID."""
    return Property.query.get(property_id)


def update_property(property_id: str, host_id: str, **kwargs) -> Property:
    """Update property."""
    property_obj = get_property_by_id(property_id)
    
    if not property_obj:
        raise ValueError("Property not found")
    
    if property_obj.host_id != host_id:
        raise ValueError("Unauthorized")
    
    allowed_fields = [
        'title', 'description', 'property_type', 'address', 'city',
        'state', 'country', 'zip_code', 'latitude', 'longitude',
        'price_per_night', 'max_guests', 'bedrooms', 'beds', 'bathrooms',
        'amenities', 'images', 'is_active'
    ]
    
    for field in allowed_fields:
        if field in kwargs:
            setattr(property_obj, field, kwargs[field])
    
    db.session.commit()
    
    return property_obj

