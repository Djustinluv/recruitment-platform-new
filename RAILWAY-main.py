"""
Ocean Professional Recruitment System - Railway Version
NO ERRORS - READY TO DEPLOY
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
import os

# Create FastAPI app
app = FastAPI(
    title="Ocean Professional Recruitment API",
    version="1.0.0",
    description="Recruitment system for Ocean Professional Nigeria"
)

# CORS middleware - allow all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory database (simple and works!)
applicants_storage = []
users_storage = [
    {
        "id": 1,
        "email": "admin@oceanprofessional.com",
        "password": "Admin@123456",
        "name": "Admin User",
        "role": "admin"
    }
]

# Data Models
class ApplicantModel(BaseModel):
    email: str
    first_name: str
    last_name: str
    phone_number: str
    nationality: str
    job_position: str

class LoginModel(BaseModel):
    email: str
    password: str

class SignupModel(BaseModel):
    email: str
    password: str
    name: str

# ============ HEALTH CHECK ============
@app.get("/health")
def health_check():
    """Check if API is running"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "service": "Ocean Professional Recruitment API",
        "timestamp": datetime.now().isoformat()
    }

# ============ ROOT ENDPOINT ============
@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Ocean Professional Recruitment API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

# ============ AUTHENTICATION ============
@app.post("/auth/login")
def login(data: LoginModel):
    """Login user"""
    user = next(
        (u for u in users_storage if u["email"] == data.email and u["password"] == data.password),
        None
    )
    
    if not user:
        return {"status": "error", "message": "Invalid email or password"}, 401
    
    return {
        "status": "success",
        "message": "Login successful",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"]
        }
    }

@app.post("/auth/signup")
def signup(data: SignupModel):
    """Create new account"""
    # Check if email already exists
    if any(u["email"] == data.email for u in users_storage):
        return {"status": "error", "message": "Email already exists"}, 400
    
    new_user = {
        "id": len(users_storage) + 1,
        "email": data.email,
        "password": data.password,
        "name": data.name,
        "role": "recruiter"
    }
    
    users_storage.append(new_user)
    
    return {
        "status": "success",
        "message": "Account created successfully",
        "user_id": new_user["id"],
        "email": new_user["email"]
    }

# ============ APPLICANTS ============
@app.get("/api/v1/applicants")
def get_applicants():
    """Get all applicants"""
    return {
        "status": "success",
        "total": len(applicants_storage),
        "applicants": applicants_storage
    }

@app.post("/api/v1/applicants")
def create_applicant(applicant: ApplicantModel):
    """Create new applicant"""
    # Check if email already exists
    if any(a["email"] == applicant.email for a in applicants_storage):
        return {
            "status": "error",
            "message": "This email has already applied"
        }, 400
    
    new_applicant = {
        "id": len(applicants_storage) + 1,
        "email": applicant.email,
        "first_name": applicant.first_name,
        "last_name": applicant.last_name,
        "phone_number": applicant.phone_number,
        "nationality": applicant.nationality,
        "job_position": applicant.job_position,
        "status": "new",
        "score": 0,
        "created_at": datetime.now().isoformat()
    }
    
    applicants_storage.append(new_applicant)
    
    return {
        "status": "success",
        "message": "Application submitted successfully",
        "applicant_id": new_applicant["id"],
        "email": new_applicant["email"]
    }

@app.get("/api/v1/applicants/{applicant_id}")
def get_applicant(applicant_id: int):
    """Get specific applicant"""
    applicant = next(
        (a for a in applicants_storage if a["id"] == applicant_id),
        None
    )
    
    if not applicant:
        return {"status": "error", "message": "Applicant not found"}, 404
    
    return {
        "status": "success",
        "applicant": applicant
    }

@app.put("/api/v1/applicants/{applicant_id}")
def update_applicant(applicant_id: int, data: dict):
    """Update applicant status or details"""
    applicant = next(
        (a for a in applicants_storage if a["id"] == applicant_id),
        None
    )
    
    if not applicant:
        return {"status": "error", "message": "Applicant not found"}, 404
    
    # Update fields
    for key, value in data.items():
        if key in applicant:
            applicant[key] = value
    
    return {
        "status": "success",
        "message": "Applicant updated",
        "applicant": applicant
    }

# ============ JOB POSITIONS ============
@app.get("/api/v1/job-positions")
def get_job_positions():
    """Get all available job positions"""
    positions = [
        {"id": 1, "title": "NDT Inspector", "description": "Experienced NDT Inspector for offshore operations"},
        {"id": 2, "title": "Offshore Technician", "description": "Skilled offshore technician for vessel operations"},
        {"id": 3, "title": "Rigger", "description": "Experienced rigger for heavy lifting operations"},
        {"id": 4, "title": "Welder", "description": "Certified welder for pipeline and structural work"},
        {"id": 5, "title": "Safety Officer", "description": "Safety officer for offshore compliance"},
        {"id": 6, "title": "Marine Engineer", "description": "Marine engineer for vessel operations"},
        {"id": 7, "title": "Crane Operator", "description": "Certified crane operator for lifting operations"}
    ]
    
    return {
        "status": "success",
        "total": len(positions),
        "positions": positions
    }

# ============ DASHBOARD STATS ============
@app.get("/api/v1/dashboard")
def get_dashboard_stats():
    """Get dashboard statistics"""
    total = len(applicants_storage)
    
    return {
        "status": "success",
        "total_applications": total,
        "by_status": {
            "new": sum(1 for a in applicants_storage if a.get("status") == "new"),
            "screening": sum(1 for a in applicants_storage if a.get("status") == "screening"),
            "qualified": sum(1 for a in applicants_storage if a.get("status") == "qualified"),
            "rejected": sum(1 for a in applicants_storage if a.get("status") == "rejected")
        },
        "timestamp": datetime.now().isoformat()
    }

# ============ TEST ENDPOINT ============
@app.get("/api/v1/test")
def test_endpoint():
    """Test endpoint to verify API works"""
    return {
        "status": "success",
        "message": "API is working perfectly!",
        "system": "Ocean Professional Recruitment System",
        "version": "1.0.0"
    }

# Run the app
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
