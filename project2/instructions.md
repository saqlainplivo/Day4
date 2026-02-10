## Project 2 – Call Log API with PostgreSQL

This project is a Flask + SQLAlchemy API that stores call logs in PostgreSQL and provides endpoints to insert and list them, plus a helper script to exercise the API.

### 1. Prerequisites

- **Python**: 3.9+ (any recent Python 3 is fine)
- **Pip**: Python package manager
- **PostgreSQL** installed and running locally

Install the required Python packages (you can use a virtual environment if you prefer):

```bash
pip install flask flask_sqlalchemy requests psycopg2-binary
```

### 2. Database setup

The app is configured to use this connection string:

```text
postgresql://saqlain.p@localhost:5432/project2_calllog
```

That means:

- **User**: `saqlain.p`
- **Host**: `localhost`
- **Port**: `5432`
- **Database name**: `project2_calllog`

Steps:

1. Create the database (adjust the user if needed):

   ```bash
   createdb project2_calllog
   ```

2. Make sure the user in the URI (`saqlain.p`) has access to that database, or update `app.config["SQLALCHEMY_DATABASE_URI"]` in `app.py` to match your local Postgres credentials.

The `with app.app_context(): db.create_all()` call in `app.py` will automatically create the `call_logs` table when the app starts.

### 3. Running the Flask server

From inside the `project2` directory:

```bash
cd project2
python app.py
```

The app listens on **port 5001** and exposes:

- `POST /log-call` – create a new call log (JSON body)
- `GET /call-logs` – list all call logs (most recent first)

Keep this terminal window running while you test.

### 4. Testing the API with the helper script

In a **separate terminal**, from the `project2` directory:

```bash
python test_calls.py
```

This will:

- POST several fake call records to `http://localhost:5001/log-call`
- Fetch all logs from `http://localhost:5001/call-logs`
- Print the responses to the console

You should see output showing each inserted call and then a list of all stored logs.

#### Testing against a different base URL (optional)

If you run the app on a different host/port or behind a tunnel (for example, an ngrok URL), pass the base URL as the first argument:

```bash
python test_calls.py http://localhost:5001
python test_calls.py https://your-ngrok-url.ngrok-free.app
```

