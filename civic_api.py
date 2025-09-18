"""
Civic Issue Reporting API Backend
FastAPI backend for mobile app and admin website integration

Features:
- Image classification (potholes, streetlights, garbage, manholes)
- Text classification with TF-IDF vectorization
- Audio classification with MFCC feature extraction
- Admin dashboard with analytics
- Issue tracking and status management
- Department routing and priority assignment
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import uuid
import io
import numpy as np
from PIL import Image
import joblib  # Use joblib instead of pickle
import librosa
import tensorflow as tf
import tempfile
import os
import json
from pathlib import Path

# ============================================================================
# MODELS AND DATA STRUCTURES
# ============================================================================

class IssueCreate(BaseModel):
    description: Optional[str] = None
    location: str
    user_phone: str
    coordinates: Optional[Dict[str, float]] = None  # {"lat": 12.34, "lng": 56.78}

class IssueUpdate(BaseModel):
    status: str  # "pending", "in_progress", "completed", "rejected"
    admin_notes: Optional[str] = None
    estimated_completion: Optional[str] = None

class IssueResponse(BaseModel):
    issue_id: str
    category: str
    confidence: float
    department: str
    priority: str
    status: str
    estimated_time: str
    contact_email: str
    created_at: str
    updated_at: str

class DashboardStats(BaseModel):
    total_issues: int
    pending_issues: int
    completed_issues: int
    department_stats: Dict[str, int]
    category_stats: Dict[str, int]
    avg_resolution_time: float
    issues_by_priority: Dict[str, int]

# ============================================================================
# FASTAPI APP SETUP
# ============================================================================

app = FastAPI(
    title="🏛️ Civic Issue Reporting API",
    description="""
    **Backend API for civic issue reporting system with ML classification**
    
    ## Features
    * 🖼️ **Image Classification** - Detect potholes, streetlights, garbage, manholes
    * 📝 **Text Classification** - Process Hindi/English complaints with TF-IDF
    * 🎵 **Audio Classification** - Analyze voice complaints with MFCC features  
    * 📊 **Admin Dashboard** - Real-time analytics and reporting
    * 📱 **Mobile App Integration** - RESTful API for mobile applications
    * 🌐 **Web Portal Integration** - Full CRUD operations for admin portal
    
    ## Quick Start
    1. **Report Issue**: `POST /api/v1/issues/report`
    2. **View Issues**: `GET /api/v1/issues`
    3. **Admin Dashboard**: `GET /api/v1/admin/dashboard`
    4. **Health Check**: `GET /api/v1/health`
    """,
    version="2.0.0",
    contact={
        "name": "Civic Development Team",
        "email": "civic-api@city.gov.in",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Enable CORS for mobile app and web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure with your mobile app and website URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# DEPARTMENT CONFIGURATION
# ============================================================================

DEPARTMENT_MAPPING = {
    'pothole': {
        'department': 'Public Works Department',
        'priority': 'High',
        'estimated_time': '2-3 days',
        'contact': 'pwd@city.gov.in',
        'icon': '🛣️'
    },
    'garbage': {
        'department': 'Sanitation Department',
        'priority': 'Medium',
        'estimated_time': '1-2 days',
        'contact': 'sanitation@city.gov.in',
        'icon': '🗑️'
    },
    'streetlight': {
        'department': 'Electrical Department',
        'priority': 'Medium',
        'estimated_time': '1-2 days',
        'contact': 'electrical@city.gov.in',
        'icon': '💡'
    },
    'open_manhole': {
        'department': 'Public Safety & Works Department',
        'priority': 'Critical',
        'estimated_time': '4-6 hours',
        'contact': 'emergency@city.gov.in',
        'icon': '⚠️'
    },
    'road_normal': {
        'department': 'Public Works Department',
        'priority': 'Low',
        'estimated_time': '1 week',
        'contact': 'pwd@city.gov.in',
        'icon': '🛤️'
    },
    'no_issue': {
        'department': 'No Action Required',
        'priority': 'None',
        'estimated_time': 'N/A',
        'contact': 'info@city.gov.in',
        'icon': '✅'
    }
}

# ============================================================================
# MODEL LOADING
# ============================================================================

def load_models():
    """Load all ML models at startup"""
    models = {}
    
    try:
        # Load image classification model
        models['image_model'] = tf.keras.models.load_model("notebooks/best_image_classifier.h5")
        print("✅ Image model loaded successfully")
        
        # Load text classification models
        models['text_model'] = joblib.load("models/text_classifier.pkl")
        models['tfidf_vectorizer'] = joblib.load("models/tfidf_vectorizer.pkl")
        print("✅ Text models loaded successfully")
        
        # Load audio classification models
        models['audio_label_encoder'] = joblib.load("models/audio_label_encoder.joblib")
        models['audio_model'] = joblib.load("models/audio_civic_classifier_traditional.joblib")
        models['audio_metadata'] = joblib.load("models/audio_model_metadata.joblib")
        print("✅ Audio models loaded successfully")
        
    except Exception as e:
        print(f"❌ Error loading models: {e}")
        models = None
    
    return models

# Global models object
ML_MODELS = load_models()

# In-memory storage (replace with database in production)
ISSUES_DB = {}
ADMIN_USERS = {"admin@city.gov.in": "admin123"}  # Replace with proper authentication

# ============================================================================
# ML PREDICTION FUNCTIONS
# ============================================================================

def predict_image_category(image_bytes: bytes) -> tuple:
    """Predict civic issue category from image"""
    try:
        if ML_MODELS is None:
            return "error", 0.0, "Models not loaded"
        
        # Load and preprocess image
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image = image.resize((224, 224))
        image_array = np.array(image) / 255.0
        image_array = np.expand_dims(image_array, axis=0)
        
        # Predict
        predictions = ML_MODELS['image_model'].predict(image_array)
        predicted_class_idx = np.argmax(predictions[0])
        confidence = float(np.max(predictions[0]))
        
        # Class names (must match your training data)
        class_names = ['garbage', 'open_manhole', 'potholes', 'road_normal', 'streetlight bad', 'streetlight good']
        
        # Advanced "Not Related" detection
        if confidence < 0.45 or np.std(predictions[0]) < 0.1:
            return "not_related", confidence, "Low confidence or unclear image"
        
        predicted_category = class_names[predicted_class_idx] if predicted_class_idx < len(class_names) else "unknown"
        
        # Map to standardized categories
        category_mapping = {
            'potholes': 'pothole',
            'streetlight bad': 'streetlight',
            'streetlight good': 'no_issue',
            'road_normal': 'no_issue',
            'garbage': 'garbage',
            'open_manhole': 'open_manhole'
        }
        
        final_category = category_mapping.get(predicted_category, predicted_category)
        return final_category, confidence, None
        
    except Exception as e:
        return "error", 0.0, str(e)

def predict_text_category(text: str) -> tuple:
    """Predict civic issue category from text"""
    try:
        if ML_MODELS is None or not text.strip():
            return "error", 0.0, "Models not loaded or empty text"
        
        # Clean and vectorize text
        text_vectorized = ML_MODELS['tfidf_vectorizer'].transform([text.lower().strip()])
        prediction = ML_MODELS['text_model'].predict(text_vectorized)[0]
        
        # Get confidence
        if hasattr(ML_MODELS['text_model'], 'predict_proba'):
            probabilities = ML_MODELS['text_model'].predict_proba(text_vectorized)
            confidence = float(np.max(probabilities))
        else:
            confidence = 0.85
        
        return prediction, confidence, None
        
    except Exception as e:
        return "error", 0.0, str(e)

def predict_audio_category(audio_bytes: bytes) -> tuple:
    """Predict civic issue category from audio"""
    try:
        if ML_MODELS is None:
            return "error", 0.0, "Models not loaded"
        
        # Save temporary audio file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
            tmp_file.write(audio_bytes)
            audio_path = tmp_file.name
        
        try:
            # Load and process audio
            y, sr = librosa.load(audio_path, sr=16000)
            
            # Pad or trim to 3 seconds
            fixed_length = sr * 3
            if len(y) > fixed_length:
                y = y[:fixed_length]
            else:
                y = np.pad(y, (0, fixed_length - len(y)), mode='constant')
            
            # Extract features
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            mfcc_mean = np.mean(mfcc, axis=1)
            mfcc_std = np.std(mfcc, axis=1)
            
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)
            spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)
            zero_crossing_rate = librosa.feature.zero_crossing_rate(y)
            
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            if isinstance(tempo, np.ndarray):
                tempo = float(tempo[0]) if len(tempo) > 0 else 120.0
            else:
                tempo = float(tempo) if tempo else 120.0
            
            # Combine features
            features = np.concatenate([
                mfcc_mean.flatten(),
                mfcc_std.flatten(),
                [float(np.mean(spectral_centroids))],
                [float(np.mean(spectral_rolloff))],
                [float(np.mean(zero_crossing_rate))],
                [tempo]
            ]).reshape(1, -1)
            
            # Predict
            predicted_class = ML_MODELS['audio_model'].predict(features)[0]
            probabilities = ML_MODELS['audio_model'].predict_proba(features)[0]
            confidence = float(probabilities[predicted_class])
            
            # Convert to category name
            predicted_category = ML_MODELS['audio_label_encoder'].inverse_transform([predicted_class])[0]
            
            return predicted_category, confidence, None
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(audio_path)
            except:
                pass
                
    except Exception as e:
        return "error", 0.0, str(e)

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/", tags=["Root"])
async def root():
    """Welcome endpoint with API information"""
    return {
        "message": "🏛️ Civic Issue Reporting API",
        "status": "active",
        "version": "2.0.0",
        "models_loaded": ML_MODELS is not None,
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc",
            "openapi_schema": "/openapi.json"
        },
        "endpoints": {
            "health": "/api/v1/health",
            "report_issue": "/api/v1/issues/report",
            "list_issues": "/api/v1/issues",
            "admin_dashboard": "/api/v1/admin/dashboard"
        },
        "features": [
            "Image Classification (CNN)",
            "Text Classification (TF-IDF)",
            "Audio Classification (MFCC)",
            "Department Routing",
            "Admin Analytics"
        ]
    }

@app.get("/api/v1/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring and deployment"""
    models_status = {
        "image_model": ML_MODELS and 'image_model' in ML_MODELS and ML_MODELS['image_model'] is not None,
        "text_model": ML_MODELS and 'text_model' in ML_MODELS and ML_MODELS['text_model'] is not None,
        "audio_model": ML_MODELS and 'audio_model' in ML_MODELS and ML_MODELS['audio_model'] is not None
    }
    
    all_models_loaded = all(models_status.values())
    
    return {
        "status": "healthy" if all_models_loaded else "degraded",
        "timestamp": datetime.now().isoformat(),
        "models": models_status,
        "all_models_loaded": all_models_loaded,
        "api_version": "2.0.0",
        "uptime": "running",
        "database": "in_memory_active",
        "endpoints_count": len([rule for rule in app.routes])
    }

@app.post("/api/v1/issues/report", response_model=IssueResponse, tags=["Issues"])
async def report_issue(
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None),
    description: Optional[str] = Form(None),
    location: str = Form(...),
    user_phone: str = Form(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None)
):
    """
    Report a new civic issue with multimodal analysis
    
    Mobile app integration endpoint:
    - Upload image, audio, or both
    - Include text description
    - Provide location and user details
    - Returns classification results and ticket ID
    """
    
    issue_id = str(uuid.uuid4())
    predictions = []
    confidences = []
    errors = []
    
    # Process image if provided
    if image:
        image_bytes = await image.read()
        category, confidence, error = predict_image_category(image_bytes)
        if error is None:
            predictions.append(("image", category, confidence))
            confidences.append(confidence)
        else:
            errors.append(f"Image: {error}")
    
    # Process audio if provided
    if audio:
        audio_bytes = await audio.read()
        category, confidence, error = predict_audio_category(audio_bytes)
        if error is None:
            predictions.append(("audio", category, confidence))
            confidences.append(confidence)
        else:
            errors.append(f"Audio: {error}")
    
    # Process text if provided
    if description:
        category, confidence, error = predict_text_category(description)
        if error is None:
            predictions.append(("text", category, confidence))
            confidences.append(confidence)
        else:
            errors.append(f"Text: {error}")
    
    if not predictions:
        raise HTTPException(
            status_code=400,
            detail=f"No valid predictions could be made. Errors: {'; '.join(errors)}"
        )
    
    # Intelligent multimodal decision making
    if len(predictions) == 1:
        final_category = predictions[0][1]
        final_confidence = predictions[0][2]
    else:
        # Priority: Image > Audio > Text for civic issues
        # Special handling for 'no_issue' from image
        image_preds = [p for p in predictions if p[0] == "image"]
        if image_preds and image_preds[0][1] == "no_issue":
            final_category = "no_issue"
            final_confidence = image_preds[0][2]
        else:
            # Use highest confidence prediction
            best_pred = max(predictions, key=lambda x: x[2])
            final_category = best_pred[1]
            final_confidence = best_pred[2]
    
    # Get department info
    dept_info = DEPARTMENT_MAPPING.get(final_category, DEPARTMENT_MAPPING['pothole'])
    
    # Create issue record
    now = datetime.utcnow()
    issue_record = {
        "issue_id": issue_id,
        "category": final_category,
        "confidence": final_confidence,
        "department": dept_info['department'],
        "priority": dept_info['priority'],
        "status": "pending",
        "estimated_time": dept_info['estimated_time'],
        "contact_email": dept_info['contact'],
        "description": description,
        "location": location,
        "user_phone": user_phone,
        "coordinates": {"lat": latitude, "lng": longitude} if latitude and longitude else None,
        "predictions": predictions,
        "errors": errors,
        "created_at": now.isoformat(),
        "updated_at": now.isoformat()
    }
    
    # Store in database
    ISSUES_DB[issue_id] = issue_record
    
    return IssueResponse(**issue_record)

@app.get("/api/v1/issues/{issue_id}", tags=["Issues"])
async def get_issue(issue_id: str):
    """Get issue details by ID (for mobile app status checking)"""
    if issue_id not in ISSUES_DB:
        raise HTTPException(status_code=404, detail="Issue not found")
    
    return ISSUES_DB[issue_id]

@app.get("/api/v1/issues", tags=["Issues"])
async def list_issues(
    status: Optional[str] = None,
    department: Optional[str] = None,
    priority: Optional[str] = None,
    limit: int = 50
):
    """List issues with optional filters (for admin website)"""
    issues = list(ISSUES_DB.values())
    
    # Apply filters
    if status:
        issues = [i for i in issues if i["status"] == status]
    if department:
        issues = [i for i in issues if i["department"] == department]
    if priority:
        issues = [i for i in issues if i["priority"] == priority]
    
    # Sort by creation date (newest first)
    issues.sort(key=lambda x: x["created_at"], reverse=True)
    
    return issues[:limit]

@app.put("/api/v1/admin/issues/{issue_id}", tags=["Admin"])
async def update_issue_status(issue_id: str, update: IssueUpdate):
    """Update issue status (for admin website)"""
    if issue_id not in ISSUES_DB:
        raise HTTPException(status_code=404, detail="Issue not found")
    
    issue = ISSUES_DB[issue_id]
    issue["status"] = update.status
    if update.admin_notes:
        issue["admin_notes"] = update.admin_notes
    if update.estimated_completion:
        issue["estimated_completion"] = update.estimated_completion
    issue["updated_at"] = datetime.utcnow().isoformat()
    
    return {"message": "Issue updated successfully", "issue": issue}

@app.get("/api/v1/admin/dashboard", response_model=DashboardStats, tags=["Admin"])
async def get_dashboard_stats():
    """Get dashboard statistics (for admin website analytics)"""
    issues = list(ISSUES_DB.values())
    
    if not issues:
        return DashboardStats(
            total_issues=0,
            pending_issues=0,
            completed_issues=0,
            department_stats={},
            category_stats={},
            avg_resolution_time=0.0,
            issues_by_priority={}
        )
    
    # Calculate statistics
    total_issues = len(issues)
    pending_issues = len([i for i in issues if i["status"] == "pending"])
    completed_issues = len([i for i in issues if i["status"] == "completed"])
    
    # Department statistics
    department_stats = {}
    for issue in issues:
        dept = issue["department"]
        department_stats[dept] = department_stats.get(dept, 0) + 1
    
    # Category statistics
    category_stats = {}
    for issue in issues:
        cat = issue["category"]
        category_stats[cat] = category_stats.get(cat, 0) + 1
    
    # Priority statistics
    priority_stats = {}
    for issue in issues:
        priority = issue["priority"]
        priority_stats[priority] = priority_stats.get(priority, 0) + 1
    
    # Average resolution time (for completed issues)
    completed_with_times = [
        i for i in issues 
        if i["status"] == "completed" and "updated_at" in i
    ]
    
    if completed_with_times:
        total_resolution_time = 0
        for issue in completed_with_times:
            created = datetime.fromisoformat(issue["created_at"])
            updated = datetime.fromisoformat(issue["updated_at"])
            resolution_time = (updated - created).total_seconds() / 3600  # hours
            total_resolution_time += resolution_time
        avg_resolution_time = total_resolution_time / len(completed_with_times)
    else:
        avg_resolution_time = 0.0
    
    return DashboardStats(
        total_issues=total_issues,
        pending_issues=pending_issues,
        completed_issues=completed_issues,
        department_stats=department_stats,
        category_stats=category_stats,
        avg_resolution_time=round(avg_resolution_time, 2),
        issues_by_priority=priority_stats
    )

@app.get("/api/v1/admin/departments", tags=["Admin"])
async def get_departments():
    """Get list of departments and their response times"""
    dept_performance = {}
    
    for issue in ISSUES_DB.values():
        dept = issue["department"]
        if dept not in dept_performance:
            dept_performance[dept] = {
                "name": dept,
                "total_issues": 0,
                "completed_issues": 0,
                "pending_issues": 0,
                "avg_response_time": 0,
                "contact": DEPARTMENT_MAPPING.get(issue["category"], {}).get("contact", "N/A")
            }
        
        dept_performance[dept]["total_issues"] += 1
        if issue["status"] == "completed":
            dept_performance[dept]["completed_issues"] += 1
        elif issue["status"] == "pending":
            dept_performance[dept]["pending_issues"] += 1
    
    return list(dept_performance.values())

# ============================================================================
# TESTING ENDPOINTS
# ============================================================================

@app.post("/api/v1/test/image", tags=["Testing"])
async def test_image_classification(image: UploadFile = File(...)):
    """Test image classification independently"""
    image_bytes = await image.read()
    category, confidence, error = predict_image_category(image_bytes)
    
    return {
        "category": category,
        "confidence": confidence,
        "error": error,
        "department_info": DEPARTMENT_MAPPING.get(category, {})
    }

@app.post("/api/v1/test/text", tags=["Testing"])
async def test_text_classification(text: str = Form(...)):
    """Test text classification independently"""
    category, confidence, error = predict_text_category(text)
    
    return {
        "category": category,
        "confidence": confidence,
        "error": error,
        "department_info": DEPARTMENT_MAPPING.get(category, {})
    }

@app.post("/api/v1/test/audio", tags=["Testing"])
async def test_audio_classification(audio: UploadFile = File(...)):
    """Test audio classification independently"""
    audio_bytes = await audio.read()
    category, confidence, error = predict_audio_category(audio_bytes)
    
    return {
        "category": category,
        "confidence": confidence,
        "error": error,
        "department_info": DEPARTMENT_MAPPING.get(category, {})
    }

# ============================================================================
# ADDITIONAL PREDICTION ENDPOINTS (For compatibility)
# ============================================================================

@app.post("/predict_image", tags=["Predictions"])
@app.post("/predict/image", tags=["Predictions"])
async def predict_image(file: UploadFile = File(...)):
    """Direct image prediction endpoint (alternative path)"""
    image_bytes = await file.read()
    category, confidence, error = predict_image_category(image_bytes)
    
    if error:
        return {"error": error}
    
    dept_info = DEPARTMENT_MAPPING.get(category, DEPARTMENT_MAPPING['other'])
    return {
        "category": category,
        "confidence": confidence,
        "department": dept_info['department'],
        "priority": dept_info['priority'],
        "estimated_time": dept_info['estimated_time']
    }

@app.post("/predict_text", tags=["Predictions"])
@app.post("/predict/text", tags=["Predictions"])
async def predict_text(text: str = Form(...)):
    """Direct text prediction endpoint (alternative path)"""
    category, confidence, error = predict_text_category(text)
    
    if error:
        return {"error": error}
    
    dept_info = DEPARTMENT_MAPPING.get(category, DEPARTMENT_MAPPING['other'])
    return {
        "category": category,
        "confidence": confidence,
        "department": dept_info['department'],
        "priority": dept_info['priority'],
        "estimated_time": dept_info['estimated_time']
    }

@app.get("/dashboard", tags=["Dashboard"])
async def dashboard():
    """Simple dashboard endpoint (alternative path)"""
    return await get_dashboard_stats()

@app.get("/api/v1/stats", tags=["Statistics"])
async def get_api_stats():
    """Get API usage statistics"""
    return {
        "total_endpoints": len([route for route in app.routes]),
        "total_issues_reported": len(ISSUES_DB),
        "models_loaded": ML_MODELS is not None,
        "available_categories": list(DEPARTMENT_MAPPING.keys()),
        "supported_file_types": ["image/jpeg", "image/png", "audio/wav", "audio/mp3"],
        "api_version": "2.0.0"
    }

# ============================================================================
# STARTUP EVENT
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize the API"""
    print("🚀 Civic Issue Reporting API starting up...")
    print(f"📊 Models loaded: {'✅ Yes' if ML_MODELS else '❌ No'}")
    print("📱 Ready for mobile app integration")
    print("🌐 Ready for admin website integration")
    print("📈 Dashboard analytics available")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "civic_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )