"""Simulate the IVR flow locally without needing a real phone call."""
import sys
import requests

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5003"
FAKE_UUID = "test-call-uuid-001"
FAKE_CALLER = "+14155550100"
FAKE_CALLED = "+18005550199"


def test(label, method, url, params=None):
    print(f"\n{'='*50}")
    print(f"  {label}")
    print(f"{'='*50}")
    if method == "GET":
        resp = requests.get(url, params=params)
    else:
        resp = requests.post(url, data=params)
    print(f"  Status: {resp.status_code}")
    content_type = resp.headers.get("Content-Type", "")
    if "xml" in content_type:
        print(f"  XML Response:\n{resp.text}")
    else:
        print(f"  JSON Response: {resp.json()}")
    return resp


# 1. Simulate incoming call -> /answer
test("1. Incoming call -> /answer", "POST", f"{BASE_URL}/answer", {
    "From": FAKE_CALLER,
    "To": FAKE_CALLED,
    "CallUUID": FAKE_UUID,
})

# 2. Press 1 -> Sales
test("2. Press 1 -> Sales", "POST", f"{BASE_URL}/handle-input", {
    "Digits": "1",
    "CallUUID": FAKE_UUID,
    "From": FAKE_CALLER,
})

# 3. New call, press 2 -> Support
FAKE_UUID_2 = "test-call-uuid-002"
test("3. New call -> /answer", "POST", f"{BASE_URL}/answer", {
    "From": FAKE_CALLER,
    "To": FAKE_CALLED,
    "CallUUID": FAKE_UUID_2,
})
test("3. Press 2 -> Support", "POST", f"{BASE_URL}/handle-input", {
    "Digits": "2",
    "CallUUID": FAKE_UUID_2,
    "From": FAKE_CALLER,
})

# 4. New call, press 3 -> Read caller ID
FAKE_UUID_3 = "test-call-uuid-003"
test("4. New call -> /answer", "POST", f"{BASE_URL}/answer", {
    "From": FAKE_CALLER,
    "To": FAKE_CALLED,
    "CallUUID": FAKE_UUID_3,
})
test("4. Press 3 -> Read caller ID", "POST", f"{BASE_URL}/handle-input", {
    "Digits": "3",
    "CallUUID": FAKE_UUID_3,
    "From": FAKE_CALLER,
})

# 5. New call, press 9 -> Invalid input
FAKE_UUID_4 = "test-call-uuid-004"
test("5. New call -> /answer", "POST", f"{BASE_URL}/answer", {
    "From": FAKE_CALLER,
    "To": FAKE_CALLED,
    "CallUUID": FAKE_UUID_4,
})
test("5. Press 9 -> Invalid input", "POST", f"{BASE_URL}/handle-input", {
    "Digits": "9",
    "CallUUID": FAKE_UUID_4,
    "From": FAKE_CALLER,
})

# 6. Check call history
test("6. Call history for " + FAKE_CALLER, "GET", f"{BASE_URL}/call-history/{FAKE_CALLER}")
