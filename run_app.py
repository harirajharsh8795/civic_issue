"""
Civic Issue Reporting System - App Launcher
Run this script to start the Streamlit web application
"""

import subprocess
import sys
import os
import time

def main():
    print("🏛️ Civic Issue Reporting System")
    print("=" * 50)
    print("� Starting the web application...")
    print("📍 Open your browser and go to: http://localhost:8501")
    print("⚠️  Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Change to the project directory
    project_dir = r"d:\Desktop\civic_ai_projects"
    os.chdir(project_dir)
    
    # Python executable path
    python_exe = r"D:/Desktop/civic_ai_projects/.venv/Scripts/python.exe"
    
    # Run the Streamlit app
    try:
        print("⏳ Loading AI models and starting server...")
        time.sleep(1)
        
        subprocess.run([
            python_exe, 
            "-m", "streamlit", "run", "civic_app.py", 
            "--server.port", "8501"
        ])
        
    except KeyboardInterrupt:
        print("\n" + "=" * 50)
        print("✅ Server stopped successfully!")
        print("Thank you for using Civic Issue Reporting System! 🙏")
        
    except FileNotFoundError:
        print("❌ Error: Python virtual environment not found!")
        print("Please ensure the virtual environment is set up correctly.")
        
    except Exception as e:
        print(f"❌ Error running the app: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check if all dependencies are installed: pip install -r requirements.txt")
        print("2. Ensure AI models are trained and saved in correct directories")
        print("3. Verify Python virtual environment is activated")

def check_requirements():
    """Check if required files exist"""
    required_files = [
        "civic_app.py",
        "models/text_classifier.pkl",
        "models/tfidf_vectorizer.pkl",
        "notebooks/best_image_classifier.h5"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("⚠️  Warning: Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nPlease ensure all AI models are trained before running the app.")
        return False
    
    return True

if __name__ == "__main__":
    if check_requirements():
        main()
    else:
        print("\n❌ Cannot start app due to missing files.")
        input("Press Enter to exit...")