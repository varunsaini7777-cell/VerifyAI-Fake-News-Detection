#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Entry point for the Fake News Detection application.
Run this from the project root directory.
"""

import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Fix Windows encoding issues
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from backend.app import create_app

if __name__ == "__main__":
    try:
        app = create_app()
        print("[OK] Starting Fake News Detection Server...")
        print("[*] URL: http://localhost:5000")
        print("[!] Press CTRL+C to stop")
        print("-" * 50)
        app.run(debug=True, port=5000)
    except Exception as e:
        print(f"[ERROR] Failed to start: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
