"""Test the Vercel deployed endpoints."""
import sys
import requests

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "https://your-project.vercel.app"

print("=== 1. GET /api/health ===")
resp = requests.get(f"{BASE_URL}/api/health")
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.json()}")

print("\n=== 2. POST /api/webhook-test ===")
payload = {"message": "Hello from test script!", "source": "claude-code"}
resp = requests.post(f"{BASE_URL}/api/webhook-test", json=payload)
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.json()}")
