"""Vercel serverless entry point."""
from app import create_app
import os

app = create_app(config_name=os.environ.get('FLASK_ENV', 'production'))

# For local development
if __name__ == "__main__":
    app.run(debug=True)
