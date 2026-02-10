"""Test the full session flow: start -> get -> update -> get."""
import sys
import requests

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5002"
CALLER_ID = "caller_42"

print("=== 1. Start session ===")
resp = requests.post(f"{BASE_URL}/start-session/{CALLER_ID}")
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.json()}")

print("\n=== 2. Get session ===")
resp = requests.get(f"{BASE_URL}/get-session/{CALLER_ID}")
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.json()}")

print("\n=== 3. Update session step to 'collect_info' ===")
resp = requests.put(f"{BASE_URL}/update-session/{CALLER_ID}/collect_info")
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.json()}")

print("\n=== 4. Get session (after update) ===")
resp = requests.get(f"{BASE_URL}/get-session/{CALLER_ID}")
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.json()}")

print("\n=== 5. Update session step to 'goodbye' ===")
resp = requests.put(f"{BASE_URL}/update-session/{CALLER_ID}/goodbye")
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.json()}")

print("\n=== 6. Get expired session (non-existent caller) ===")
resp = requests.get(f"{BASE_URL}/get-session/nobody")
print(f"  Status: {resp.status_code}")
print(f"  Response: {resp.json()}")
