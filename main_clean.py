#!/usr/bin/env python3
"""
Main entry point for Civic Issue Reporting API
This file imports and runs the FastAPI application from civic_api.py
"""

import uvicorn
from civic_api import app

def main():
    """Main function to run the FastAPI application"""
    print("🚀 Starting Civic Issue Reporting API...")
    print("📚 Swagger UI will be available at: http://localhost:8000/docs")
    print("📖 ReDoc will be available at: http://localhost:8000/redoc")
    print("🔧 Health check at: http://localhost:8000/api/v1/health")
    
    uvicorn.run(
        "civic_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        access_log=True,
        reload_dirs=["./"],
        reload_excludes=["*.pyc", "__pycache__", "*.log"]
    )

if __name__ == "__main__":
    main()