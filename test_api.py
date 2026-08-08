#!/usr/bin/env python3
import urllib.request
import json
import sys

# Force UTF-8 output
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Test 1: Health endpoint
print("=" * 50)
print("Test 1: Health Endpoint")
print("=" * 50)
try:
    r = urllib.request.urlopen('http://localhost:8000/api/health')
    data = json.loads(r.read().decode())
    print("[OK] Health endpoint works")
    print(json.dumps(data, indent=2))
except Exception as e:
    print(f"[FAIL] Health endpoint failed: {e}")

# Test 2: Candidate endpoint
print("\n" + "=" * 50)
print("Test 2: Candidate Endpoint")
print("=" * 50)
try:
    r = urllib.request.urlopen('http://localhost:8000/api/candidate')
    data = json.loads(r.read().decode())
    print("[OK] Candidate endpoint works")
    print(f"  Name: {data.get('name')}")
    print(f"  Current Title: {data.get('current_title')}")
    print(f"  Years Experience: {data.get('years_experience')}")
except Exception as e:
    print(f"[FAIL] Candidate endpoint failed: {e}")

# Test 3: Job analysis endpoint
print("\n" + "=" * 50)
print("Test 3: Job Analysis Endpoint")
print("=" * 50)
job_payload = {
    "company": "Example Corp",
    "title": "Staff Data Engineer",
    "location": "Hyderabad",
    "url": "https://example.com/job",
    "description": "We need a Staff Data Engineer with 10+ years of experience in Python, Spark, AWS, Snowflake and data architecture. Must have experience leading teams."
}

try:
    data = json.dumps(job_payload).encode()
    req = urllib.request.Request(
        'http://localhost:8000/api/jobs/analyze',
        data=data,
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    r = urllib.request.urlopen(req)
    result = json.loads(r.read().decode())
    print("[OK] Job analysis endpoint works")
    print(f"  Match Score: {result.get('match_score')}")
    print(f"  Recommendation: {result.get('recommendation')}")
except urllib.error.HTTPError as e:
    error_body = e.read().decode()
    print(f"[FAIL] Job analysis endpoint failed: {e.code}")
    print(f"  Error details: {error_body}")
except Exception as e:
    print(f"[FAIL] Job analysis endpoint failed: {e}")

# Test 4: List jobs endpoint
print("\n" + "=" * 50)
print("Test 4: List Jobs Endpoint")
print("=" * 50)
try:
    r = urllib.request.urlopen('http://localhost:8000/api/jobs')
    data = json.loads(r.read().decode())
    print("[OK] List jobs endpoint works")
    print(f"  Total jobs: {len(data)}")
except Exception as e:
    print(f"[FAIL] List jobs endpoint failed: {e}")

print("\n" + "=" * 50)
print("Test Summary")
print("=" * 50)
