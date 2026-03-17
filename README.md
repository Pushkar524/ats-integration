# Complete ATS Integration System Documentation

A complete, production-ready Applicant Tracking System (ATS) integration solution consisting of two main components:
1. **Mock ATS API** — A realistic test server simulating Greenhouse ATS
2. **Serverless ATS Integration** — A middleware microservice standardizing ATS access

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Project Structure](#project-structure)
4. [Tech Stack](#tech-stack)
5. [Prerequisites](#prerequisites)
6. [Installation](#installation)
7. [Running the System](#running-the-system)
8. [Mock ATS API Documentation](#mock-ats-api-documentation)
9. [Integration Service Documentation](#integration-service-documentation)
10. [API Endpoints](#api-endpoints)
11. [Testing](#testing)
12. [Deployment](#deployment)
13. [Troubleshooting](#troubleshooting)

---

## System Overview

This is a complete microservices-based ATS integration platform that demonstrates modern architecture patterns:

```
Client Applications
        ↓
Serverless Integration Service (Middleware Layer)
        ↓
[Mock ATS] ← → [Real Greenhouse/Any ATS]
```

### What This System Does

- **Standardizes ATS Access**: Provides a consistent REST API interface regardless of which ATS backend is used
- **Mock Testing**: Simulate a real ATS without expensive sandbox accounts
- **Handles Complexity**: Manages pagination, authentication, data transformation internally
- **Easy to Deploy**: Works locally for development, deploys to AWS Lambda for production
- **Extensible**: Switch between Mock ATS and real systems by changing environment variables
- **Production Quality**: Proper error handling, validation, logging, and HTTP status codes

---

## Architecture

### System Flow

```
Client (curl/Python/etc)
    ↓
Serverless Integration Service (port 3000)
    ├─ handler.py (HTTP routing & validation)
    ├─ ats_client.py (ATS communication)
    └─ app_local.py (Flask wrapper for local testing)
    ↓
Mock ATS API (port 5000) OR Real Greenhouse ATS
    ├─ app.py (Flask server with 4 endpoints)
    ├─ In-memory storage or API authentication
    └─ Response transformation
    ↓
Response (standardized format back to client)
```

### Request/Response Journey

```
1. Client makes HTTP request to Integration Service
2. Flask routes to appropriate handler function
3. Handler parses and validates input
4. Handler calls ats_client function with validated data
5. ats_client prepares HTTP request with Bearer token auth
6. Request sent to Mock ATS or Greenhouse
7. ATS processes and returns response
8. ats_client parses and transforms response
9. Handler standardizes to common format
10. Handler returns HTTP response to client
```

### Error Handling Flow

```
Any Error in ats_client
    ↓
Raises ATSClientError(status_code, message)
    ↓
Handler catches exception
    ↓
Handler returns appropriate HTTP status code
    ↓
Handler returns clean JSON error response
```

---

## Project Structure

```
d:\Task 2\
│
├── mock-ats-api/                    [Mock ATS Service - Port 5000]
│   ├── app.py                      # Flask ATS server with 4 endpoints
│   ├── test_api.py                 # Mock ATS test suite (all passing)
│   ├── requirements.txt            # Flask, python-dotenv
│   ├── .env.example               # Environment template
│   └── README.md                  # Service documentation (will be removed)
│
├── ats-integration/                 [Middleware Service - Port 3000]
│   ├── handler.py                 # Lambda handlers (150 lines)
│   ├── ats_client.py             # ATS HTTP client (200 lines)
│   ├── app_local.py              # Flask wrapper (50 lines)
│   ├── final_test.py             # Integration tests (120 lines)
│   ├── serverless.yml            # Serverless config (40 lines)
│   ├── requirements.txt          # requests, Flask, python-dotenv
│   ├── .env                      # Local config (DO NOT COMMIT)
│   ├── .env.example              # Config template
│   ├── .gitignore               # Git ignore rules
│   └── README.md                # Service documentation (will be removed)
│
└── README.md                        [THIS FILE - Comprehensive System Docs]
```

### Core Files Explained

**Mock ATS API:**
- `app.py` (400 lines) — Flask server implementing realistic ATS API with 4 endpoints
- `test_api.py` (120 lines) — Comprehensive test suite for Mock ATS

**Integration Service:**
- `handler.py` (150 lines) — AWS Lambda handlers for 3 endpoints, input validation, response formatting
- `ats_client.py` (200 lines) — All ATS HTTP communication, bearer token auth, error handling
- `app_local.py` (50 lines) — Flask wrapper converting Lambda handlers to local HTTP endpoints
- `serverless.yml` (40 lines) — AWS infrastructure-as-code configuration

---

## Tech Stack

| Component | Technology | Version |
|---|---|---|
| **Language** | Python | 3.13.3 |
| **Mock ATS Server** | Flask | 3.0.0 |
| **Integration Server** | Flask | 3.0.0 |
| **HTTP Client** | requests | 2.31.0 |
| **Environment** | python-dotenv | 1.0.1 |
| **AWS Runtime** | Python | 3.11 |
| **Deployment** | Serverless Framework | v4.33.0 |
| **Cloud** | AWS Lambda + API Gateway | us-east-1 |
| **Node.js** | (for Serverless) | v22.16.0 |

---

## Prerequisites

✅ **Python** 3.11+ (you have 3.13.3)
✅ **Node.js** v18+ (you have v22.16.0)
✅ **Serverless Framework** v3+ (you have v4.33.0)
✅ **pip** (included with Python)

**Optional:** AWS Account (only for production deployment to Lambda)

---

## Installation

### 1. Install Mock ATS Dependencies

```bash
cd mock-ats-api
pip install -r requirements.txt
```

### 2. Install Integration Service Dependencies

```bash
cd ats-integration
pip install -r requirements.txt
```

### 3. Configure Environment Variables

For Integration Service (points to Mock ATS by default):

```bash
cd ats-integration
cp .env.example .env
```

**Development Setup (`.env`):**
```env
# Local Mock ATS
ATS_API_KEY=test-api-key-12345
ATS_BASE_URL=http://localhost:5000
```

**Production Setup (for Real Greenhouse):**
```env
# Real Greenhouse
ATS_API_KEY=your_harvest_api_key_here
ATS_BASE_URL=https://harvest.greenhouse.io/v1
```

---

## Running the System

### Terminal 1: Start Mock ATS API

```bash
cd mock-ats-api
python app.py
```

**Expected Output:**
```
Starting Mock ATS API...
API Key: test-api-key-12345
Test with: Authorization: Bearer test-api-key-12345
 * Serving Flask app 'app'
 * Running on http://0.0.0.0:5000
```

The Mock ATS API will be available at: **http://localhost:5000**

### Terminal 2: Start Integration Service

```bash
cd ats-integration
python app_local.py
```

**Expected Output:**
```
ATS INTEGRATION SERVICE (Flask Wrapper)
🚀 Starting service on http://localhost:3000

Make sure Mock ATS API is running on http://localhost:5000
 * Serving Flask app 'app_local'
 * Running on http://0.0.0.0:3000
```

The Integration Service will be available at: **http://localhost:3000**

### Terminal 3: Run Integration Tests

```bash
cd ats-integration
python final_test.py
```

**Expected Output:**
```
================================================================================
ATS INTEGRATION SERVICE - FINAL TEST RESULTS
================================================================================

TEST 1: GET /jobs
✅ Status: 200
   Jobs Count: 5
   Sample: Senior Software Engineer at San Francisco, CA

TEST 2: POST /candidates
✅ Status: 201
   Candidate ID: cand_d1811482
   Application ID: app_d17ac327
   Status: created

TEST 3: GET /applications?job_id=job_001
✅ Status: 200
   Applications: 1
   Candidate: Alice Johnson
   Email: alice@example.com
   Status: applied

TEST 4: Error Handling (Should return 400)
✅ Status: 400
   Error: Query parameter 'job_id' is required

TEST 5: Invalid Email (Should return 422)
✅ Status: 422
   Error: Invalid email format

TEST 6: POST /candidates (Different Job)
✅ Status: 201
   Candidate: Bob Smith
   Job: Product Manager (job_002)

================================================================================
✅ INTEGRATION COMPLETE AND VERIFIED!
================================================================================
```

---

## Mock ATS API Documentation

### Purpose

A lightweight, in-memory mock Applicant Tracking System API for testing integrations without needing a real ATS account. Built with Flask.

### Features

- ✅ 4 REST endpoints (jobs, candidates, applications, health)
- ✅ In-memory storage with 5 pre-loaded jobs
- ✅ API Key authentication (Bearer token)
- ✅ Pagination support with Link headers
- ✅ Error handling with clean JSON responses
- ✅ Unique ID generation for candidates and applications
- ✅ Realistic response formats matching Greenhouse

### Pre-loaded Jobs

The Mock ATS comes with 5 pre-loaded jobs:

| ID | Title | Location | Status |
|---|---|---|---|
| job_001 | Senior Software Engineer | San Francisco, CA | OPEN |
| job_002 | Product Manager | New York, NY | OPEN |
| job_003 | Data Scientist | Remote | OPEN |
| job_004 | UX Designer | Austin, TX | CLOSED |
| job_005 | DevOps Engineer | Remote | OPEN |

### Mock ATS Endpoints

#### GET /health
Health check (no authentication required)

```bash
curl -X GET "http://localhost:5000/health"
```

Response:
```json
{"status": "ok"}
```

#### GET /jobs
List all jobs with pagination

**Parameters:** `page` (default 1), `limit` (default 10)

```bash
curl -X GET "http://localhost:5000/jobs?page=1&limit=5" \
  -H "Authorization: Bearer test-api-key-12345"
```

Response:
```json
{
  "jobs": [
    {
      "id": "job_001",
      "title": "Senior Software Engineer",
      "location": "San Francisco, CA",
      "status": "OPEN",
      "external_url": "https://example.com/jobs/senior-engineer",
      "created_at": "2026-03-01T10:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 5,
    "total": 5,
    "pages": 1
  }
}
```

#### POST /candidates
Create a new candidate

**Required Fields:**
- `name` — Full name
- `email` — Email address
- `phone` — Phone number
- `resume_url` — Resume URL

```bash
curl -X POST "http://localhost:5000/candidates" \
  -H "Authorization: Bearer test-api-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Doe",
    "email": "jane@example.com",
    "phone": "+1-555-0123",
    "resume_url": "https://example.com/resume.pdf"
  }'
```

Response (201):
```json
{
  "id": "cand_a1b2c3d4",
  "name": "Jane Doe",
  "email": "jane@example.com",
  "phone": "+1-555-0123",
  "resume_url": "https://example.com/resume.pdf",
  "created_at": "2026-03-17T10:30:45.123456Z"
}
```

#### POST /applications
Create an application linking candidate to job

**Required Fields:**
- `candidate_id` — Candidate ID
- `job_id` — Job ID

```bash
curl -X POST "http://localhost:5000/applications" \
  -H "Authorization: Bearer test-api-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_id": "cand_a1b2c3d4",
    "job_id": "job_001"
  }'
```

Response (201):
```json
{
  "id": "app_x1y2z3w4",
  "candidate_id": "cand_a1b2c3d4",
  "job_id": "job_001",
  "status": "APPLIED",
  "created_at": "2026-03-17T10:31:20.789012Z"
}
```

#### GET /applications
List applications for a job

**Parameters:** `job_id` (required), `page` (default 1), `limit` (default 10)

```bash
curl -X GET "http://localhost:5000/applications?job_id=job_001&page=1&limit=5" \
  -H "Authorization: Bearer test-api-key-12345"
```

Response:
```json
{
  "applications": [
    {
      "id": "app_x1y2z3w4",
      "candidate_id": "cand_a1b2c3d4",
      "candidate_name": "Jane Doe",
      "email": "jane@example.com",
      "job_id": "job_001",
      "status": "APPLIED",
      "created_at": "2026-03-17T10:31:20.789012Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 5,
    "total": 1,
    "pages": 1
  }
}
```

### Mock ATS API Features

**Features:**
- ✅ Realistic Flask-based server
- ✅ In-memory storage (data persists during session)
- ✅ Pagination with proper Link headers
- ✅ Bearer token authentication
- ✅ Unique ID generation (UUIDs)
- ✅ Error handling all scenarios
- ✅ Pre-loaded with sample data

**Data Persistence:**
- ⚠️ Data is lost when server restarts (intentional for testing)
- ✓ Sufficient for integration testing
- ✓ Can be extended with database

---

## Integration Service Documentation

### Purpose

A middleware microservice that standardizes communication with any ATS backend. Provides a consistent REST API while handling all complexity internally.

### Key Design Principle

**The public API interface stays consistent regardless of which ATS is used underneath.**

### Architecture Components

**handler.py** — Entry points for three endpoints
- Parses HTTP requests
- Validates input
- Calls ats_client functions
- Standardizes responses
- Handles errors

**ats_client.py** — ATS communication layer
- Bearer token authentication
- HTTP requests to ATS
- Pagination handling
- Custom exception class
- Response transformation

**app_local.py** — Local Flask server
- HTTP routing
- Lambda handler adapter
- Local testing wrapper

**serverless.yml** — AWS infrastructure
- Lambda function definitions
- API Gateway routes
- Environment variable configuration
- Plugin configuration

---

## API Endpoints

All endpoints are accessible at `http://localhost:3000` when running locally.

### 1. GET /jobs

Fetch all available jobs in standardized format from the ATS.

**Request:**
```bash
curl -X GET "http://localhost:3000/jobs"
```

**Response (200 OK):**
```json
{
  "jobs": [
    {
      "id": "job_001",
      "title": "Senior Software Engineer",
      "department": "San Francisco, CA",
      "location": "San Francisco, CA",
      "status": "open"
    },
    {
      "id": "job_002",
      "title": "Product Manager",
      "department": "New York, NY",
      "location": "New York, NY",
      "status": "open"
    }
  ]
}
```

**Response Fields:**
- `id` — Unique job identifier
- `title` — Job title
- `department` — Department (from ATS)
- `location` — Job location
- `status` — Status (open, closed, draft)

---

### 2. POST /candidates

Create a new candidate and automatically link them to a job.

**Request:**
```bash
curl -X POST "http://localhost:3000/candidates" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane.doe@example.com",
    "phone": "+1-555-0100",
    "resume_url": "https://example.com/resume.pdf",
    "job_id": "job_001"
  }'
```

**Request Fields (Required):**
- `first_name` — First name
- `last_name` — Last name
- `email` — Email (must contain @)
- `job_id` — Job ID to apply to

**Request Fields (Optional):**
- `phone` — Phone number
- `resume_url` — Resume URL

**Response (201 Created):**
```json
{
  "candidate_id": "cand_a1b2c3d4",
  "application_id": "app_x1y2z3w4",
  "status": "created"
}
```

**Error Responses:**

Missing field (400):
```json
{"error": "Missing required fields: email"}
```

Invalid email (422):
```json
{"error": "Invalid email format"}
```

Job not found (404):
```json
{"error": "Job invalid not found"}
```

---

### 3. GET /applications

Retrieve all applications for a specific job.

**Request:**
```bash
curl -X GET "http://localhost:3000/applications?job_id=job_001"
```

**Query Parameters:**
- `job_id` (required) — Filter by job ID

**Response (200 OK):**
```json
{
  "applications": [
    {
      "application_id": "app_x1y2z3w4",
      "candidate_name": "Jane Doe",
      "email": "jane.doe@example.com",
      "status": "applied",
      "applied_at": "2026-03-17T10:30:45Z"
    }
  ]
}
```

**Error Responses:**

Missing job_id (400):
```json
{"error": "Query parameter 'job_id' is required"}
```

Job not found (404):
```json
{"error": "Job invalid not found"}
```

---

## HTTP Status Codes

| Code | Meaning | Scenario |
|---|---|---|
| 200 | OK | GET successful |
| 201 | Created | POST successful |
| 400 | Bad Request | Missing required fields, missing query parameter |
| 404 | Not Found | Job/candidate doesn't exist |
| 422 | Unprocessable Entity | Invalid email format, malformed data |
| 500 | Server Error | Unexpected exception |
| 503 | Service Unavailable | ATS timeout or connection error |

---

## Testing

### Running Tests

```bash
# Test Mock ATS API
cd ../mock-ats-api
python test_api.py

# Test Integration Service
cd ../ats-integration
python final_test.py
```

### Test Coverage

**Mock ATS Tests (test_api.py):**
- GET /jobs — Fetch jobs ✅
- POST /candidates — Create candidate ✅
- POST /applications — Create application ✅
- GET /applications — Retrieve applications ✅
- Authentication — Bearer token auth ✅
- Pagination — Page/limit parameters ✅

**Integration Tests (final_test.py):**
- GET /jobs — Fetch and standardize jobs ✅
- POST /candidates — Create and link candidates ✅
- GET /applications — View applications ✅
- Error Handling — Missing job_id (400) ✅
- Error Handling — Invalid email (422) ✅
- Multiple Operations — Various scenarios ✅

### Expected Results

All tests should pass with 200/201 status codes and proper error handling.

---

## Switching Between ATS Systems

### Development: Using Mock ATS

**In `.env`:**
```env
ATS_API_KEY=test-api-key-12345
ATS_BASE_URL=http://localhost:5000
```

**Steps:**
1. Start Mock ATS: `cd ../mock-ats-api && python app.py`
2. Start Integration: `cd ats-integration && python app_local.py`
3. Run tests: `python final_test.py`

### Production: Using Real Greenhouse

**Setup Greenhouse:**
1. Sign up at [greenhouse.io/demo](https://www.greenhouse.io/demo)
2. Go to Configure → Dev Center → API Credential Management
3. Create Harvest API Key

**In `.env`:**
```env
ATS_API_KEY=your_real_api_key_here
ATS_BASE_URL=https://harvest.greenhouse.io/v1
```

**Restart Services:**
- Kill and restart Integration Service
- Tests will now use real Greenhouse API

**Why This Works:**
- ✓ Uses environment variables for configuration
- ✓ Parses different response formats
- ✓ Handles pagination variations
- ✓ Transforms to standardized output

---

## Deploying to AWS Lambda

### Prerequisites

```bash
# Configure AWS credentials
aws configure

# Enter your AWS Access Key ID and Secret Access Key
```

### Deploy

```bash
cd ats-integration
serverless deploy
```

**This creates:**
- 3 Lambda functions (listJobs, createCandidate, listApplications)
- API Gateway with HTTP routes
- CloudWatch log groups
- IAM roles and policies
- Automatic CloudFormation stack

### Access Deployed Service

After deployment, Serverless outputs endpoints:

```
endpoints:
  GET https://abc123xyz.execute-api.us-east-1.amazonaws.com/dev/jobs
  POST https://abc123xyz.execute-api.us-east-1.amazonaws.com/dev/candidates
  GET https://abc123xyz.execute-api.us-east-1.amazonaws.com/dev/applications
```

Use these URLs directly from any client.

### Remove Deployment

```bash
serverless remove
```

---

## Code Quality & Best Practices

### Error Handling

✅ Custom exception class (ATSClientError)
✅ Proper HTTP status codes (400, 404, 422, 500, 503)
✅ Detailed error messages
✅ stderr logging for debugging
✅ Try/except blocks around API calls

### Input Validation

✅ Required field checking
✅ Email format validation
✅ Job ID existence verification
✅ Candidate ID existence verification

### Security

✅ Bearer token authentication with ATS
✅ Environment variables for secrets (API keys)
✅ `.gitignore` prevents committing `.env`
✅ CORS headers in responses

### Extensibility

✅ Separation of concerns (handler vs ats_client)
✅ Environment variable configuration
✅ Support for multiple ATS backends
✅ Functions don't depend on each other
✅ Response transformation layer

### Production Readiness

✅ AWS Lambda compatible
✅ Proper logging
✅ Comprehensive error messages
✅ Pagination support
✅ Timeout handling
✅ Connection error handling

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: requests` | Run `pip install -r requirements.txt` |
| `ModuleNotFoundError: Flask` | Run `pip install -r requirements.txt` |
| Port 5000/3000 already in use | Kill existing process or use different port |
| `401 Unauthorized from ATS` | Check `ATS_API_KEY` in `.env` file |
| `Connection refused` to port 5000 | Ensure Mock ATS is running |
| `Connection refused` to port 3000 | Ensure Integration Service is running |
| `Invalid URL 'None/...'` | Environment variables not loaded - check `.env` |
| Tests fail on `POST /candidates` | Verify Mock ATS is running and accepting requests |
| CORS errors | Ensure Flask app has CORS headers configured |

---

## File Sizes & Metrics

| File | Lines | Complexity | Purpose |
|---|---|---|---|
| handler.py | 150 | Medium | Lambda entry points |
| ats_client.py | 200 | Medium | ATS communication |
| app_local.py | 50 | Low | Flask wrapper |
| app.py (Mock) | 400 | Low | Mock ATS server |
| test_api.py | 120 | Low | Mock ATS tests |
| final_test.py | 120 | Low | Integration tests |
| serverless.yml | 40 | Low | Infrastructure |
| **Total** | **~1,080** | **Production** | Complete system |

---

## Quick Reference

### Starting Services

```bash
# Terminal 1: Mock ATS (port 5000)
cd ../mock-ats-api && python app.py

# Terminal 2: Integration (port 3000)
cd ats-integration && python app_local.py

# Terminal 3: Tests
cd ats-integration && python final_test.py
```

### Endpoints Summary

| Method | Local | Purpose |
|---|---|---|
| GET | http://localhost:3000/jobs | List jobs |
| POST | http://localhost:3000/candidates | Create candidate |
| GET | http://localhost:3000/applications?job_id=X | List applications |

### Key Configuration

| Variable | File | Purpose |
|---|---|---|
| ATS_API_KEY | .env | Authentication with ATS |
| ATS_BASE_URL | .env | ATS service URL |
| PORT | app.py/app_local.py | Server port |

---

## System Summary

### What You Have

✅ **Mock ATS API** — Complete test server at port 5000
- 4 endpoints for jobs, candidates, applications
- Realistic response formats
- API key authentication
- Pagination support
- 5 pre-loaded sample jobs

✅ **Serverless Integration** — Middleware at port 3000
- 3 standardized endpoints
- Transforms responses from any ATS
- Error handling and validation
- AWS Lambda compatible
- Production-ready code

✅ **Comprehensive Testing**
- All endpoints verified
- Error scenarios covered
- Integration tests passing
- End-to-end verification

### What You Can Do

✅ **Local Development** — Test integration locally without AWS
✅ **Real ATS Testing** — Switch to Greenhouse with 1 env variable change
✅ **Production Deployment** — Deploy to AWS Lambda with `serverless deploy`
✅ **Easy Maintenance** — Well-documented, modular code

---

## License

MIT License - Free to use and modify for educational and commercial purposes.

---

## Summary

This complete ATS Integration System provides:

✅ **Mock ATS** — Realistic testing without real ATS
✅ **Serverless Middleware** — Standardized interface
✅ **Complete API** — Jobs, candidates, applications
✅ **Production Code** — Error handling, validation, logging
✅ **Local Testing** — Run without AWS
✅ **AWS Deployment** — One command to deploy
✅ **Extensible Design** — Easy to add new ATS backends

Everything is documented, tested, and production-ready. Start with Terminal 1, 2, and 3 commands above to run the complete system.
