## Project 1 – Basic Webhook Test Service

This project is a small Flask app that exposes a `/webhook-test` endpoint and a helper script to send a test request.

### 1. Prerequisites

- **Python**: 3.9+ (any recent Python 3 is fine)
- **Pip**: Python package manager

Install the required Python packages (you can do this in a virtual environment if you like):

```bash
pip install flask requests
```

### 2. Running the Flask server

From inside the `project1` directory:

```bash
cd project1
python app.py
```

By default, the app starts on **port 5000** and exposes:

- `GET /health` – simple health check
- `POST /webhook-test` – endpoint that logs the payload and returns a JSON confirmation

Keep this terminal window running while you test.

### 3. Sending a test webhook request

In a **separate terminal**, still from the `project1` directory, run:

```bash
python test_webhook.py
```

This will:

- Send a POST request with a JSON payload to `http://localhost:5000/webhook-test`
- Print the HTTP status code and JSON response from the server

You should see output similar to:

- `Status: 200`
- `Response: {"received": true}`

### 4. Using a public URL (optional – with ngrok)

If you want to test this as a real webhook from an external provider:

1. Start the Flask server as above on port 5000.
2. Start ngrok (or a similar tunneling tool) in another terminal:

   ```bash
   ngrok http 5000
   ```

3. Copy the HTTPS URL that ngrok gives you (e.g. `https://abcd1234.ngrok-free.app`).
4. Configure your webhook provider to send POSTs to:

   - `https://abcd1234.ngrok-free.app/webhook-test`

5. Watch the Flask server terminal; it will log the payload that was received.

To test against the ngrok URL using the helper script, pass the base URL as an argument:

```bash
python test_webhook.py https://abcd1234.ngrok-free.app
```

