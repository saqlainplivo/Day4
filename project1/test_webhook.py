"""Send a POST request to the ngrok webhook-test endpoint."""
import sys
import requests

NGROK_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5000"

payload = {"message": "Hello from test script!", "source": "claude-code"}

resp = requests.post(f"{NGROK_URL}/webhook-test", json=payload)
print(f"Status: {resp.status_code}")
print(f"Response: {resp.json()}")
