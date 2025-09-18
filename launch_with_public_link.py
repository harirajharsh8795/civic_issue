"""
Civic Issue Reporting System - Enhanced App Launcher
Creates both local and public shareable links
"""

import subprocess
import sys
import os
import time
import threading
import webbrowser
from pyngrok import ngrok

def kill_existing_processes():
    """Kill any existing Streamlit processes"""
    try:
        subprocess.run(["taskkill", "/F", "/IM", "python.exe"], capture_output=True)
        time.sleep(2)
    except:
        pass

def start_ngrok_tunnel(port):
    """Start ngrok tunnel for public access"""
    try:
        # Kill any existing ngrok processes
        ngrok.kill()
        
        # Create public tunnel
        public_tunnel = ngrok.connect(port)
        return public_tunnel.public_url
    except Exception as e:
        print(f"⚠️  Could not create public tunnel: {e}")
        return None

def open_browser(url, delay=3):
    """Open browser after a delay"""
    time.sleep(delay)
    webbrowser.open(url)

def main():
    print("🏛️ Civic Issue Reporting System - Enhanced Launcher")
    print("=" * 60)
    print("🚀 Starting the web application...")
    print("⏳ This may take a moment to load AI models...")
    print("=" * 60)
    
    # Configuration
    port = 8501
    project_dir = r"d:\Desktop\civic_ai_projects"
    python_exe = r"D:/Desktop/civic_ai_projects/.venv/Scripts/python.exe"
    
    # Change to project directory
    os.chdir(project_dir)
    
    # Kill existing processes
    print("🧹 Cleaning up existing processes...")
    kill_existing_processes()
    
    try:
        # Start ngrok tunnel first
        print("🌐 Creating public shareable link...")
        public_url = start_ngrok_tunnel(port)
        
        # Local URLs
        local_url = f"http://localhost:{port}"
        network_url = f"http://127.0.0.1:{port}"
        
        print("\n" + "=" * 60)
        print("✅ CIVIC ISSUE REPORTER IS READY!")
        print("=" * 60)
        print(f"🏠 Local Access:     {local_url}")
        print(f"🏠 Network Access:   {network_url}")
        
        if public_url:
            print(f"🌐 Public Link:      {public_url}")
            print("   ↳ Share this link with anyone!")
        else:
            print("🌐 Public Link:      Failed to create")
            print("   ↳ Only local access available")
        
        print("=" * 60)
        print("📱 Your browser will open automatically in 3 seconds...")
        print("⚠️  Keep this window open to keep the server running")
        print("⚠️  Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Start browser in background
        threading.Thread(target=open_browser, args=(local_url,), daemon=True).start()
        
        # Start Streamlit app
        print("🤖 Loading AI models and starting server...")
        subprocess.run([
            python_exe, 
            "-m", "streamlit", "run", "civic_app.py", 
            "--server.port", str(port),
            "--server.address", "0.0.0.0",  # Allow external connections
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false"
        ])
        
    except KeyboardInterrupt:
        print("\n" + "=" * 60)
        print("🛑 Shutting down server...")
        
        # Cleanup ngrok
        try:
            ngrok.kill()
        except:
            pass
            
        print("✅ Server stopped successfully!")
        print("Thank you for using Civic Issue Reporting System! 🙏")
        print("=" * 60)
        
    except FileNotFoundError:
        print("❌ Error: Python virtual environment not found!")
        print("Please ensure the virtual environment is set up correctly.")
        
    except Exception as e:
        print(f"❌ Error running the app: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check if all dependencies are installed")
        print("2. Ensure AI models are trained and available")
        print("3. Try running: pip install -r requirements.txt")

if __name__ == "__main__":
    main()