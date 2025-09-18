# Civic Issue Reporting API - Integration Guide

## Overview
This FastAPI backend provides ML-powered civic issue classification and management for your mobile app and admin website integration.

## 🚀 Quick Start

### 1. Start the API Server
```bash
# Activate the conda environment
conda activate civic_env

# Start the server
cd /path/to/civic_ai_projects
python civic_api.py
```

The API will be available at: **http://localhost:8000**
- Interactive documentation: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## 📱 Mobile App Integration

### Report New Issue (POST /api/v1/issues/report)
```javascript
// JavaScript example for mobile app
const formData = new FormData();
formData.append('image', imageFile);  // Optional
formData.append('audio', audioFile);  // Optional  
formData.append('description', 'Street light is not working');  // Optional
formData.append('location', 'Main Street, near City Mall');
formData.append('user_phone', '+1234567890');
formData.append('latitude', 12.34567);  // Optional
formData.append('longitude', 56.78901);  // Optional

const response = await fetch('http://localhost:8000/api/v1/issues/report', {
    method: 'POST',
    body: formData
});

const result = await response.json();
console.log('Issue ID:', result.issue_id);
console.log('Category:', result.category);
console.log('Department:', result.department);
console.log('Priority:', result.priority);
```

### Check Issue Status (GET /api/v1/issues/{issue_id})
```javascript
const response = await fetch(`http://localhost:8000/api/v1/issues/${issueId}`);
const issue = await response.json();
console.log('Status:', issue.status);
console.log('Department:', issue.department);
```

## 🌐 Admin Website Integration

### Get All Issues (GET /api/v1/issues)
```javascript
// Get all issues with optional filters
const response = await fetch('http://localhost:8000/api/v1/issues?status=pending&limit=50');
const issues = await response.json();
```

### Update Issue Status (PUT /api/v1/admin/issues/{issue_id})
```javascript
const updateData = {
    status: 'completed',  // pending, in_progress, completed, rejected
    admin_notes: 'Fixed the streetlight',
    estimated_completion: '2023-12-01'
};

const response = await fetch(`http://localhost:8000/api/v1/admin/issues/${issueId}`, {
    method: 'PUT',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify(updateData)
});
```

### Dashboard Analytics (GET /api/v1/admin/dashboard)
```javascript
const response = await fetch('http://localhost:8000/api/v1/admin/dashboard');
const stats = await response.json();

console.log('Total Issues:', stats.total_issues);
console.log('Pending:', stats.pending_issues);
console.log('Completed:', stats.completed_issues);
console.log('Department Stats:', stats.department_stats);
console.log('Average Resolution Time:', stats.avg_resolution_time, 'hours');
```

## 🧠 AI/ML Features

### Multimodal Classification
The API supports three types of input:
1. **Image**: CNN-based classification (potholes, streetlights, garbage, manholes)
2. **Text**: TF-IDF + ML classification in multiple languages
3. **Audio**: MFCC feature extraction + ML classification (Hindi support)

### Intelligent Decision Making
- **Single input**: Uses that prediction
- **Multiple inputs**: Prioritizes visual evidence (Image > Audio > Text)
- **Conflict resolution**: Smart handling when inputs disagree
- **Confidence scoring**: Returns prediction confidence levels

### Supported Categories
- `pothole` - Road damage requiring repair
- `streetlight` - Street lighting issues
- `garbage` - Waste collection problems
- `open_manhole` - Safety hazards (Critical priority)
- `no_issue` - Good condition, no action needed
- `not_related` - Image not related to civic issues

## 📊 Department Routing

Each classified issue is automatically routed to the appropriate department:

| Category | Department | Priority | Est. Time | Contact |
|----------|------------|----------|-----------|---------|
| Pothole | Public Works | High | 2-3 days | pwd@city.gov.in |
| Streetlight | Electrical | Medium | 1-2 days | electrical@city.gov.in |
| Garbage | Sanitation | Medium | 1-2 days | sanitation@city.gov.in |
| Open Manhole | Public Safety | **Critical** | 4-6 hours | emergency@city.gov.in |

## 🔧 Testing Endpoints

Test individual ML models:
- `POST /api/v1/test/image` - Test image classification
- `POST /api/v1/test/text` - Test text classification  
- `POST /api/v1/test/audio` - Test audio classification

## 📱 Mobile App Response Format

```json
{
  "issue_id": "uuid-string",
  "category": "streetlight",
  "confidence": 0.87,
  "department": "Electrical Department", 
  "priority": "Medium",
  "status": "pending",
  "estimated_time": "1-2 days",
  "contact_email": "electrical@city.gov.in",
  "created_at": "2023-11-20T10:30:00",
  "updated_at": "2023-11-20T10:30:00"
}
```

## 🌐 Admin Dashboard Response Format

```json
{
  "total_issues": 150,
  "pending_issues": 45,
  "completed_issues": 90,
  "department_stats": {
    "Public Works Department": 60,
    "Electrical Department": 40,
    "Sanitation Department": 35,
    "Public Safety & Works Department": 15
  },
  "category_stats": {
    "pothole": 60,
    "streetlight": 40,
    "garbage": 35,
    "open_manhole": 15
  },
  "avg_resolution_time": 48.5,
  "issues_by_priority": {
    "High": 60,
    "Medium": 75,
    "Critical": 15
  }
}
```

## 🚨 Error Handling

The API returns appropriate HTTP status codes:
- `200` - Success
- `400` - Bad request (invalid input)
- `404` - Issue not found
- `422` - Validation error
- `500` - Internal server error

## 🔐 Production Deployment

### Security Considerations
1. Add proper authentication (JWT tokens)
2. Replace in-memory database with PostgreSQL/MongoDB
3. Add rate limiting
4. Use HTTPS in production
5. Configure CORS with specific origins

### Database Integration
Replace the `ISSUES_DB` dictionary with a real database:
```python
# Example with SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Replace in-memory storage
engine = create_engine("postgresql://user:pass@localhost/civicdb")
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

### Environment Variables
```bash
# Set these in production
export DATABASE_URL="postgresql://user:pass@localhost/civicdb"
export SECRET_KEY="your-secret-key"
export CORS_ORIGINS="https://your-mobile-app.com,https://your-admin-site.com"
```

## 📞 Support

For integration support, contact the ML team with:
- API endpoint you're trying to use
- Sample request/response
- Error messages (if any)
- Expected vs actual behavior

The API provides comprehensive logging and error messages to help with troubleshooting.

---

**Ready for Production Integration! 🚀**

Your teammates can now:
1. **Mobile Team**: Integrate the `/api/v1/issues/report` and `/api/v1/issues/{id}` endpoints
2. **Website Team**: Use admin endpoints for issue management and dashboard analytics
3. **Both Teams**: Test individual ML models using the test endpoints

The ML models are fully integrated and ready to classify civic issues from images, text, and audio!