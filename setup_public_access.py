#!/usr/bin/env python3
"""
Simple ngrok launcher for FastAPI server
This creates a public URL for your teammates to access the API
"""

import subprocess
import time
import requests
import json
import webbrowser

def setup_ngrok():
    """Setup ngrok for public access"""
    print("🌍 Setting up ngrok for public access...")
    print("📋 IMPORTANT: Make sure you have ngrok installed!")
    print("")
    print("📥 If ngrok is not installed:")
    print("   1. Go to https://ngrok.com/download")
    print("   2. Download and extract ngrok.exe") 
    print("   3. Sign up at ngrok.com and get your auth token")
    print("   4. Run: ngrok authtoken YOUR_TOKEN")
    print("")
    
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/api/v1/health", timeout=5)
        if response.status_code == 200:
            print("✅ FastAPI server is running on localhost:8000")
        else:
            print("❌ FastAPI server not responding")
            return
    except requests.exceptions.RequestException:
        print("❌ FastAPI server is not running!")
        print("🚀 Please start the server first:")
        print("   uvicorn civic_api:app --host 0.0.0.0 --port 8000 --reload")
        return
    
    # Start ngrok tunnel
    print("🌐 Starting ngrok tunnel...")
    try:
        # Start ngrok in background
        process = subprocess.Popen(
            ["ngrok", "http", "8000"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NEW_CONSOLE if hasattr(subprocess, 'CREATE_NEW_CONSOLE') else 0
        )
        
        # Wait for ngrok to start
        time.sleep(3)
        
        # Get public URL
        try:
            tunnel_response = requests.get("http://localhost:4040/api/tunnels", timeout=10)
            if tunnel_response.status_code == 200:
                tunnels = tunnel_response.json()
                if tunnels["tunnels"]:
                    public_url = tunnels["tunnels"][0]["public_url"]
                    print(f"🎉 SUCCESS! Your public API is available at:")
                    print(f"🔗 {public_url}")
                    print(f"📚 API Documentation: {public_url}/docs")
                    print(f"🏥 Health Check: {public_url}/api/v1/health")
                    print("")
                    print("📱 SHARE WITH TEAMMATES:")
                    print(f"   Base URL: {public_url}")
                    print(f"   Report Issue: POST {public_url}/api/v1/issues/report")
                    print(f"   Get Issue: GET {public_url}/api/v1/issues/{{id}}")
                    print("")
                    print("⏰ This tunnel will stay active while both ngrok and the API server are running")
                    print("🛑 Press Ctrl+C to stop")
                    
                    # Open browser
                    webbrowser.open(f"{public_url}/docs")
                    
                    return public_url
                else:
                    print("❌ No tunnels found")
            else:
                print(f"❌ Failed to get tunnel info: {tunnel_response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ Failed to get ngrok tunnel info: {e}")
            
    except FileNotFoundError:
        print("❌ ngrok not found!")
        print("📥 Please install ngrok:")
        print("   1. Download from: https://ngrok.com/download")
        print("   2. Extract ngrok.exe to a folder in your PATH")
        print("   3. Run: ngrok authtoken YOUR_TOKEN")
    except Exception as e:
        print(f"❌ Error starting ngrok: {e}")

def main():
    """Main function"""
    print("🚀 Civic API Public Access Setup")
    print("=" * 40)
    setup_ngrok()
    
    # Keep running
    try:
        print("\n🔄 Keeping tunnel alive... Press Ctrl+C to stop")
        while True:
            time.sleep(30)
            try:
                # Check if server is still running
                requests.get("http://localhost:8000/api/v1/health", timeout=5)
                print("✅ Server still running...")
            except:
                print("❌ Server stopped!")
                break
    except KeyboardInterrupt:
        print("\n🛑 Stopping tunnel...")

if __name__ == "__main__":
    main()