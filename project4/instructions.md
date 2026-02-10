## Project 4 – IVR System with PostgreSQL, Redis, and Plivo XML

This project is a Flask-based IVR (Interactive Voice Response) service that:

- Handles inbound calls via `/answer`
- Collects keypad input via `/handle-input`
- Stores call sessions in Redis
- Logs call history in PostgreSQL
- Returns Plivo-compatible XML responses

It also includes a helper script to simulate the IVR flow locally without needing real phone calls.

### 1. Prerequisites

- **Python**: 3.9+ (any recent Python 3 is fine)
- **Pip**: Python package manager
- **PostgreSQL** installed and running locally
- **Redis** installed and running locally on the default port (`6379`)

Install the required Python packages (you can use a virtual environment if you prefer):

```bash
pip install flask flask_sqlalchemy redis plivo requests psycopg2-binary
```

Make sure Redis is running:

```bash
redis-server
```

*(On macOS with Homebrew: `brew services start redis` is a convenient way to run it as a service.)*

### 2. Database setup (PostgreSQL)

The app is configured to use this connection string:

```text
postgresql://saqlain.p@localhost:5432/project4_ivr
```

That means:

- **User**: `saqlain.p`
- **Host**: `localhost`
- **Port**: `5432`
- **Database name**: `project4_ivr`

Steps:

1. Create the database (adjust the user if needed):

   ```bash
   createdb project4_ivr
   ```

2. Ensure the user in the URI (`saqlain.p`) has access to that database, or update `app.config["SQLALCHEMY_DATABASE_URI"]` in `app.py` to match your local Postgres credentials.

The `with app.app_context(): db.create_all()` call in `app.py` will automatically create the `call_logs` table on startup.

### 3. Running the IVR Flask server

From inside the `project4` directory:

```bash
cd project4
python app.py
```

The app listens on **port 5003** and exposes:

- `POST /answer` – entrypoint for incoming calls (returns IVR menu XML)
- `POST /handle-input` – handles the pressed digit and returns the appropriate XML
- `GET /call-history/<phone_number>` – returns JSON call history for a given caller number

The IVR logic:

- **Digit 1** → route to Sales (`call_status = "routed_sales"`)
- **Digit 2** → route to Support (`call_status = "routed_support"`)
- **Digit 3** → read the caller ID back to the caller (`call_status = "read_caller_id"`)
- Any other digit → invalid option and redirect back to `/answer`

Session state is cached in Redis under keys `call:<CallUUID>` with a TTL of 30 minutes.

Keep this terminal window running while you test.

### 4. Simulating the IVR flow locally

In a **separate terminal**, from the `project4` directory:

```bash
python test_ivr.py
```

This will:

1. Simulate an incoming call (`POST /answer`) with a fake `CallUUID`
2. Simulate pressing **1** (Sales) for that call
3. Start a new call and simulate pressing **2** (Support)
4. Start a new call and simulate pressing **3** (read caller ID)
5. Start a new call and simulate pressing **9** (invalid input)
6. Fetch call history for the test caller from `GET /call-history/<phone_number>`

The script prints status codes and either XML (for IVR responses) or JSON (for the history endpoint).

### 5. Using a different base URL (optional)

You can point the test script at any base URL (e.g., if you put this behind ngrok or deploy it remotely) by passing the base URL as the first argument:

```bash
python test_ivr.py http://localhost:5003
python test_ivr.py https://your-ngrok-url.ngrok-free.app
```

If you use this in a real Plivo application, configure your Plivo **answer URL** and **fallback URL** to point at your public `/answer` endpoint, and ensure Plivo can reach the `/handle-input` and `/call-history` URLs as needed.

