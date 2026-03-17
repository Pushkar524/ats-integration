"""
Test script for Mock ATS API
Tests all 4 endpoints: GET /jobs, POST /candidates, POST /applications, GET /applications
"""

import requests
import json

API_KEY = 'test-api-key-12345'
BASE_URL = 'http://localhost:5000'
headers = {'Authorization': f'Bearer {API_KEY}'}

print("=" * 70)
print("MOCK ATS API - ENDPOINT TESTS")
print("=" * 70)
print()

# Test 1: GET /jobs
print("TEST 1: GET /jobs")
print("-" * 70)
try:
    resp = requests.get(f'{BASE_URL}/jobs', headers=headers)
    print(f"Status Code: {resp.status_code}")
    data = resp.json()
    print(f"Jobs Count: {len(data['jobs'])}")
    print(f"Pagination: Page {data['pagination']['page']} of {data['pagination']['pages']}")
    print("\nSample Job:")
    print(json.dumps(data['jobs'][0], indent=2))
    print("✅ PASSED\n")
except Exception as e:
    print(f"❌ FAILED: {e}\n")

# Test 2: POST /candidates
print("TEST 2: POST /candidates")
print("-" * 70)
try:
    candidate_data = {
        'name': 'Jane Doe',
        'email': 'jane.doe@example.com',
        'phone': '+1-555-0123',
        'resume_url': 'https://example.com/resumes/jane-doe.pdf'
    }
    resp = requests.post(f'{BASE_URL}/candidates', json=candidate_data, headers=headers)
    print(f"Status Code: {resp.status_code}")
    candidate = resp.json()
    print("Created Candidate:")
    print(json.dumps(candidate, indent=2))
    candidate_id = candidate['id']
    print(f"✅ PASSED\n")
except Exception as e:
    print(f"❌ FAILED: {e}\n")
    candidate_id = None

# Test 3: POST /applications
print("TEST 3: POST /applications")
print("-" * 70)
if candidate_id:
    try:
        app_data = {
            'candidate_id': candidate_id,
            'job_id': 'job_001'
        }
        resp = requests.post(f'{BASE_URL}/applications', json=app_data, headers=headers)
        print(f"Status Code: {resp.status_code}")
        application = resp.json()
        print("Created Application:")
        print(json.dumps(application, indent=2))
        print("✅ PASSED\n")
    except Exception as e:
        print(f"❌ FAILED: {e}\n")
else:
    print("⊘ SKIPPED: No candidate_id from previous test\n")

# Test 4: GET /applications?job_id=job_001
print("TEST 4: GET /applications?job_id=job_001")
print("-" * 70)
try:
    resp = requests.get(f'{BASE_URL}/applications?job_id=job_001', headers=headers)
    print(f"Status Code: {resp.status_code}")
    data = resp.json()
    print(f"Applications Count: {len(data['applications'])}")
    print(f"Pagination: Page {data['pagination']['page']} of {data['pagination']['pages']}")
    print("\nApplications:")
    print(json.dumps(data['applications'], indent=2))
    print("✅ PASSED\n")
except Exception as e:
    print(f"❌ FAILED: {e}\n")

# Test 5: Test Authentication (should fail)
print("TEST 5: Authentication (missing API key - should fail)")
print("-" * 70)
try:
    resp = requests.get(f'{BASE_URL}/jobs')
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.json()}")
    if resp.status_code == 401:
        print("✅ PASSED - Correctly rejected unauthorized request\n")
    else:
        print("❌ FAILED - Should have returned 401\n")
except Exception as e:
    print(f"❌ FAILED: {e}\n")

# Test 6: Pagination
print("TEST 6: GET /jobs with pagination (page=1, limit=2)")
print("-" * 70)
try:
    resp = requests.get(f'{BASE_URL}/jobs?page=1&limit=2', headers=headers)
    print(f"Status Code: {resp.status_code}")
    data = resp.json()
    print(f"Jobs returned: {len(data['jobs'])}")
    print(f"Pagination: Page {data['pagination']['page']}/{data['pagination']['pages']} (total: {data['pagination']['total']})")
    print("✅ PASSED\n")
except Exception as e:
    print(f"❌ FAILED: {e}\n")

print("=" * 70)
print("ALL TESTS COMPLETE")
print("=" * 70)
