import os

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'your_username',
    'password': 'your_password',
    'database': 'prompt_exploration'
}

# Flask configuration
FLASK_CONFIG = {
    'SECRET_KEY': os.environ.get('SECRET_KEY', 'your-secret-key-here'),
    'SESSION_COOKIE_SAMESITE': 'Lax',
    'SESSION_COOKIE_SECURE': False  # Set to True in production with HTTPS
}

# Instructions:
# 1. Copy this file to config.py
# 2. Replace the database credentials with your actual values
# 3. Keep config.py out of version control (it's in .gitignore)
