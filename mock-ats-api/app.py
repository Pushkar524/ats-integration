"""
Mock ATS API - Simulates a real Applicant Tracking System for testing integrations.
In-memory storage with sample data, pagination, API key auth, and error handling.
"""

from flask import Flask, request, jsonify
from functools import wraps
from datetime import datetime, timedelta
import uuid
import os

app = Flask(__name__)

# ============================================================================
# CONFIGURATION
# ============================================================================

API_KEY = os.getenv("ATS_API_KEY", "test-api-key-12345")


# ============================================================================
# IN-MEMORY DATA STORAGE
# ============================================================================

# Sample jobs
jobs = [
    {
        "id": "job_001",
        "title": "Senior Software Engineer",
        "location": "San Francisco, CA",
        "status": "OPEN",
        "external_url": "https://example.com/jobs/senior-engineer",
        "created_at": "2026-03-01T10:00:00Z"
    },
    {
        "id": "job_002",
        "title": "Product Manager",
        "location": "New York, NY",
        "status": "OPEN",
        "external_url": "https://example.com/jobs/product-manager",
        "created_at": "2026-03-05T14:30:00Z"
    },
    {
        "id": "job_003",
        "title": "Data Scientist",
        "location": "Remote",
        "status": "OPEN",
        "external_url": "https://example.com/jobs/data-scientist",
        "created_at": "2026-03-10T09:15:00Z"
    },
    {
        "id": "job_004",
        "title": "UX Designer",
        "location": "Austin, TX",
        "status": "CLOSED",
        "external_url": "https://example.com/jobs/ux-designer",
        "created_at": "2026-02-20T11:00:00Z"
    },
    {
        "id": "job_005",
        "title": "DevOps Engineer",
        "location": "Remote",
        "status": "OPEN",
        "external_url": "https://example.com/jobs/devops-engineer",
        "created_at": "2026-03-12T16:45:00Z"
    }
]

# Candidates storage
candidates = []

# Applications storage
applications = []


# ============================================================================
# AUTHENTICATION MIDDLEWARE
# ============================================================================

def require_api_key(f):
    """Decorator to enforce API key authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401
        
        provided_key = auth_header.replace("Bearer ", "")
        
        if provided_key != API_KEY:
            return jsonify({"error": "Unauthorized"}), 401
        
        return f(*args, **kwargs)
    
    return decorated_function


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def paginate(items, page=1, limit=10):
    """Paginate a list of items."""
    page = max(1, int(page))
    limit = max(1, int(limit))
    
    start = (page - 1) * limit
    end = start + limit
    
    return {
        "data": items[start:end],
        "page": page,
        "limit": limit,
        "total": len(items),
        "pages": (len(items) + limit - 1) // limit
    }


def find_job(job_id):
    """Find a job by ID."""
    return next((j for j in jobs if j["id"] == job_id), None)


def find_candidate(candidate_id):
    """Find a candidate by ID."""
    return next((c for c in candidates if c["id"] == candidate_id), None)


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.route("/jobs", methods=["GET"])
@require_api_key
def get_jobs():
    """
    GET /jobs - Returns a paginated list of all jobs.
    
    Query parameters:
    - page (default: 1)
    - limit (default: 10)
    """
    page = request.args.get("page", 1)
    limit = request.args.get("limit", 10)
    
    result = paginate(jobs, page, limit)
    
    return jsonify({
        "jobs": result["data"],
        "pagination": {
            "page": result["page"],
            "limit": result["limit"],
            "total": result["total"],
            "pages": result["pages"]
        }
    }), 200


@app.route("/candidates", methods=["POST"])
@require_api_key
def create_candidate():
    """
    POST /candidates - Creates a new candidate.
    
    Required fields:
    - name (string)
    - email (string)
    - phone (string)
    - resume_url (string)
    """
    data = request.get_json()
    
    # Validation
    required_fields = ["name", "email", "phone", "resume_url"]
    missing = [f for f in required_fields if f not in data]
    
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400
    
    # Create candidate
    candidate = {
        "id": f"cand_{uuid.uuid4().hex[:8]}",
        "name": data["name"],
        "email": data["email"],
        "phone": data["phone"],
        "resume_url": data["resume_url"],
        "created_at": datetime.utcnow().isoformat() + "Z"
    }
    
    candidates.append(candidate)
    
    return jsonify({
        "id": candidate["id"],
        "name": candidate["name"],
        "email": candidate["email"],
        "phone": candidate["phone"],
        "resume_url": candidate["resume_url"],
        "created_at": candidate["created_at"]
    }), 201


@app.route("/applications", methods=["POST"])
@require_api_key
def create_application():
    """
    POST /applications - Creates a new application linking a candidate to a job.
    
    Required fields:
    - candidate_id (string)
    - job_id (string)
    """
    data = request.get_json()
    
    # Validation
    if "candidate_id" not in data or "job_id" not in data:
        return jsonify({"error": "Missing required fields: candidate_id, job_id"}), 400
    
    candidate_id = data["candidate_id"]
    job_id = data["job_id"]
    
    # Check if candidate exists
    candidate = find_candidate(candidate_id)
    if not candidate:
        return jsonify({"error": f"Candidate {candidate_id} not found"}), 404
    
    # Check if job exists
    job = find_job(job_id)
    if not job:
        return jsonify({"error": f"Job {job_id} not found"}), 404
    
    # Create application
    application = {
        "id": f"app_{uuid.uuid4().hex[:8]}",
        "candidate_id": candidate_id,
        "candidate_name": candidate["name"],
        "email": candidate["email"],
        "job_id": job_id,
        "status": "APPLIED",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "updated_at": datetime.utcnow().isoformat() + "Z"
    }
    
    applications.append(application)
    
    return jsonify({
        "id": application["id"],
        "candidate_id": application["candidate_id"],
        "job_id": application["job_id"],
        "status": application["status"],
        "created_at": application["created_at"]
    }), 201


@app.route("/applications", methods=["GET"])
@require_api_key
def get_applications():
    """
    GET /applications - Returns applications for a specific job.
    
    Query parameters:
    - job_id (required)
    - page (default: 1)
    - limit (default: 10)
    """
    job_id = request.args.get("job_id")
    
    if not job_id:
        return jsonify({"error": "Query parameter 'job_id' is required"}), 400
    
    # Check if job exists
    if not find_job(job_id):
        return jsonify({"error": f"Job {job_id} not found"}), 404
    
    # Filter applications by job_id
    job_applications = [a for a in applications if a["job_id"] == job_id]
    
    page = request.args.get("page", 1)
    limit = request.args.get("limit", 10)
    
    result = paginate(job_applications, page, limit)
    
    return jsonify({
        "applications": [
            {
                "id": app["id"],
                "candidate_name": app["candidate_name"],
                "email": app["email"],
                "status": app["status"],
                "created_at": app["created_at"]
            }
            for app in result["data"]
        ],
        "pagination": {
            "page": result["page"],
            "limit": result["limit"],
            "total": result["total"],
            "pages": result["pages"]
        }
    }), 200


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint (no auth required)."""
    return jsonify({"status": "ok"}), 200


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors."""
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({"error": "Internal server error"}), 500


# ============================================================================
# RUN
# ============================================================================

if __name__ == "__main__":
    print(f"Starting Mock ATS API...")
    print(f"API Key: {API_KEY}")
    print(f"Test with: Authorization: Bearer {API_KEY}")
    app.run(host="0.0.0.0", port=5000, debug=True)
