import os
from datetime import timedelta

class Config:
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'postgresql://riepu:riepu@localhost/riepu_reviews')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Google Drive
    GDRIVE_CREDENTIALS_PATH = os.environ.get('GDRIVE_CREDENTIALS_PATH', '/root/riepu-complete-system/review-bot/credentials.json')
    GDRIVE_TOKEN_PATH = os.environ.get('GDRIVE_TOKEN_PATH', '/root/riepu-complete-system/review-bot/token.pickle')
    GDRIVE_DRAFTS_FOLDER = os.environ.get('GDRIVE_DRAFTS_FOLDER', 'Riepu Drafts')

    # WordPress
    WORDPRESS_URL = os.environ.get('WORDPRESS_URL', 'https://riepu.fi')
    WORDPRESS_USERNAME = os.environ.get('WORDPRESS_USERNAME', '')
    WORDPRESS_PASSWORD = os.environ.get('WORDPRESS_PASSWORD', '')

    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # App specific
    PORT = int(os.environ.get('PORT', 8003))
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
