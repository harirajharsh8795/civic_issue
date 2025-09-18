#!/usr/bin/env python3
"""
Launch FastAPI server with automatic ngrok tunnel for public access
This script will start the FastAPI server and create a public tunnel using pyngrok
"""

import subprocess
import time
import threading
import requests
import json
import os
import sys
from pathlib import Path
from pyngrok import ngrok, conf
import signal

class PublicApiLauncher:
    def __init__(self):
        self.fastapi_process = None
        self.ngrok_tunnel = None
        self.public_url = None
        
    def setup_ngrok(self):
        """Setup ngrok configuration"""
        try:
            # Set ngrok path (pyngrok will download ngrok if not found)
            print("🔧 Setting up ngrok...")
            
            # Kill any existing ngrok processes
            ngrok.kill()
            
            print("✅ ngrok setup completed")
            return True
            
        except Exception as e:
            print(f"❌ ngrok setup failed: {e}")
            return False
    
    def start_fastapi_server(self):
        """Start the FastAPI server in background"""
        print("🚀 Starting FastAPI server...")
        
        # Get the conda environment python path
        conda_python = r"C:\Users\HP\anaconda3\envs\civic_env\python.exe"
        
        # Start FastAPI server
        self.fastapi_process = subprocess.Popen([
            conda_python, "-m", "uvicorn", "civic_api:app", 
            "--host", "127.0.0.1",  # Changed to localhost for ngrok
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
        """Start ngrok tunnel using pyngrok"""
        print("🌐 Creating ngrok tunnel...")
        
        try:
            # Create tunnel
            self.ngrok_tunnel = ngrok.connect(8000)
            self.public_url = self.ngrok_tunnel.public_url
            
            print("✅ ngrok tunnel created successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Failed to create ngrok tunnel: {e}")
            print("💡 Note: You might need to sign up at ngrok.com for a free account")
            return False
    
    def print_urls(self):
        """Print all important URLs"""
        print("\n" + "="*70)
        print("🎉 CIVIC ISSUE REPORTING API IS NOW PUBLIC!")
        print("="*70)
        print(f"🌍 PUBLIC URL (share with teammates): {self.public_url}")
        print(f"🏠 LOCAL URL: http://localhost:8000")
        print(f"📚 API DOCS (PUBLIC): {self.public_url}/docs")
        print(f"📚 API DOCS (LOCAL): http://localhost:8000/docs")
        print("="*70)
        print("\n📱 INTEGRATION ENDPOINTS FOR YOUR TEAM:")
        print(f"   POST {self.public_url}/api/v1/issues/report")
        print(f"   GET  {self.public_url}/api/v1/issues")
        print(f"   GET  {self.public_url}/api/v1/admin/dashboard")
        print(f"   GET  {self.public_url}/api/v1/admin/stats")
        print("\n🔧 QUICK TEST:")
        print(f"   curl {self.public_url}/api/v1/health")
        print("\n🎯 FEATURES:")
        print("   ✅ Image Classification (Potholes, Garbage, etc.)")
        print("   ✅ Text Classification (Hindi/English)")
        print("   ✅ Audio Classification (Voice complaints)")
        print("   ✅ Department Routing & Priority System")
        print("   ✅ Admin Dashboard with Analytics")
        print("\n💡 TIP: Open the docs URL in browser to test endpoints!")
        print("="*70)
    
    def cleanup(self):
        """Clean up processes"""
        print("\n🧹 Shutting down...")
        
        try:
            if self.ngrok_tunnel:
                ngrok.disconnect(self.ngrok_tunnel.public_url)
                print("✅ ngrok tunnel closed")
        except:
            pass
        
        try:
            if self.fastapi_process:
                self.fastapi_process.terminate()
                self.fastapi_process.wait(timeout=5)
                print("✅ FastAPI server stopped")
        except subprocess.TimeoutExpired:
            self.fastapi_process.kill()
            print("✅ FastAPI server force stopped")
        except:
            pass
        
        # Kill all ngrok processes
        try:
            ngrok.kill()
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
            print("🚀 CIVIC API PUBLIC LAUNCHER")
            print("="*40)
            
            # Setup ngrok
            if not self.setup_ngrok():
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
            print("\n⚠️  KEEP THIS TERMINAL OPEN TO MAINTAIN THE PUBLIC URL")
            print("⚠️  Press Ctrl+C to stop the server and tunnel")
            print("\n🔄 Server is running... (checking status every 30s)")
            
            # Keep the script alive and monitor
            counter = 0
            while True:
                time.sleep(30)
                counter += 1
                
                # Check if FastAPI is still running
                try:
                    response = requests.get("http://localhost:8000/api/v1/health", timeout=5)
                    status = "🟢 ONLINE" if response.status_code == 200 else "🟡 ISSUES"
                except:
                    status = "🔴 OFFLINE"
                
                print(f"🔄 Status check #{counter}: {status} | Public URL: {self.public_url}")
                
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
    
    launcher = PublicApiLauncher()
    launcher.run()

if __name__ == "__main__":
    main()