#!/usr/bin/env python3
"""
Test script for write.riepu.fi installation
Run this after deployment to verify everything is working
"""

import os
import sys
import requests
from datetime import datetime

# Colors for output
GREEN = '\033[0;32m'
RED = '\033[0;31m'
YELLOW = '\033[1;33m'
NC = '\033[0m'  # No Color

def print_success(msg):
    print(f"{GREEN}✓ {msg}{NC}")

def print_error(msg):
    print(f"{RED}✗ {msg}{NC}")

def print_warning(msg):
    print(f"{YELLOW}⚠ {msg}{NC}")

def test_dependencies():
    """Test if all Python dependencies are installed"""
    print("\n1. Testing Python Dependencies...")

    try:
        import flask
        print_success("Flask installed")
    except ImportError:
        print_error("Flask not installed")
        return False

    try:
        import flask_sqlalchemy
        print_success("Flask-SQLAlchemy installed")
    except ImportError:
        print_error("Flask-SQLAlchemy not installed")
        return False

    try:
        import psycopg2
        print_success("psycopg2 installed")
    except ImportError:
        print_error("psycopg2 not installed")
        return False

    try:
        from googleapiclient.discovery import build
        print_success("Google API Client installed")
    except ImportError:
        print_error("Google API Client not installed")
        return False

    try:
        import markdown
        print_success("Markdown library installed")
    except ImportError:
        print_error("Markdown library not installed")
        return False

    return True

def test_files():
    """Test if all required files exist"""
    print("\n2. Testing File Structure...")

    required_files = [
        'app.py',
        'config.py',
        'models.py',
        'gdrive_service.py',
        'wordpress_service.py',
        'requirements.txt',
        'templates/base.html',
        'templates/index.html',
        'templates/editor.html',
        'static/css/style.css',
        'static/js/index.js',
        'static/js/editor.js',
    ]

    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print_success(f"{file} exists")
        else:
            print_error(f"{file} missing")
            all_exist = False

    return all_exist

def test_database():
    """Test database connection"""
    print("\n3. Testing Database Connection...")

    try:
        from app import app, db, Article
        with app.app_context():
            # Try to query database
            count = Article.query.count()
            print_success(f"Database connected ({count} articles)")
            return True
    except Exception as e:
        print_error(f"Database connection failed: {e}")
        return False

def test_google_drive():
    """Test Google Drive credentials"""
    print("\n4. Testing Google Drive Setup...")

    creds_path = os.environ.get('GDRIVE_CREDENTIALS_PATH', '/root/riepu-complete-system/review-bot/credentials.json')
    token_path = os.environ.get('GDRIVE_TOKEN_PATH', '/root/riepu-complete-system/review-bot/token.pickle')

    if os.path.exists(creds_path):
        print_success("credentials.json found")
    else:
        print_error(f"credentials.json not found at {creds_path}")
        return False

    if os.path.exists(token_path):
        print_success("token.pickle found")
    else:
        print_error(f"token.pickle not found at {token_path}")
        return False

    try:
        from gdrive_service import GoogleDriveService
        gdrive = GoogleDriveService(creds_path, token_path)
        gdrive.authenticate()
        print_success("Google Drive authentication successful")
        return True
    except Exception as e:
        print_error(f"Google Drive authentication failed: {e}")
        return False

def test_wordpress():
    """Test WordPress credentials"""
    print("\n5. Testing WordPress Configuration...")

    wp_url = os.environ.get('WORDPRESS_URL')
    wp_user = os.environ.get('WORDPRESS_USERNAME')
    wp_pass = os.environ.get('WORDPRESS_PASSWORD')

    if not wp_url:
        print_warning("WORDPRESS_URL not set")
        return False
    else:
        print_success(f"WordPress URL: {wp_url}")

    if not wp_user:
        print_warning("WORDPRESS_USERNAME not set")
        return False
    else:
        print_success(f"WordPress User: {wp_user}")

    if not wp_pass:
        print_warning("WORDPRESS_PASSWORD not set")
        return False
    else:
        print_success("WordPress password is set")

    try:
        from wordpress_service import WordPressService
        wp = WordPressService(wp_url, wp_user, wp_pass)
        result = wp.test_connection()
        if result['success']:
            print_success("WordPress connection successful")
            return True
        else:
            print_error(f"WordPress connection failed: {result.get('error')}")
            return False
    except Exception as e:
        print_error(f"WordPress test failed: {e}")
        return False

def test_app_running():
    """Test if the app is running"""
    print("\n6. Testing Application...")

    port = os.environ.get('PORT', '8003')
    url = f"http://localhost:{port}"

    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print_success(f"Application is running on port {port}")
            return True
        else:
            print_error(f"Application returned status code {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_warning(f"Application not running on port {port}")
        return False
    except Exception as e:
        print_error(f"Error testing application: {e}")
        return False

def main():
    print("=" * 60)
    print("write.riepu.fi - Installation Test")
    print("=" * 60)

    results = {
        'Dependencies': test_dependencies(),
        'Files': test_files(),
        'Database': test_database(),
        'Google Drive': test_google_drive(),
        'WordPress': test_wordpress(),
        'Application': test_app_running(),
    }

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    for test, passed in results.items():
        if passed:
            print_success(test)
        else:
            print_error(test)

    all_passed = all(results.values())

    print("\n" + "=" * 60)
    if all_passed:
        print_success("All tests passed! ✨")
        print_success("Your write.riepu.fi is ready to use!")
        print("\nNext steps:")
        print("  - Visit https://write.riepu.fi")
        print("  - Create your first article")
        print("  - Test publishing to WordPress")
    else:
        print_error("Some tests failed. Please check the errors above.")
        print("\nTroubleshooting:")
        print("  - Check logs: journalctl -u riepu-write -f")
        print("  - Verify environment variables in service file")
        print("  - Ensure all dependencies are installed")
    print("=" * 60)

    sys.exit(0 if all_passed else 1)

if __name__ == '__main__':
    main()
