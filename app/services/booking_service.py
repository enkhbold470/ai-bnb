"""Booking service."""
from typing import Optional, Dict
from datetime import date, timedelta
from decimal import Decimal
from app.extensions import db
from app.models import Booking, Property


def calculate_total_price(property_obj: Property, check_in: date, check_out: date, guests: int) -> Decimal:
    """Calculate total booking price."""
    nights = (check_out - check_in).days
    
    if nights <= 0:
        raise ValueError("Check-out must be after check-in")
    
    if guests > property_obj.max_guests:
        raise ValueError(f"Maximum {property_obj.max_guests} guests allowed")
    
    total = Decimal(str(property_obj.price_per_night)) * nights
    
    return total


def check_availability(property_id: str, check_in: date, check_out: date) -> bool:
    """Check if property is available for given dates."""
    conflicting = Booking.query.filter(
        Booking.property_id == property_id,
        Booking.status.in_(['confirmed', 'pending']),
        Booking.check_in < check_out,
        Booking.check_out > check_in
    ).first()
    
    return conflicting is None


def create_booking(
    property_id: str,
    guest_id: str,
    check_in: date,
    check_out: date,
    guests: int,
    special_requests: Optional[str] = None
) -> Booking:
    """Create a new booking."""
    property_obj = Property.query.get(property_id)
    
    if not property_obj:
        raise ValueError("Property not found")
    
    if not check_availability(property_id, check_in, check_out):
        raise ValueError("Property not available for selected dates")
    
    total_price = calculate_total_price(property_obj, check_in, check_out, guests)
    
    booking = Booking(
        property_id=property_id,
        guest_id=guest_id,
        check_in=check_in,
        check_out=check_out,
        guests=guests,
        total_price=total_price,
        special_requests=special_requests,
        status='pending'
    )
    
    db.session.add(booking)
    db.session.commit()
    
    return booking


def get_booking_by_id(booking_id: str) -> Optional[Booking]:
    """Get booking by ID."""
    return Booking.query.get(booking_id)


def confirm_booking(booking_id: str, payment_intent_id: str) -> Booking:
    """Confirm booking after payment."""
    booking = get_booking_by_id(booking_id)
    
    if not booking:
        raise ValueError("Booking not found")
    
    booking.status = 'confirmed'
    booking.payment_status = 'paid'
    booking.payment_intent_id = payment_intent_id
    
    db.session.commit()
    
    return booking


def cancel_booking(booking_id: str, user_id: str) -> Booking:
    """Cancel a booking."""
    booking = get_booking_by_id(booking_id)
    
    if not booking:
        raise ValueError("Booking not found")
    
    if booking.guest_id != user_id:
        raise ValueError("Unauthorized")
    
    booking.status = 'cancelled'
    booking.payment_status = 'refunded'
    
    db.session.commit()
    
    return booking

