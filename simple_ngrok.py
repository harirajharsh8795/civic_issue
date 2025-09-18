#!/usr/bin/env python3
"""
Simple ngrok tunnel creator for existing FastAPI server
Run this while your FastAPI server is running on port 8000
"""

import subprocess
import time
import requests
import sys
import os

def check_server():
    """Check if server is running on port 8000"""
    try:
        response = requests.get("http://localhost:8000", timeout=3)
        print("✅ FastAPI server detected on port 8000")
        return True
    except:
        print("❌ No server found on port 8000")
        print("💡 Start your server first: uvicorn civic_api:app --host 0.0.0.0 --port 8000")
        return False

def create_tunnel():
    """Create ngrok tunnel"""
    print("🌐 Creating ngrok tunnel...")
    
    try:
        # Start ngrok
        process = subprocess.Popen(
            ['ngrok', 'http', '8000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait and get tunnel info
        time.sleep(5)
        
        try:
            response = requests.get("http://localhost:4040/api/tunnels", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get('tunnels'):
                    url = data['tunnels'][0]['public_url']
                    print_success(url)
                    return process
                else:
                    print("❌ No tunnels found")
            else:
                print("❌ Cannot get tunnel info")
        except Exception as e:
            print(f"❌ Error getting tunnel: {e}")
            
        return None
        
    except FileNotFoundError:
        print("❌ ngrok not found!")
        print("📥 Download: https://ngrok.com/download")
        print("🔑 Sign up: https://dashboard.ngrok.com/signup")
        return None

def print_success(url):
    """Print success message with URL"""
    print("\n" + "="*70)
    print("🎉 PUBLIC URL CREATED!")
    print("="*70)
    print(f"🌍 PUBLIC URL: {url}")
    print(f"📚 API DOCS: {url}/docs")
    print("="*70)
    print("\n📱 SHARE THESE WITH YOUR TEAMMATES:")
    print(f"   API Endpoint: {url}/api/v1/issues/report")
    print(f"   Documentation: {url}/docs")
    print("\n🔧 TEST:")
    print(f"   curl {url}/api/v1/health")
    print("="*70)

def main():
    """Main function"""
    print("🚀 NGROK TUNNEL CREATOR")
    print("="*30)
    
    # Check if server is running
    if not check_server():
        return
    
    # Create tunnel
    process = create_tunnel()
    
    if process:
        try:
            print("\n⚠️  KEEP THIS WINDOW OPEN")
            print("⚠️  Press Ctrl+C to stop tunnel")
            process.wait()
        except KeyboardInterrupt:
            print("\n👋 Stopping tunnel...")
            process.terminate()

if __name__ == "__main__":
    main()