#!/usr/bin/env python3
"""
Launch FastAPI server with ngrok tunnel for public access
This script will start the FastAPI server and create a public tunnel using ngrok
"""

import subprocess
import time
import threading
import requests
import json
import os
import sys
from pathlib import Path

class NgrokLauncher:
    def __init__(self):
        self.fastapi_process = None
        self.ngrok_process = None
        self.public_url = None
        
    def check_ngrok_installed(self):
        """Check if ngrok is installed"""
        try:
            result = subprocess.run(['ngrok', 'version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ ngrok is installed")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        print("❌ ngrok is not installed or not in PATH")
        print("📥 Please install ngrok:")
        print("   1. Download from: https://ngrok.com/download")
        print("   2. Extract and add to PATH")
        print("   3. Sign up at ngrok.com and run: ngrok authtoken YOUR_TOKEN")
        return False
    
    def start_fastapi_server(self):
        """Start the FastAPI server in background"""
        print("🚀 Starting FastAPI server...")
        
        # Get the conda environment python path
        conda_python = r"C:\Users\HP\anaconda3\envs\civic_env\python.exe"
        
        # Start FastAPI server
        self.fastapi_process = subprocess.Popen([
            conda_python, "-m", "uvicorn", "civic_api:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ], cwd=Path.cwd())
        
        # Wait for server to start
        print("⏳ Waiting for FastAPI server to start...")
        for i in range(30):  # Wait up to 30 seconds
            try:
                response = requests.get("http://localhost:8000", timeout=2)
                if response.status_code == 200:
                    print("✅ FastAPI server is running on http://localhost:8000")
                    return True
            except requests.exceptions.RequestException:
                time.sleep(1)
                if i % 5 == 0:
                    print(f"⏳ Still waiting... ({i+1}s)")
        
        print("❌ FastAPI server failed to start")
        return False
    
    def start_ngrok_tunnel(self):
        """Start ngrok tunnel"""
        print("🌐 Starting ngrok tunnel...")
        
        # Start ngrok tunnel
        self.ngrok_process = subprocess.Popen([
            'ngrok', 'http', '8000'
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Wait for ngrok to start
        time.sleep(3)
        
        # Get the public URL from ngrok API
        try:
            response = requests.get("http://localhost:4040/api/tunnels", timeout=10)
            if response.status_code == 200:
                tunnels = response.json()
                if tunnels['tunnels']:
                    self.public_url = tunnels['tunnels'][0]['public_url']
                    print("✅ ngrok tunnel created successfully!")
                    return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Failed to get ngrok tunnel info: {e}")
        
        return False
    
    def print_urls(self):
        """Print all important URLs"""
        print("\n" + "="*60)
        print("🎉 CIVIC ISSUE REPORTING API IS LIVE!")
        print("="*60)
        print(f"🌍 PUBLIC URL (share with teammates): {self.public_url}")
        print(f"🏠 LOCAL URL: http://localhost:8000")
        print(f"📚 API DOCS (PUBLIC): {self.public_url}/docs")
        print(f"📚 API DOCS (LOCAL): http://localhost:8000/docs")
        print("="*60)
        print("\n📱 INTEGRATION ENDPOINTS FOR YOUR TEAM:")
        print(f"   POST {self.public_url}/api/v1/issues/report")
        print(f"   GET  {self.public_url}/api/v1/issues")
        print(f"   GET  {self.public_url}/api/v1/admin/dashboard")
        print(f"   GET  {self.public_url}/api/v1/admin/stats")
        print("\n🔧 TESTING:")
        print(f"   curl {self.public_url}/api/v1/health")
        print("\n💡 TIP: Open the docs URL in browser to test endpoints interactively!")
        print("="*60)
    
    def cleanup(self):
        """Clean up processes"""
        print("\n🧹 Shutting down...")
        
        if self.ngrok_process:
            self.ngrok_process.terminate()
            print("✅ ngrok tunnel closed")
        
        if self.fastapi_process:
            self.fastapi_process.terminate()
            print("✅ FastAPI server stopped")
    
    def run(self):
        """Main execution function"""
        try:
            print("🚀 CIVIC API NGROK LAUNCHER")
            print("="*40)
            
            # Check if ngrok is installed
            if not self.check_ngrok_installed():
                return
            
            # Start FastAPI server
            if not self.start_fastapi_server():
                return
            
            # Start ngrok tunnel
            if not self.start_ngrok_tunnel():
                self.cleanup()
                return
            
            # Print URLs
            self.print_urls()
            
            # Keep running
            print("\n⚠️  KEEP THIS TERMINAL OPEN TO MAINTAIN THE TUNNEL")
            print("⚠️  Press Ctrl+C to stop the server and tunnel")
            
            while True:
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\n👋 Received shutdown signal...")
            self.cleanup()
        except Exception as e:
            print(f"\n❌ Error: {e}")
            self.cleanup()

def main():
    """Entry point"""
    # Change to the correct directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    launcher = NgrokLauncher()
    launcher.run()

if __name__ == "__main__":
    main()