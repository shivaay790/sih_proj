#!/usr/bin/env python3
"""
Startup script for the complete bot system
"""

import subprocess
import sys
import time
import os
from pathlib import Path

def start_backend():
    """Start the main backend server"""
    print("🚀 Starting main backend server...")
    try:
        # Start main.py on port 8000
        main_process = subprocess.Popen([
            sys.executable, "main.py"
        ], cwd=os.path.dirname(os.path.abspath(__file__)))
        
        print("✅ Main backend server started on port 8000")
        return main_process
    except Exception as e:
        print(f"❌ Failed to start main backend: {e}")
        return None

def start_bot_api():
    """Start the bot API server"""
    print("🤖 Starting bot API server...")
    try:
        # Start bot_api.py on port 8001
        bot_process = subprocess.Popen([
            sys.executable, "bot_api.py"
        ], cwd=os.path.dirname(os.path.abspath(__file__)))
        
        print("✅ Bot API server started on port 8001")
        return bot_process
    except Exception as e:
        print(f"❌ Failed to start bot API: {e}")
        return None

def run_tests():
    """Run system tests"""
    print("🧪 Running system tests...")
    try:
        result = subprocess.run([
            sys.executable, "test_bot_system.py"
        ], cwd=os.path.dirname(os.path.abspath(__file__)), capture_output=True, text=True)
        
        print("Test Output:")
        print(result.stdout)
        if result.stderr:
            print("Test Errors:")
            print(result.stderr)
        
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Failed to run tests: {e}")
        return False

def main():
    """Main startup function"""
    print("🎯 Starting Complete Bot System")
    print("="*50)
    
    # Run tests first
    if not run_tests():
        print("⚠️ Tests failed, but continuing with startup...")
    
    print("\n" + "="*50)
    
    # Start servers
    main_process = start_backend()
    time.sleep(2)  # Give main backend time to start
    
    bot_process = start_bot_api()
    time.sleep(2)  # Give bot API time to start
    
    if main_process and bot_process:
        print("\n🎉 Both servers started successfully!")
        print("\n📋 Available Services:")
        print("   • Main Backend: http://localhost:8000")
        print("   • Bot API: http://localhost:8001")
        print("   • Frontend: http://localhost:3000 (run 'npm run dev' in frontend folder)")
        print("\n🔗 Key Endpoints:")
        print("   • Chat: POST http://localhost:8001/chat")
        print("   • Disputes: POST http://localhost:8001/dispute")
        print("   • Health: GET http://localhost:8001/health")
        print("\n💡 Press Ctrl+C to stop all servers")
        
        try:
            # Keep running until interrupted
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Shutting down servers...")
            if main_process:
                main_process.terminate()
            if bot_process:
                bot_process.terminate()
            print("✅ Servers stopped")
    else:
        print("❌ Failed to start one or more servers")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
