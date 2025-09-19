#!/usr/bin/env python3
"""
Test script to verify environment variables and basic functionality
"""
import os
import sys

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✓ Loaded .env file")
except ImportError:
    print("⚠ python-dotenv not installed, using system environment variables only")

def test_environment():
    """Test if required environment variables are set"""
    print("Testing environment variables...")
    
    # Check OpenRouter API key
    api_key = os.getenv('OPENROUTER_API_KEY')
    if api_key:
        print(f"✓ OPENROUTER_API_KEY is set (length: {len(api_key)})")
        if api_key.startswith('sk-or-'):
            print("✓ API key format looks correct")
        else:
            print("⚠ API key format may be incorrect (should start with 'sk-or-')")
    else:
        print("✗ OPENROUTER_API_KEY is not set")
    
    # Check SECRET_KEY
    secret_key = os.getenv('SECRET_KEY')
    if secret_key:
        print(f"✓ SECRET_KEY is set (length: {len(secret_key)})")
    else:
        print("✗ SECRET_KEY is not set")
    
    # Check Flask environment
    flask_env = os.getenv('FLASK_ENV', 'production')
    print(f"Flask environment: {flask_env}")
    
    return api_key and secret_key

def test_imports():
    """Test if all required packages can be imported"""
    print("\nTesting imports...")
    
    try:
        import flask
        print("✓ Flask imported successfully")
    except ImportError as e:
        print(f"✗ Flask import failed: {e}")
        return False
    
    try:
        import requests
        print("✓ Requests imported successfully")
    except ImportError as e:
        print(f"✗ Requests import failed: {e}")
        return False
    
    try:
        import sqlite3
        print("✓ SQLite3 imported successfully")
    except ImportError as e:
        print(f"✗ SQLite3 import failed: {e}")
        return False
    
    return True

def test_database():
    """Test database functionality"""
    print("\nTesting database...")
    
    try:
        from auth import UserAuth
        auth = UserAuth()
        print("✓ UserAuth initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        return False

if __name__ == "__main__":
    print("CheerBot Environment Test")
    print("=" * 30)
    
    env_ok = test_environment()
    imports_ok = test_imports()
    db_ok = test_database()
    
    print("\n" + "=" * 30)
    if env_ok and imports_ok and db_ok:
        print("✓ All tests passed! App should work correctly.")
        sys.exit(0)
    else:
        print("✗ Some tests failed. Check the issues above.")
        sys.exit(1)