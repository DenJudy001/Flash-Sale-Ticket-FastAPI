# Flash Sale Ticket FastAPI

## Project Overview
This project is a high-performance backend prototype for handling high-concurrency ticket flash sales. It is built to gracefully handle "Thread Pool Exhaustion" and "Connection Pool Exhaustion" by employing an **Eventual Consistency** model. The system relies on atomic in-memory state dictionary operations for fast ticket stock validation and FastAPI's `BackgroundTasks` to offload actual database writing, ensuring that database I/O does not block the ASGI event loop during traffic spikes.

## Architecture & Directory Structure
The application follows a modular and scalable architecture:

```text
.
├── api/
│   └── routes/      # Contains all API route definitions (endpoints)
├── core/            # Core application configurations, including database connection setup
├── crud/            # Contains CRUD (Create, Read, Update, Delete) database operations
├── models/          # SQLAlchemy ORM models mapping to database tables
├── schemas/         # Pydantic models for request and response payload validation
├── services/        # Any specific business logic or external integrations (if applicable)
├── tests/           # Testing scripts, including load testing setup
├── main.py          # The FastAPI application entry point
└── requirements.txt # Python dependencies
```

## Available APIs
Here are the exposed API endpoints:

- **Root**
  - `GET /` : Returns a welcome message.
- **Users**
  - `POST /users/` : Register a new user.
- **Tickets**
  - `POST /tickets/` : Create a new ticket for an event.
  - `GET /tickets/` : Retrieve the list of available tickets.
- **Orders**
  - `POST /orders/` : Place an order for a ticket. This is the high-concurrency endpoint that immediately returns a `201 Pending` status while processing the transaction in the background. Requires `user_id` as a query parameter.

## Database Schema
The database (SQLite) consists of the following tables:

- **users**
  - `id` (Integer, Primary Key)
  - `username` (String, Unique)
  - `email` (String, Unique)
  - `hashed_password` (String)

- **tickets**
  - `id` (Integer, Primary Key)
  - `event_name` (String)
  - `price` (Float)
  - `stock` (Integer) - *Also tracked in an in-memory dictionary during runtime for speed.*

- **orders**
  - `id` (Integer, Primary Key)
  - `user_id` (Integer, Foreign Key to `users.id`)
  - `ticket_id` (Integer, Foreign Key to `tickets.id`)
  - `status` (String) - Default is "pending". Can be updated to "success" or "failed".
  - `created_at` (DateTime)

## Technology Stack & Libraries
- **Language**: Python 3.x
- **Framework**: FastAPI
- **ASGI Server**: Uvicorn
- **ORM**: SQLAlchemy
- **Database**: SQLite
- **Testing**: Locust (for high-concurrency load testing)

## Project Setup
To set up the project locally, follow these steps:

1. **Clone the repository**:
   ```bash
   git clone <repository_url>
   cd "Flash Ticket FastAPI"
   ```
2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```
3. **Activate the virtual environment**:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`
4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run the Application
To start the FastAPI server with auto-reload enabled:
```bash
uvicorn main:app --reload
```
The server will start running at `http://127.0.0.1:8000`.

## How to Test the Application
To perform load testing and verify concurrency handling, you can use Locust.
1. Make sure the server is running.
2. In a new terminal, run Locust:
   ```bash
   locust -f tests/locustfile.py
   ```
*(Note: Replace `tests/locustfile.py` with your specific testing script if using the custom python concurrency test scripts provided in your project workspace).*
3. Open `http://localhost:8089` in your browser to configure and start the load test (e.g., simulating 500 concurrent users).

## Swagger Documentation Access
FastAPI automatically generates interactive API documentation. You can access it via your browser:
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## System Limitations & Future Enhancements

As a prototype, this API employs an **Eventual Consistency** model where users receive a `201 Pending` status instantly, while database persistence happens via `BackgroundTasks`. Currently, if the background task fails (e.g., due to the final atomic check denying a micro race-condition), the database rejects it, but the user does not receive a real-time failure notification.

Next steps for production readiness:
- Implement a persistent orders table with a default pending status, which background workers will update to success or failed.
- Expose a `GET /orders/{id}` endpoint for frontend polling to check the final async status.
