#!/usr/bin/env python3
"""
Simple FastAPI launcher without external tunneling
This script starts the FastAPI server and provides instructions for different ways to access it publicly
"""

import subprocess
import time
import requests
import os
import sys
import socket
from pathlib import Path
import signal

class SimpleApiLauncher:
    def __init__(self):
        self.fastapi_process = None
        
    def get_local_ip(self):
        """Get local IP address"""
        try:
            # Connect to a remote address to get local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except:
            return "localhost"
    
    def start_fastapi_server(self):
        """Start the FastAPI server"""
        print("🚀 Starting FastAPI server...")
        
        # Get the conda environment python path
        conda_python = r"C:\Users\HP\anaconda3\envs\civic_env\python.exe"
        
        # Start FastAPI server on all interfaces
        self.fastapi_process = subprocess.Popen([
            conda_python, "-m", "uvicorn", "civic_api:app", 
            "--host", "0.0.0.0",  # Listen on all interfaces
            "--port", "8000",
            "--reload"
        ], cwd=Path.cwd())
        
        # Wait for server to start
        print("⏳ Waiting for FastAPI server to start...")
        for i in range(30):  # Wait up to 30 seconds
            try:
                response = requests.get("http://localhost:8000", timeout=2)
                if response.status_code == 200:
                    print("✅ FastAPI server is running!")
                    return True
            except requests.exceptions.RequestException:
                time.sleep(1)
                if i % 5 == 0:
                    print(f"⏳ Still waiting... ({i+1}s)")
        
        print("❌ FastAPI server failed to start")
        return False
    
    def print_access_info(self):
        """Print access information and alternatives"""
        local_ip = self.get_local_ip()
        
        print("\n" + "="*80)
        print("🎉 CIVIC ISSUE REPORTING API IS RUNNING!")
        print("="*80)
        print(f"🏠 LOCAL ACCESS: http://localhost:8000")
        print(f"📱 NETWORK ACCESS: http://{local_ip}:8000")
        print(f"📚 API DOCUMENTATION: http://localhost:8000/docs")
        print("="*80)
        
        print("\n📱 KEY ENDPOINTS FOR YOUR TEAMMATES:")
        print(f"   POST http://{local_ip}:8000/api/v1/issues/report")
        print(f"   GET  http://{local_ip}:8000/api/v1/issues")
        print(f"   GET  http://{local_ip}:8000/api/v1/admin/dashboard")
        print(f"   GET  http://{local_ip}:8000/api/v1/admin/stats")
        
        print("\n🎯 FEATURES AVAILABLE:")
        print("   ✅ Image Classification (Potholes, Garbage, Streetlights, etc.)")
        print("   ✅ Text Classification (Hindi/English complaints)")
        print("   ✅ Audio Classification (Voice complaints)")
        print("   ✅ Department Routing & Priority System")
        print("   ✅ Admin Dashboard with Analytics")
        
        print("\n🔧 QUICK TEST:")
        print(f"   curl http://{local_ip}:8000/api/v1/health")
        
        print("\n🌐 FOR PUBLIC ACCESS (Choose one option):")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("📋 OPTION 1: ngrok (Recommended)")
        print("   1. Sign up free at: https://dashboard.ngrok.com/signup")
        print("   2. Get your authtoken from: https://dashboard.ngrok.com/get-started/your-authtoken")
        print("   3. Install: pip install pyngrok")
        print("   4. Set token: ngrok authtoken YOUR_TOKEN")
        print("   5. Run: ngrok http 8000")
        print()
        print("📋 OPTION 2: VS Code Port Forwarding")
        print("   1. Open VS Code Terminal")
        print("   2. Go to PORTS tab (next to TERMINAL)")
        print("   3. Click 'Forward a Port' → Enter 8000")
        print("   4. Set visibility to 'Public' to share with teammates")
        print()
        print("📋 OPTION 3: Local Network (Same WiFi)")
        print(f"   Share this URL with teammates on same network: http://{local_ip}:8000")
        print("   Make sure Windows Firewall allows port 8000")
        print()
        print("📋 OPTION 4: Cloud Deployment")
        print("   Deploy to: Heroku, Railway, Render, or DigitalOcean")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        
        print(f"\n💡 TIP: Open http://localhost:8000/docs to test the API interactively!")
        print("="*80)
    
    def cleanup(self):
        """Clean up processes"""
        print("\n🧹 Shutting down...")
        
        try:
            if self.fastapi_process:
                self.fastapi_process.terminate()
                self.fastapi_process.wait(timeout=5)
                print("✅ FastAPI server stopped")
        except subprocess.TimeoutExpired:
            if self.fastapi_process:
                self.fastapi_process.kill()
                print("✅ FastAPI server force stopped")
        except:
            pass
    
    def signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        print("\n👋 Received shutdown signal...")
        self.cleanup()
        sys.exit(0)
    
    def run(self):
        """Main execution function"""
        # Setup signal handler
        signal.signal(signal.SIGINT, self.signal_handler)
        
        try:
            print("🚀 CIVIC API LAUNCHER")
            print("="*30)
            
            # Start FastAPI server
            if not self.start_fastapi_server():
                return
            
            # Print access info
            self.print_access_info()
            
            # Keep running
            print("\n⚠️  KEEP THIS TERMINAL OPEN TO KEEP THE SERVER RUNNING")
            print("⚠️  Press Ctrl+C to stop the server")
            print("\n🔄 Server status checks:")
            
            # Keep the script alive and monitor
            counter = 0
            while True:
                time.sleep(60)  # Check every minute
                counter += 1
                
                # Check if FastAPI is still running
                try:
                    response = requests.get("http://localhost:8000/api/v1/health", timeout=5)
                    status = "🟢 ONLINE" if response.status_code == 200 else "🟡 ISSUES"
                except:
                    status = "🔴 OFFLINE"
                
                print(f"🔄 Status check #{counter}: {status} | Time: {time.strftime('%H:%M:%S')}")
                
        except KeyboardInterrupt:
            print("\n👋 Keyboard interrupt received...")
            self.cleanup()
        except Exception as e:
            print(f"\n❌ Error: {e}")
            self.cleanup()

def main():
    """Entry point"""
    # Change to the correct directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    launcher = SimpleApiLauncher()
    launcher.run()

if __name__ == "__main__":
    main()