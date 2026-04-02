#!/usr/bin/env python3
"""
Debug script to verify the call matching logic
"""

import requests
import json

print("=" * 70)
print("CALL FLOW SIMULATION - CS101 Course")
print("=" * 70)

# Step 1: Teacher initiates call
print("\n1️⃣  TEACHER INITIATES CALL")
print("-" * 70)
print("Teacher: TCH20260126155703319")
print("Course: CS101")
print("")
print("API Call: POST /api/video-call/initiate")
print("Payload:")
call_payload = {
    "initiator_id": "TCH20260126155703319",
    "initiator_type": "teacher",
    "receiver_id": "CS101",  # KEY: Uses courseCode!
    "receiver_type": "student"
}
print(json.dumps(call_payload, indent=2))

try:
    response = requests.post('http://localhost:5000/api/video-call/initiate', json=call_payload)
    result = response.json()
    print("\nResponse:")
    print(json.dumps(result, indent=2))
    if result.get('success'):
        call_id = result.get('call_id')
        print(f"\n✅ Call created with ID: {call_id}")
    else:
        print(f"\n❌ Failed: {result.get('error')}")
except Exception as e:
    print(f"\n❌ Error: {e}")

# Step 2: Student polls for calls
print("\n2️⃣  STUDENT POLLS FOR INCOMING CALLS")
print("-" * 70)
print("Student: STU_XXXXX (actual ID)")
print("Course: CS101")
print("")
print("API Call: GET /api/video-call/pending/CS101/student")
print("(Polls using CS101 as the user ID, not their actual student ID)")

try:
    response = requests.get('http://localhost:5000/api/video-call/pending/CS101/student')
    result = response.json()
    print("\nResponse:")
    print(json.dumps(result, indent=2))
    
    if result.get('success') and result.get('calls'):
        print(f"\n✅ Found {len(result['calls'])} incoming call(s)")
        for call in result['calls']:
            print(f"   - From: {call['initiator_id']} ({call['initiator_type']})")
            print(f"   - Status: {call['status']}")
    else:
        print(f"\n⚠️  No pending calls found")
except Exception as e:
    print(f"\n❌ Error: {e}")

# Step 3: Student accepts call
if call_id:
    print("\n3️⃣  STUDENT ACCEPTS CALL")
    print("-" * 70)
    print(f"Accepting call ID: {call_id}")
    print("")
    print(f"API Call: PUT /api/video-call/{call_id}/accept")
    
    try:
        response = requests.put(f'http://localhost:5000/api/video-call/{call_id}/accept')
        result = response.json()
        print("\nResponse:")
        print(json.dumps(result, indent=2))
        
        if result.get('success'):
            print(f"\n✅ Call accepted - status should be 'active'")
        else:
            print(f"\n❌ Failed: {result.get('error')}")
    except Exception as e:
        print(f"\n❌ Error: {e}")

print("\n" + "=" * 70)
print("If all steps show ✅, the call flow is working correctly!")
print("=" * 70)
