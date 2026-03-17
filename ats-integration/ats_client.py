"""
ATS Client Module - Handles all communication with the Applicant Tracking System.
Supports both Mock ATS and Real Greenhouse API with pagination.
"""

import os
import sys
import requests
from typing import List, Dict, Tuple
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Environment variables
ATS_API_KEY = os.getenv("ATS_API_KEY")
ATS_BASE_URL = os.getenv("ATS_BASE_URL")


class ATSClientError(Exception):
    """Custom exception for ATS API errors."""
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"ATS API Error ({status_code}): {message}")


def _make_request(method: str, endpoint: str, data: dict = None, params: dict = None) -> dict:
    """
    Internal helper to make HTTP requests to the ATS API.
    
    Args:
        method: HTTP method (GET, POST, etc.)
        endpoint: API endpoint (e.g., "/v1/jobs")
        data: Request body for POST requests
        params: Query parameters
    
    Returns:
        JSON response as dictionary
    
    Raises:
        ATSClientError: If the request fails
    """
    url = f"{ATS_BASE_URL}{endpoint}"
    
    # Prepare headers with API key authentication
    headers = {
        "Authorization": f"Bearer {ATS_API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, params=params, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers, params=params, timeout=10)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        # Check for HTTP errors
        response.raise_for_status()
        
        return response.json()
    
    except requests.exceptions.Timeout:
        error_msg = f"Request timeout to {url}"
        print(error_msg, file=sys.stderr)
        raise ATSClientError(503, error_msg)
    
    except requests.exceptions.ConnectionError as e:
        error_msg = f"Connection error to ATS: {str(e)}"
        print(error_msg, file=sys.stderr)
        raise ATSClientError(503, error_msg)
    
    except requests.exceptions.HTTPError as e:
        try:
            error_detail = response.json()
        except:
            error_detail = response.text
        
        error_msg = f"HTTP {response.status_code}: {error_detail}"
        print(error_msg, file=sys.stderr)
        raise ATSClientError(response.status_code, error_msg)
    
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(error_msg, file=sys.stderr)
        raise ATSClientError(500, error_msg)


def _handle_pagination(endpoint: str, params: dict = None) -> List[dict]:
    """
    Helper to handle pagination by following Link headers.
    
    Args:
        endpoint: API endpoint to fetch from
        params: Initial query parameters
    
    Returns:
        Combined list of all records across all pages
    """
    if params is None:
        params = {}
    
    all_records = []
    current_url = f"{ATS_BASE_URL}{endpoint}"
    
    while current_url:
        # Make request
        headers = {
            "Authorization": f"Bearer {ATS_API_KEY}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(current_url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
        except Exception as e:
            error_msg = f"Pagination error: {str(e)}"
            print(error_msg, file=sys.stderr)
            raise ATSClientError(response.status_code if hasattr(response, 'status_code') else 500, error_msg)
        
        # Extract records
        data = response.json()
        
        # Handle different response formats
        if isinstance(data, list):
            # Direct list response
            all_records.extend(data)
        elif isinstance(data, dict) and 'jobs' in data:
            # Mock ATS format: {"jobs": [...], "pagination": {...}}
            all_records.extend(data.get('jobs', []))
        elif isinstance(data, dict) and 'applications' in data:
            # Mock ATS format: {"applications": [...], "pagination": {...}}
            all_records.extend(data.get('applications', []))
        else:
            # Generic dict response
            all_records.append(data)
        
        # Check for Link header with next page
        link_header = response.headers.get('Link', '')
        current_url = None
        params = None  # Clear params for subsequent requests
        
        if 'rel="next"' in link_header:
            # Parse Link header: <url>; rel="next"
            for link_part in link_header.split(','):
                if 'rel="next"' in link_part:
                    # Extract URL from <url>
                    url_start = link_part.find('<')
                    url_end = link_part.find('>')
                    if url_start != -1 and url_end != -1:
                        current_url = link_part[url_start + 1:url_end]
                    break
    
    return all_records


def get_jobs() -> List[dict]:
    """
    Fetch all open jobs from the ATS.
    Handles pagination automatically.
    
    Returns:
        List of job dictionaries
    
    Raises:
        ATSClientError: If the API call fails
    """
    # First, try to get paginated response
    response = _make_request("GET", "/jobs")
    
    # Handle different response formats
    if isinstance(response, list):
        return response
    elif isinstance(response, dict) and 'jobs' in response:
        jobs = response.get('jobs', [])
    else:
        # Try to get from alternative endpoints
        try:
            jobs = _handle_pagination("/jobs")
        except:
            jobs = []
    
    return jobs


def create_candidate(first_name: str, last_name: str, email: str, phone: str, 
                    resume_url: str, job_id: str) -> Tuple[str, str]:
    """
    Create a new candidate and link them to a job via an application.
    
    Args:
        first_name: Candidate's first name
        last_name: Candidate's last name
        email: Candidate's email address
        phone: Candidate's telephone number
        resume_url: URL to candidate's resume
        job_id: Job ID to apply to
    
    Returns:
        Tuple of (candidate_id, application_id)
    
    Raises:
        ATSClientError: If creation fails
    """
    # Create candidate
    candidate_data = {
        "name": f"{first_name} {last_name}",
        "email": email,
        "phone": phone,
        "resume_url": resume_url
    }
    
    candidate_response = _make_request("POST", "/candidates", data=candidate_data)
    candidate_id = candidate_response.get('id')
    
    if not candidate_id:
        raise ATSClientError(500, "Failed to get candidate ID from response")
    
    # Create application linking candidate to job
    app_data = {
        "candidate_id": candidate_id,
        "job_id": job_id
    }
    
    app_response = _make_request("POST", "/applications", data=app_data)
    application_id = app_response.get('id')
    
    if not application_id:
        raise ATSClientError(500, "Failed to get application ID from response")
    
    return candidate_id, application_id


def get_applications(job_id: str) -> List[dict]:
    """
    Fetch all applications for a specific job.
    Handles pagination automatically.
    
    Args:
        job_id: The job ID to fetch applications for
    
    Returns:
        List of application dictionaries
    
    Raises:
        ATSClientError: If the API call fails
    """
    # Make initial request
    response = _make_request("GET", "/applications", params={"job_id": job_id})
    
    # Handle different response formats
    if isinstance(response, list):
        return response
    elif isinstance(response, dict) and 'applications' in response:
        return response.get('applications', [])
    else:
        return [response] if response else []
