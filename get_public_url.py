#!/usr/bin/env python3
"""
Get Public URL using ngrok for FastAPI server
This script will create a public tunnel and display the URL for sharing with teammates
"""

import subprocess
import time
import requests
import json
import os
import sys
from pathlib import Path

def check_fastapi_running():
    """Check if FastAPI server is running on port 8000"""
    try:
        response = requests.get("http://localhost:8000/api/v1/health", timeout=5)
        if response.status_code == 200:
            print("✅ FastAPI server is running on port 8000")
            return True
    except:
        pass
    
    print("❌ FastAPI server is not running on port 8000")
    print("💡 Please start the FastAPI server first:")
    print("   python start_api.py")
    print("   OR")
    print("   uvicorn civic_api:app --host 0.0.0.0 --port 8000")
    return False

def setup_ngrok_with_authtoken():
    """Guide user through ngrok setup"""
    print("🔧 NGROK SETUP REQUIRED")
    print("="*50)
    print("To get a public URL, you need to:")
    print("1. Sign up for free at: https://dashboard.ngrok.com/signup")
    print("2. Go to: https://dashboard.ngrok.com/get-started/your-authtoken")
    print("3. Copy your authtoken")
    print("4. Run: ngrok authtoken YOUR_AUTHTOKEN")
    print("="*50)
    
    authtoken = input("\n📝 Enter your ngrok authtoken (or press Enter to skip): ").strip()
    
    if authtoken:
        try:
            # Set the authtoken
            result = subprocess.run(['ngrok', 'authtoken', authtoken], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Authtoken configured successfully!")
                return True
            else:
                print(f"❌ Failed to set authtoken: {result.stderr}")
        except FileNotFoundError:
            print("❌ ngrok is not installed or not in PATH")
            print("📥 Please download ngrok from: https://ngrok.com/download")
    
    return False

def start_ngrok_tunnel():
    """Start ngrok tunnel and get public URL"""
    print("\n🌐 Starting ngrok tunnel...")
    
    try:
        # Start ngrok tunnel in background
        process = subprocess.Popen(['ngrok', 'http', '8000'], 
                                 stdout=subprocess.DEVNULL, 
                                 stderr=subprocess.DEVNULL)
        
        # Wait for ngrok to start
        print("⏳ Waiting for ngrok to start...")
        time.sleep(5)
        
        # Get tunnel info from ngrok API
        for attempt in range(10):  # Try for 10 seconds
            try:
                response = requests.get("http://localhost:4040/api/tunnels", timeout=2)
                if response.status_code == 200:
                    tunnels = response.json()
                    if tunnels.get('tunnels'):
                        public_url = tunnels['tunnels'][0]['public_url']
                        return public_url, process
                    
            except requests.exceptions.RequestException:
                pass
            
            time.sleep(1)
            print(f"⏳ Still waiting... ({attempt + 1}s)")
        
        print("❌ Failed to get tunnel information")
        process.terminate()
        return None, None
        
    except FileNotFoundError:
        print("❌ ngrok is not installed")
        print("📥 Download from: https://ngrok.com/download")
        return None, None
    except Exception as e:
        print(f"❌ Error starting ngrok: {e}")
        return None, None

def print_public_urls(public_url):
    """Print the public URLs for sharing"""
    print("\n" + "="*80)
    print("🎉 YOUR CIVIC API IS NOW PUBLIC!")
    print("="*80)
    print(f"🌍 PUBLIC URL (SHARE WITH TEAMMATES): {public_url}")
    print(f"📚 PUBLIC API DOCS: {public_url}/docs")
    print("="*80)
    
    print("\n📱 ENDPOINTS FOR YOUR TEAMMATES:")
    print(f"   POST {public_url}/api/v1/issues/report")
    print(f"   GET  {public_url}/api/v1/issues")
    print(f"   GET  {public_url}/api/v1/admin/dashboard")
    print(f"   GET  {public_url}/api/v1/admin/stats")
    
    print(f"\n🔧 QUICK TEST:")
    print(f"   curl {public_url}/api/v1/health")
    
    print("\n🎯 FEATURES AVAILABLE:")
    print("   ✅ Image Classification (Potholes, Garbage, Streetlights)")
    print("   ✅ Text Classification (Hindi/English complaints)")
    print("   ✅ Audio Classification (Voice complaints)")
    print("   ✅ Department Routing & Priority System")
    print("   ✅ Admin Dashboard with Analytics")
    
    print("\n💡 SHARE THESE URLs WITH YOUR TEAM:")
    print("="*80)
    print(f"Main API: {public_url}")
    print(f"Documentation: {public_url}/docs")
    print("="*80)
    
    # Copy to clipboard if possible
    try:
        import pyperclip
        pyperclip.copy(public_url)
        print("📋 Public URL copied to clipboard!")
    except:
        pass

def main():
    """Main function"""
    print("🚀 NGROK PUBLIC URL GENERATOR")
    print("="*40)
    
    # Check if FastAPI is running
    if not check_fastapi_running():
        return
    
    # Try to start ngrok tunnel directly first
    print("\n🌐 Attempting to create public tunnel...")
    public_url, process = start_ngrok_tunnel()
    
    if not public_url:
        # If failed, guide through setup
        if setup_ngrok_with_authtoken():
            public_url, process = start_ngrok_tunnel()
    
    if public_url:
        print_public_urls(public_url)
        
        print("\n⚠️  KEEP THIS TERMINAL OPEN TO MAINTAIN THE PUBLIC URL")
        print("⚠️  Press Ctrl+C to stop the tunnel")
        
        try:
            while True:
                time.sleep(60)  # Check every minute
                # Verify tunnel is still active
                try:
                    response = requests.get("http://localhost:4040/api/tunnels", timeout=2)
                    if response.status_code == 200:
                        tunnels = response.json()
                        if tunnels.get('tunnels'):
                            current_time = time.strftime('%H:%M:%S')
                            print(f"🔄 Tunnel active at {current_time}: {public_url}")
                        else:
                            print("⚠️  Tunnel disconnected!")
                            break
                    else:
                        print("⚠️  Cannot check tunnel status")
                except:
                    print("⚠️  ngrok may have stopped")
                    break
                    
        except KeyboardInterrupt:
            print("\n👋 Stopping tunnel...")
            if process:
                process.terminate()
            print("✅ Tunnel stopped")
    else:
        print("\n❌ Could not create public tunnel")
        print("💡 Alternative options:")
        print("   1. Use VS Code port forwarding")
        print("   2. Deploy to cloud service")
        print("   3. Use local network sharing")

if __name__ == "__main__":
    main()