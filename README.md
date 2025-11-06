# AI-BnB

AI-powered travel booking platform built with Flask, ready for Vercel deployment.

## Features

- **User Authentication**: Registration, login, and JWT-based authentication
- **Property Search**: Advanced search with filters (location, dates, price, guests)
- **Booking System**: Create, confirm, and manage bookings
- **AI Recommendations**: Powered by Dedalus Labs MCP for personalized travel suggestions
- **Reviews & Ratings**: User reviews and ratings for properties
- **Itinerary Management**: Organize multiple bookings into itineraries
- **Modern UI**: Built with Tailwind CSS and HTMX for dynamic interactions

## Tech Stack

- **Backend**: Flask 3.0
- **Database**: PostgreSQL (via Neon) / SQLite (development)
- **ORM**: SQLAlchemy with Flask-SQLAlchemy
- **Authentication**: Flask-JWT-Extended
- **AI Integration**: Dedalus Labs SDK
- **Frontend**: Tailwind CSS, HTMX
- **Deployment**: Vercel

## Setup

### Prerequisites

- Python 3.9+
- PostgreSQL database (or SQLite for development)
- Dedalus Labs API key (optional, for AI features)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-bnb
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

Required environment variables:
- `SECRET_KEY`: Flask secret key
- `DATABASE_URL`: PostgreSQL connection string (or SQLite path)
- `JWT_SECRET_KEY`: JWT signing key
- `DEDALUS_API_KEY`: Dedalus Labs API key (optional)
- `OPENAI_API_KEY`: OpenAI API key (optional)

5. Initialize database:
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

6. Seed the database with mock data:
```bash
python seed_db.py
```

7. Run the application:
```bash
python api.py
```

## Deployment to Vercel

1. Install Vercel CLI:
```bash
npm i -g vercel
```

2. Deploy:
```bash
vercel
```

3. Set environment variables in Vercel dashboard:
   - Go to your project settings
   - Add all required environment variables
   - Redeploy

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user (requires auth)
- `POST /auth/logout` - Logout user

### Properties
- `GET /search` - Search properties
- `GET /property/<id>` - Get property details
- `POST /api/properties` - Create property (requires auth)
- `PUT /api/properties/<id>` - Update property (requires auth)

### Bookings
- `POST /api/bookings` - Create booking (requires auth)
- `GET /api/bookings/<id>` - Get booking (requires auth)
- `POST /api/bookings/<id>/confirm` - Confirm booking (requires auth)
- `POST /api/bookings/<id>/cancel` - Cancel booking (requires auth)

### Reviews
- `POST /api/properties/<id>/reviews` - Create review (requires auth)

### Itineraries
- `POST /api/itineraries` - Create itinerary (requires auth)
- `GET /api/itineraries` - Get user itineraries (requires auth)

### AI Features
- `POST /ai-recommendations` - Get AI-powered travel recommendations

## Project Structure

```
ai-bnb/
├── app/
│   ├── __init__.py          # Application factory
│   ├── config.py            # Configuration classes
│   ├── extensions.py       # Flask extensions
│   ├── blueprints/          # Route blueprints
│   │   ├── main.py         # Main routes
│   │   ├── auth.py         # Authentication routes
│   │   └── api.py          # API endpoints
│   ├── models/             # Database models
│   │   └── user.py         # User, Property, Booking models
│   ├── services/           # Business logic
│   │   ├── user_service.py
│   │   ├── property_service.py
│   │   ├── booking_service.py
│   │   └── ai_service.py
│   ├── templates/          # Jinja2 templates
│   │   ├── base.html
│   │   ├── index.html
│   │   └── auth/
│   └── utils/              # Utility functions
├── public/                 # Static files
│   ├── css/
│   └── js/
├── migrations/             # Alembic migrations
├── tests/                  # Test suite
├── api.py                  # Vercel entry point
├── vercel.json             # Vercel configuration
└── requirements.txt        # Python dependencies
```

## Development

### Running Tests

```bash
pytest
```

### Database Migrations

```bash
# Create migration
flask db migrate -m "Description"

# Apply migration
flask db upgrade

# Rollback migration
flask db downgrade
```

## License

MIT License
