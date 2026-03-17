"""
AWS Lambda Handler Module - Entry points for each API endpoint.
Receives HTTP requests, calls ats_client, transforms responses, and returns formatted JSON.
"""

import json
import sys
from ats_client import get_jobs, create_candidate as ats_create_candidate, get_applications, ATSClientError


def _response(status_code: int, body: dict) -> dict:
    """
    Format a Lambda response with proper headers.
    
    Args:
        status_code: HTTP status code
        body: Response body as dict
    
    Returns:
        Properly formatted Lambda response
    """
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body)
    }


def _error_response(status_code: int, message: str) -> dict:
    """
    Format an error response.
    
    Args:
        status_code: HTTP status code
        message: Error message
    
    Returns:
        Properly formatted error response
    """
    return _response(status_code, {"error": message})


def list_jobs(event, context):
    """
    Lambda handler for GET /jobs endpoint.
    Returns all available jobs in standardized format.
    
    Event structure:
    {
        "queryStringParameters": {
            "page": "1",
            "limit": "10"
        }
    }
    """
    try:
        # Fetch jobs from ATS
        jobs_data = get_jobs()
        
        # Transform to standardized format
        jobs = []
        for job in jobs_data:
            standardized_job = {
                "id": job.get("id"),
                "title": job.get("title"),
                "department": job.get("department") or job.get("location"),  # Fallback to location if no department
                "location": job.get("location"),
                "status": job.get("status", "OPEN").lower() if job.get("status") else "open"
            }
            jobs.append(standardized_job)
        
        return _response(200, {"jobs": jobs})
    
    except ATSClientError as e:
        return _error_response(e.status_code, e.message)
    except Exception as e:
        error_msg = f"Unexpected error in list_jobs: {str(e)}"
        print(error_msg, file=sys.stderr)
        return _error_response(500, error_msg)


def create_candidate(event, context):
    """
    Lambda handler for POST /candidates endpoint.
    Creates a new candidate and links them to a job.
    
    Event structure:
    {
        "body": "{\"first_name\": \"Jane\", \"last_name\": \"Doe\", \"email\": \"jane@example.com\", \"phone\": \"+1-555-0100\", \"resume_url\": \"https://...\", \"job_id\": \"job_001\"}"
    }
    """
    try:
        # Parse request body
        if isinstance(event.get("body"), str):
            body = json.loads(event.get("body", "{}"))
        else:
            body = event.get("body", {})
        
        # Validate required fields
        required_fields = ["first_name", "last_name", "email", "job_id"]
        missing_fields = [f for f in required_fields if f not in body]
        
        if missing_fields:
            return _error_response(400, f"Missing required fields: {', '.join(missing_fields)}")
        
        # Handle phone and resume_url (phone may be optional in some ATSs)
        phone = body.get("phone", "")
        resume_url = body.get("resume_url", "")
        
        # Validate email format (basic check)
        if "@" not in body.get("email", ""):
            return _error_response(422, "Invalid email format")
        
        # Create candidate in ATS
        candidate_id, application_id = ats_create_candidate(
            first_name=body["first_name"],
            last_name=body["last_name"],
            email=body["email"],
            phone=phone,
            resume_url=resume_url,
            job_id=body["job_id"]
        )
        
        return _response(201, {
            "candidate_id": candidate_id,
            "application_id": application_id,
            "status": "created"
        })
    
    except json.JSONDecodeError:
        return _error_response(400, "Invalid JSON in request body")
    
    except ATSClientError as e:
        if "not found" in e.message.lower():
            return _error_response(404, e.message)
        return _error_response(e.status_code, e.message)
    
    except Exception as e:
        error_msg = f"Unexpected error in create_candidate: {str(e)}"
        print(error_msg, file=sys.stderr)
        return _error_response(500, error_msg)


def list_applications(event, context):
    """
    Lambda handler for GET /applications endpoint.
    Returns all applications for a specific job.
    
    Event structure:
    {
        "queryStringParameters": {
            "job_id": "job_001",
            "page": "1",
            "limit": "10"
        }
    }
    """
    try:
        # Extract job_id from query parameters
        query_params = event.get("queryStringParameters") or {}
        job_id = query_params.get("job_id")
        
        if not job_id:
            return _error_response(400, "Query parameter 'job_id' is required")
        
        # Fetch applications from ATS
        applications_data = get_applications(job_id)
        
        # Transform to standardized format
        applications = []
        for app in applications_data:
            standardized_app = {
                "application_id": app.get("id"),
                "candidate_name": app.get("candidate_name") or app.get("name"),
                "email": app.get("email"),
                "status": app.get("status", "APPLIED").lower() if app.get("status") else "applied",
                "applied_at": app.get("created_at") or app.get("applied_at")
            }
            applications.append(standardized_app)
        
        return _response(200, {"applications": applications})
    
    except ATSClientError as e:
        if "not found" in e.message.lower():
            return _error_response(404, e.message)
        return _error_response(e.status_code, e.message)
    
    except Exception as e:
        error_msg = f"Unexpected error in list_applications: {str(e)}"
        print(error_msg, file=sys.stderr)
        return _error_response(500, error_msg)
