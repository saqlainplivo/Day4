## Project 3 – Session Management Service with Redis

This project is a Flask API that manages simple caller sessions stored in Redis, plus a helper script that walks through the full session lifecycle.

### 1. Prerequisites

- **Python**: 3.9+ (any recent Python 3 is fine)
- **Pip**: Python package manager
- **Redis** installed and running locally on the default port (`6379`)

Install the required Python packages (you can use a virtual environment if you prefer):

```bash
pip install flask redis requests
```

Make sure Redis is running:

```bash
redis-server
```

*(On macOS with Homebrew: `brew services start redis` is a convenient way to run it as a service.)*

### 2. Running the Flask server

From inside the `project3` directory:

```bash
cd project3
python app.py
```

The app listens on **port 5002** and exposes:

- `POST /start-session/<caller_id>` – create a new session for a caller
- `GET /get-session/<caller_id>` – fetch the current session data
- `PUT /update-session/<caller_id>/<step>` – update the `step` field for the session

Sessions are stored in Redis with keys like `session:<caller_id>` and a TTL of **30 minutes**.

Keep this terminal window running while you test.

### 3. Running the end‑to‑end test script

In a **separate terminal**, from the `project3` directory:

```bash
python test_session.py
```

This will:

1. Start a new session: `POST /start-session/caller_42`
2. Fetch the session: `GET /get-session/caller_42`
3. Update the step to `collect_info`: `PUT /update-session/caller_42/collect_info`
4. Fetch the session again to confirm the update
5. Update the step to `goodbye`
6. Try to fetch a non‑existent session, expecting a 404

You’ll see HTTP status codes and JSON responses printed for each step.

### 4. Using a different base URL (optional)

You can point the script at a different base URL by passing it as the first argument:

```bash
python test_session.py http://localhost:5002
python test_session.py https://your-ngrok-url.ngrok-free.app
```

