#!/bin/bash

# Script to create a Vercel-compatible Flask project structure

PROJECT_NAME="myproject"
mkdir -p $PROJECT_NAME
cd $PROJECT_NAME

# Create main app directories
mkdir -p app/{models,blueprints,templates/{auth},config,extensions,services,utils}
mkdir -p public/{css,js,images}
mkdir -p migrations/versions
mkdir -p tests
mkdir -p instance

# Create Python files
touch app/{__init__.py,config.py,extensions.py,services/__init__.py,services/user_service.py,utils/__init__.py,utils/helpers.py}
touch app/models/{__init__.py,user.py}
touch app/blueprints/{__init__.py,main.py,auth.py,api.py,admin.py}
touch requirements.txt
touch instance/config.py

# Create templates
touch app/templates/base.html app/templates/index.html app/templates/auth/login.html

# Create test files
touch tests/{__init__.py,conftest.py,test_models.py,test_routes.py,test_services.py}

# Create static assets
touch public/css/style.css public/js/script.js public/images/logo.png

# Create environment files
touch .env .flaskenv

# Create Vercel entry point and config
cat > api.py << EOF
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run()
EOF

cat > vercel.json << EOF
{
  "version": 2,
  "builds": [
    {
      "src": "api.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "/"
    }
  ]
}
EOF

# Create README.md
cat > README.md << EOF
# My Flask Project

This project is structured for Vercel deployment and follows industry best practices for Flask applications.
EOF

echo "✅ Flask project structure created for Vercel deployment."
