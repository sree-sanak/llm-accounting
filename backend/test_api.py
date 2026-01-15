"""Test script for the AI Gateway API."""

import requests
import json

BASE_URL = "http://localhost:8000"

# Test 1: Execute an AI call
print("=" * 60)
print("Test 1: Execute AI Call")
print("=" * 60)

request_data = {
    "customer_id": "cust_alpha",
    "workflow_name": "support_ticket_autopilot",
    "task_name": "classify_intent",
    "provider": "openai",
    "model": "gpt-4-turbo-mini",
    "messages": [
        {
            "role": "user",
            "content": "I was charged twice on my last invoice. Can you help me get a refund?"
        }
    ],
    "metadata": {
        "feature": "auto_reply",
        "environment": "demo"
    }
}

response = requests.post(f"{BASE_URL}/v1/ai", json=request_data)
print(f"Status: {response.status_code}")
result = response.json()
print(json.dumps(result, indent=2))

# Save IDs for later tests
receipt_id = result.get('receipt_id')
job_id = result.get('request_id')  # We'll need to extract this differently

print("\n" + "=" * 60)
print("Test 2: Get Receipts")
print("=" * 60)

response = requests.get(f"{BASE_URL}/v1/receipts")
print(f"Status: {response.status_code}")
receipts = response.json()
print(f"Total receipts: {len(receipts)}")
if receipts:
    print("First receipt:")
    print(json.dumps(receipts[0], indent=2))

print("\n" + "=" * 60)
print("Test 3: Verify Receipt")
print("=" * 60)

if receipt_id:
    response = requests.post(f"{BASE_URL}/v1/receipts/{receipt_id}/verify")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

print("\n" + "=" * 60)
print("Test 4: Get Analytics Summary by Provider")
print("=" * 60)

response = requests.get(f"{BASE_URL}/v1/analytics/summary", params={"group_by": "provider"})
print(f"Status: {response.status_code}")
print(json.dumps(response.json(), indent=2))

print("\n" + "=" * 60)
print("All tests completed!")
print("=" * 60)
