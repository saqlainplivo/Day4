"""POST fake call data to /log-call and then fetch all logs."""
import sys
import requests

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5001"

fake_calls = [
    {"caller_number": "+1-202-555-0101", "called_number": "+1-415-555-0198", "call_status": "completed"},
    {"caller_number": "+1-303-555-0142", "called_number": "+1-512-555-0177", "call_status": "missed"},
    {"caller_number": "+1-718-555-0163", "called_number": "+1-650-555-0134", "call_status": "busy"},
]

print("--- Inserting call logs ---")
for call in fake_calls:
    resp = requests.post(f"{BASE_URL}/log-call", json=call)
    print(f"  {call['caller_number']} -> {call['called_number']}: {resp.json()}")

print("\n--- Fetching all call logs ---")
resp = requests.get(f"{BASE_URL}/call-logs")
for log in resp.json():
    print(f"  [{log['id']}] {log['caller_number']} -> {log['called_number']} | {log['call_status']} | {log['created_at']}")
