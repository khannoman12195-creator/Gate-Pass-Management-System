#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Gate Pass Management System (GPMS)
Application Entry Point

This is the main entry point for running the Flask application.
Ensure you have activated the virtual environment before running this file.

Usage:
    python app.py
    
The application will start on http://localhost:5000
"""

import os
import sys

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Import the Flask application from the gpms package
from gpms.app import create_app

# Create the Flask application
app = create_app()

if __name__ == '__main__':
    # Get configuration from environment or use default
    debug_mode = os.getenv('FLASK_ENV') == 'development'
    port = int(os.getenv('FLASK_PORT', 5000))
    
    print("\n" + "="*60)
    print("🎫 Gate Pass Management System (GPMS)")
    print("="*60)
    print(f"🚀 Server starting...")
    print(f"📍 Access at: http://localhost:{port}")
    print(f"🔧 Debug Mode: {debug_mode}")
    print("\n📝 Default Login Credentials:")
    print("   Admin: admin@gpms.com / admin123")
    print("   Security: security01@gpms.com / security123")
    print("\n💡 To stop the server, press CTRL+C")
    print("="*60 + "\n")
    
    # Run the Flask development server
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug_mode,
        use_reloader=debug_mode
    )
