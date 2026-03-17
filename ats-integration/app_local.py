"""
Flask wrapper for testing the ATS Integration handlers locally.
Acts like AWS Lambda keeping the same handler function signatures.
"""

from flask import Flask, request, jsonify
import json
import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from handler import list_jobs, create_candidate, list_applications

app = Flask(__name__)


def _lambda_to_http_response(lambda_response):
    """Convert Lambda response format to Flask HTTP response."""
    status_code = lambda_response.get('statusCode', 500)
    body = json.loads(lambda_response.get('body', '{}'))
    headers = lambda_response.get('headers', {})
    return jsonify(body), status_code, headers


@app.route('/jobs', methods=['GET'])
def jobs_endpoint():
    """GET /jobs endpoint."""
    # Create mock Lambda event
    event = {
        'queryStringParameters': request.args.to_dict() or None,
        'requestContext': {'http': {'method': 'GET'}}
    }
    context = {}
    
    lambda_response = list_jobs(event, context)
    return _lambda_to_http_response(lambda_response)


@app.route('/candidates', methods=['POST'])
def candidates_endpoint():
    """POST /candidates endpoint."""
    try:
        body_data = request.get_data(as_text=True)
        # Create mock Lambda event
        event = {
            'body': body_data,
            'requestContext': {'http': {'method': 'POST'}}
        }
        context = {}
        
        lambda_response = create_candidate(event, context)
        return _lambda_to_http_response(lambda_response)
    except Exception as e:
        print(f"Error in candidates_endpoint: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/applications', methods=['GET'])
def applications_endpoint():
    """GET /applications endpoint."""
    # Create mock Lambda event
    event = {
        'queryStringParameters': request.args.to_dict() or None,
        'requestContext': {'http': {'method': 'GET'}}
    }
    context = {}
    
    lambda_response = list_applications(event, context)
    return _lambda_to_http_response(lambda_response)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'ok', 'service': 'ats-integration'}), 200


if __name__ == '__main__':
    print("=" * 70)
    print("ATS INTEGRATION SERVICE (Flask Wrapper)")
    print("=" * 70)
    print()
    print("🚀 Starting service on http://localhost:3000")
    print()
    print("Make sure Mock ATS API is running on http://localhost:5000")
    print()
    app.run(host='0.0.0.0', port=3000, debug=False)
