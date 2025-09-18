#!/usr/bin/env python3
"""
Streamlit Deployment Helper Script
Prepares the project for Streamlit Community Cloud deployment
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Run a shell command with error handling"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}: {e}")
        print(f"Error output: {e.stderr}")
        return None

def check_file_exists(file_path, description):
    """Check if required file exists"""
    if os.path.exists(file_path):
        print(f"✅ {description} found: {file_path}")
        return True
    else:
        print(f"❌ {description} missing: {file_path}")
        return False

def main():
    """Main deployment preparation function"""
    print("🚀 Preparing Civic AI project for Streamlit deployment...")
    print("=" * 60)
    
    # Check current directory
    current_dir = Path.cwd()
    print(f"📁 Current directory: {current_dir}")
    
    # Check required files
    required_files = [
        ("app.py", "Main Streamlit app"),
        ("requirements_streamlit.txt", "Streamlit requirements"),
        ("README_STREAMLIT.md", "Streamlit README"),
        ("models/text_classifier.pkl", "Text classification model"),
        ("models/tfidf_vectorizer.pkl", "TF-IDF vectorizer"),
        ("notebooks/best_image_classifier.h5", "Image classification model")
    ]
    
    missing_files = []
    for file_path, description in required_files:
        if not check_file_exists(file_path, description):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nPlease ensure all required files are present before deployment.")
        return False
    
    # Check .streamlit configuration
    streamlit_config_dir = Path(".streamlit")
    if streamlit_config_dir.exists():
        print(f"✅ Streamlit config directory found")
        config_file = streamlit_config_dir / "config.toml"
        if config_file.exists():
            print(f"✅ Streamlit config file found")
        else:
            print(f"⚠️ Creating default config.toml...")
            with open(config_file, 'w') as f:
                f.write("""[theme]
primaryColor = "#4CAF50"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"

[server]
headless = true
enableCORS = false
enableXsrfProtection = false
""")
    else:
        print(f"⚠️ Creating .streamlit directory and config...")
        streamlit_config_dir.mkdir()
        with open(streamlit_config_dir / "config.toml", 'w') as f:
            f.write("""[theme]
primaryColor = "#4CAF50"
backgroundColor = "#FFFFFF" 
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"

[server]
headless = true
enableCORS = false
enableXsrfProtection = false
""")
    
    # Git repository check
    if os.path.exists('.git'):
        print("✅ Git repository found")
        
        # Check git status
        git_status = run_command("git status --porcelain", "Checking git status")
        if git_status and git_status.strip():
            print("📝 Uncommitted changes detected:")
            print(git_status)
            
            # Ask if user wants to commit changes
            response = input("\n📤 Do you want to commit and push changes? (y/N): ").lower().strip()
            if response in ['y', 'yes']:
                run_command("git add .", "Adding files to git")
                commit_msg = input("📝 Enter commit message (or press Enter for default): ").strip()
                if not commit_msg:
                    commit_msg = "Prepare for Streamlit deployment"
                
                run_command(f'git commit -m "{commit_msg}"', "Committing changes")
                run_command("git push", "Pushing to remote repository")
        else:
            print("✅ No uncommitted changes")
    else:
        print("⚠️ Not a git repository. Initialize git repository for Streamlit deployment:")
        print("   git init")
        print("   git add .")
        print("   git commit -m 'Initial commit'")
        print("   git remote add origin <your-repo-url>")
        print("   git push -u origin main")
    
    # Check model file sizes
    print("\n📊 Checking model file sizes...")
    large_files = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith(('.pkl', '.joblib', '.h5')):
                file_path = os.path.join(root, file)
                size_mb = os.path.getsize(file_path) / (1024 * 1024)
                print(f"   {file_path}: {size_mb:.2f} MB")
                if size_mb > 100:  # Streamlit has file size limits
                    large_files.append((file_path, size_mb))
    
    if large_files:
        print("\n⚠️ Large model files detected (>100MB):")
        for file_path, size_mb in large_files:
            print(f"   {file_path}: {size_mb:.2f} MB")
        print("Consider using Git LFS for large files or hosting models externally.")
    
    # Generate deployment instructions
    print("\n🎯 Deployment Instructions:")
    print("=" * 40)
    print("1. Ensure your GitHub repository is public or you have Streamlit Cloud access")
    print("2. Go to https://share.streamlit.io")
    print("3. Connect your GitHub account")
    print("4. Deploy from your repository:")
    print(f"   Repository: <your-username>/civic_issue")
    print(f"   Branch: main")
    print(f"   Main file path: app.py")
    print("5. Advanced settings (if needed):")
    print("   - Python version: 3.9+")
    print("   - Add secrets if using external APIs")
    
    print("\n🔗 Your Streamlit app will be available at:")
    print("https://<app-name>-<random-string>.streamlit.app")
    
    # Test local deployment
    print("\n🧪 Would you like to test the app locally? (Ctrl+C to stop)")
    response = input("Run 'streamlit run app.py'? (y/N): ").lower().strip()
    if response in ['y', 'yes']:
        print("🚀 Starting local Streamlit server...")
        try:
            os.system("streamlit run app.py")
        except KeyboardInterrupt:
            print("\n✅ Local test completed")
    
    print("\n✅ Deployment preparation completed!")
    print("📋 Next steps:")
    print("   1. Push all changes to GitHub")
    print("   2. Deploy on Streamlit Community Cloud")
    print("   3. Share your public URL with teammates")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)