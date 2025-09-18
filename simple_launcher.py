"""
Simple Civic Issue Reporter Launcher
Fixed localhost access + easy sharing
"""

import subprocess
import sys
import os
import time
import threading
import webbrowser
import socket

def get_network_ip():
    """Get the network IP address"""
    try:
        # Connect to a remote server to determine local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def kill_existing_processes():
    """Kill any existing processes on port"""
    try:
        # Kill python processes (might be too broad, but ensures clean start)
        subprocess.run(["taskkill", "/F", "/IM", "python.exe"], capture_output=True, stderr=subprocess.DEVNULL)
        time.sleep(2)
    except:
        pass

def open_browser(url, delay=5):
    """Open browser after a delay"""
    time.sleep(delay)
    try:
        webbrowser.open(url)
    except:
        pass

def main():
    print("🏛️ Civic Issue Reporting System")
    print("=" * 50)
    
    # Configuration
    port = 8501
    project_dir = r"d:\Desktop\civic_ai_projects"
    python_exe = r"D:/Desktop/civic_ai_projects/.venv/Scripts/python.exe"
    
    # Change to project directory
    os.chdir(project_dir)
    
    # Kill existing processes
    print("🧹 Cleaning up...")
    kill_existing_processes()
    
    # Get network IP
    network_ip = get_network_ip()
    
    # URLs
    local_url = f"http://localhost:{port}"
    network_url = f"http://{network_ip}:{port}"
    
    try:
        print("🚀 Starting server...")
        print("⏳ Loading AI models (this may take 30-60 seconds)...")
        
        # Start browser in background
        threading.Thread(target=open_browser, args=(local_url,), daemon=True).start()
        
        print("\n" + "=" * 50)
        print("✅ CIVIC ISSUE REPORTER LINKS:")
        print("=" * 50)
        print(f"🏠 Local:    {local_url}")
        print(f"🌐 Network:  {network_url}")
        print("   ↳ Share network link with others on same WiFi")
        print("=" * 50)
        print("📱 Browser will auto-open in 5 seconds...")
        print("⚠️  Keep this window open!")
        print("⚠️  Press Ctrl+C to stop")
        print("=" * 50)
        
        # Start Streamlit with proper configuration
        env = os.environ.copy()
        env['STREAMLIT_SERVER_HEADLESS'] = 'true'
        
        subprocess.run([
            python_exe, 
            "-m", "streamlit", "run", "civic_app.py", 
            "--server.port", str(port),
            "--server.address", "0.0.0.0",
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false",
            "--theme.backgroundColor", "#ffffff",
            "--theme.primaryColor", "#1f77b4"
        ], env=env)
        
    except KeyboardInterrupt:
        print("\n" + "=" * 50)
        print("✅ Server stopped successfully!")
        print("Thank you! 🙏")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nTry these solutions:")
        print("1. Run as Administrator")
        print("2. Check Windows Firewall settings")
        print("3. Install dependencies: pip install -r requirements.txt")

if __name__ == "__main__":
    main()