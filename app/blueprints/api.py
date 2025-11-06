"""API blueprint."""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from app.utils import format_response, format_error
from app.services import (
    create_property,
    get_property_by_id,
    update_property,
    create_booking,
    get_booking_by_id,
    confirm_booking,
    cancel_booking
)
from app.models import Review, Itinerary
from app.extensions import db

api_bp = Blueprint('api', __name__)


@api_bp.route('/properties', methods=['POST'])
@jwt_required()
def create_property_endpoint():
    """Create a new property listing."""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    try:
        property_obj = create_property(host_id=user_id, **data)
        return jsonify(format_response(property_obj.to_dict(), 'Property created')), 201
    except Exception as e:
        db.session.rollback()
        return jsonify(format_error(str(e))), 400


@api_bp.route('/properties/<property_id>', methods=['GET'])
def get_property(property_id):
    """Get property by ID."""
    property_obj = get_property_by_id(property_id)
    
    if not property_obj:
        return jsonify(format_error('Property not found')), 404
    
    return jsonify(format_response(property_obj.to_dict()))


@api_bp.route('/properties/<property_id>', methods=['PUT'])
@jwt_required()
def update_property_endpoint(property_id):
    """Update property."""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    try:
        property_obj = update_property(property_id, user_id, **data)
        return jsonify(format_response(property_obj.to_dict(), 'Property updated'))
    except ValueError as e:
        return jsonify(format_error(str(e))), 400
    except Exception as e:
        db.session.rollback()
        return jsonify(format_error('Update failed')), 500


@api_bp.route('/bookings', methods=['POST'])
@jwt_required()
def create_booking_endpoint():
    """Create a new booking."""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    property_id = data.get('property_id')
    check_in_str = data.get('check_in')
    check_out_str = data.get('check_out')
    guests = data.get('guests', 1)
    special_requests = data.get('special_requests')
    
    if not all([property_id, check_in_str, check_out_str]):
        return jsonify(format_error('Missing required fields')), 400
    
    try:
        check_in = datetime.fromisoformat(check_in_str).date()
        check_out = datetime.fromisoformat(check_out_str).date()
        
        booking = create_booking(
            property_id=property_id,
            guest_id=user_id,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            special_requests=special_requests
        )
        
        return jsonify(format_response(booking.to_dict(), 'Booking created')), 201
    except ValueError as e:
        return jsonify(format_error(str(e))), 400
    except Exception as e:
        db.session.rollback()
        return jsonify(format_error('Booking failed')), 500


@api_bp.route('/bookings/<booking_id>', methods=['GET'])
@jwt_required()
def get_booking(booking_id):
    """Get booking by ID."""
    user_id = get_jwt_identity()
    booking = get_booking_by_id(booking_id)
    
    if not booking:
        return jsonify(format_error('Booking not found')), 404
    
    if booking.guest_id != user_id:
        return jsonify(format_error('Unauthorized')), 403
    
    return jsonify(format_response(booking.to_dict()))


@api_bp.route('/bookings/<booking_id>/confirm', methods=['POST'])
@jwt_required()
def confirm_booking_endpoint(booking_id):
    """Confirm booking after payment."""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    payment_intent_id = data.get('payment_intent_id')
    
    if not payment_intent_id:
        return jsonify(format_error('Payment intent ID required')), 400
    
    try:
        booking = confirm_booking(booking_id, payment_intent_id)
        return jsonify(format_response(booking.to_dict(), 'Booking confirmed'))
    except ValueError as e:
        return jsonify(format_error(str(e))), 400


@api_bp.route('/bookings/<booking_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_booking_endpoint(booking_id):
    """Cancel a booking."""
    user_id = get_jwt_identity()
    
    try:
        booking = cancel_booking(booking_id, user_id)
        return jsonify(format_response(booking.to_dict(), 'Booking cancelled'))
    except ValueError as e:
        return jsonify(format_error(str(e))), 400


@api_bp.route('/properties/<property_id>/reviews', methods=['POST'])
@jwt_required()
def create_review(property_id):
    """Create a review for a property."""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    rating = data.get('rating')
    comment = data.get('comment')
    booking_id = data.get('booking_id')
    
    if not rating or rating < 1 or rating > 5:
        return jsonify(format_error('Rating must be between 1 and 5')), 400
    
    property_obj = get_property_by_id(property_id)
    if not property_obj:
        return jsonify(format_error('Property not found')), 404
    
    review = Review(
        property_id=property_id,
        author_id=user_id,
        booking_id=booking_id,
        rating=rating,
        comment=comment
    )
    
    db.session.add(review)
    db.session.commit()
    
    return jsonify(format_response(review.to_dict(), 'Review created')), 201


@api_bp.route('/itineraries', methods=['POST'])
@jwt_required()
def create_itinerary():
    """Create an itinerary."""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    itinerary = Itinerary(
        user_id=user_id,
        title=data.get('title'),
        start_date=datetime.fromisoformat(data['start_date']).date() if data.get('start_date') else None,
        end_date=datetime.fromisoformat(data['end_date']).date() if data.get('end_date') else None,
        bookings=data.get('bookings', []),
        notes=data.get('notes')
    )
    
    db.session.add(itinerary)
    db.session.commit()
    
    return jsonify(format_response(itinerary.to_dict(), 'Itinerary created')), 201


@api_bp.route('/itineraries', methods=['GET'])
@jwt_required()
def get_itineraries():
    """Get user itineraries."""
    user_id = get_jwt_identity()
    
    itineraries = Itinerary.query.filter_by(user_id=user_id).all()
    
    return jsonify(format_response([it.to_dict() for it in itineraries]))

