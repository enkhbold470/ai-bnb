"""Main blueprint."""
from flask import Blueprint, render_template, request, jsonify
from app.utils import format_response, format_error
from app.services import search_properties, get_property_by_id
from app.services.ai_service import get_ai_recommendations_sync
from datetime import datetime

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Home page."""
    return render_template('index.html')


@main_bp.route('/search')
def search():
    """Search properties."""
    city = request.args.get('city', '')
    country = request.args.get('country', '')
    check_in = request.args.get('check_in')
    check_out = request.args.get('check_out')
    guests = request.args.get('guests', type=int)
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    property_type = request.args.get('property_type')
    page = request.args.get('page', 1, type=int)
    
    check_in_date = None
    check_out_date = None
    
    if check_in:
        try:
            # Try ISO format first
            check_in_date = datetime.fromisoformat(check_in).date()
        except ValueError:
            try:
                # Try MM/DD/YYYY format
                check_in_date = datetime.strptime(check_in, '%m/%d/%Y').date()
            except ValueError:
                pass
    
    if check_out:
        try:
            # Try ISO format first
            check_out_date = datetime.fromisoformat(check_out).date()
        except ValueError:
            try:
                # Try MM/DD/YYYY format
                check_out_date = datetime.strptime(check_out, '%m/%d/%Y').date()
            except ValueError:
                pass
    
    results = search_properties(
        city=city or None,
        country=country or None,
        check_in=check_in_date,
        check_out=check_out_date,
        guests=guests,
        min_price=min_price,
        max_price=max_price,
        property_type=property_type,
        page=page
    )
    
    if request.headers.get('Content-Type') == 'application/json':
        return jsonify(format_response(results))
    
    return render_template('search.html', results=results or {'properties': [], 'total': 0, 'page': 1, 'per_page': 20, 'pages': 0})


@main_bp.route('/property/<property_id>')
def property_detail(property_id):
    """Property detail page."""
    property_obj = get_property_by_id(property_id)
    
    if not property_obj:
        return {'error': 'Property not found'}, 404
    
    if request.headers.get('Content-Type') == 'application/json':
        return jsonify(format_response(property_obj.to_dict()))
    
    return render_template('property_detail.html', property=property_obj)


@main_bp.route('/ai-recommendations', methods=['POST'])
def ai_recommendations():
    """Get AI-powered recommendations or parse natural language query."""
    data = request.get_json()
    
    query = data.get('query') or data.get('destination')
    parse_only = data.get('parse_only', False)
    
    if parse_only:
        # Parse natural language query and return structured data
        from app.services.ai_service import parse_natural_language_query
        parsed = parse_natural_language_query(query)
        return jsonify(format_response(parsed))
    
    check_in = data.get('check_in')
    check_out = data.get('check_out')
    guests = data.get('guests', 1)
    preferences = data.get('preferences')
    
    if not all([query, check_in, check_out]):
        return jsonify(format_error('Missing required fields')), 400
    
    recommendations = get_ai_recommendations_sync(
        destination=query,
        check_in=check_in,
        check_out=check_out,
        guests=guests,
        preferences=preferences
    )
    
    return jsonify(format_response(recommendations))

