#!/usr/bin/env python3
"""
Simple startup script for bot system
"""

# Must stay first: uvicorn imports bot_api by name, which prints emoji on load.
import console_encoding  # noqa: E402,F401

import uvicorn
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("Starting Bot API Server...")
    print("Server will be available at: http://localhost:8001")
    print("API Documentation: http://localhost:8001/docs")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        uvicorn.run(
            "bot_api:app",
            host="0.0.0.0",
            port=8001,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nBot server stopped")
    except Exception as e:
        print(f"Error starting bot server: {e}")
        sys.exit(1)
