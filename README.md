# Wiremit Transfer Service

A REST API for managing customer transfers to saved recipients. Built with Python, FastAPI, PostgreSQL, and Docker Compose.

## Features

- Create transfers with automatic fee calculation.
- Validate customers, recipients, and transfer amounts.
- Retrieve individual transfers.
- Cancel pending transfers.
- List customer transfers with optional status filtering.
- PostgreSQL persistence and database constraints.
- Automated tests with pytest.

## Technology Stack

- Python 3.13
- FastAPI
- PostgreSQL 18
- Psycopg 3
- Pydantic Settings
- Docker and Docker Compose
- Pytest and HTTPX

## Engineering Focus

I chose to focus primarily on backend engineering because it aligns with my strengths and interests in Python, API development, and database design.

I prioritised building a well-validated API, enforcing data integrity at the database level, implementing the transfer business rules, and writing automated tests.

I chose FastAPI, PostgreSQL, and Psycopg to demonstrate my understanding of API development and relational database operations, including writing SQL directly rather than relying on an ORM.

With more time, I would strengthen the service with authentication, more comprehensive integration tests, and a frontend for creating and viewing transfers.

## Getting Started

### Prerequisites

- Docker Desktop (Windows) or Docker Engine (Linux).
- Docker Compose.

Python and PostgreSQL do not need to be installed separately when running the application through Docker Compose.

### 1. Clone the repository

```bash
git clone https://github.com/Dexter-Mtetwa/wiremit-transfer-service.git
cd wiremit-transfer-service
```

### 2. Configure environment variables

Create a local environment file from the example:

**Linux:**

```bash
cp .env.example .env
```

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Open `.env` and set a local database password:

```dotenv
DB_PASSWORD=change_me
```

Replace `change_me` with a password of your choice.

### 3. Start the application

Run:

```bash
docker compose up --build -d
```

Docker Compose starts PostgreSQL and the FastAPI application. On the database's first initialization, the schema and sample data are loaded automatically.

### 4. Verify the application

Open the following URL in your browser:

http://localhost:8000/health

Expected response:

```json
{
  "status": "ok"
}
```

Interactive API documentation:

http://localhost:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API and database availability |
| POST | `/transfers` | Create a transfer |
| GET | `/transfers/{id}` | Retrieve a transfer |
| PATCH | `/transfers/{id}/cancel` | Cancel a pending transfer |
| GET | `/customers/{id}/transfers` | List customer transfers |

The customer transfers endpoint accepts an optional `status` query parameter.

Example:

```text
GET /customers/1/transfers?status=PAID
```

### Create a transfer

Request:

```json
{
  "customerId": 1,
  "recipientId": 1,
  "amount": 100
}
```

The API validates the customer, recipient ownership, and transfer amount before saving the transfer.

Successful requests return HTTP `201 Created`.

Invalid requests return HTTP `400 Bad Request` with a descriptive error message.

## Transfer Fee Calculation

The service charges 3% of the transfer amount, subject to a minimum fee of $2.

```text
fee = max(amount * 0.03, 2.00)
total = amount + fee
```

All monetary calculations use Python's `Decimal` type and PostgreSQL `NUMERIC(12, 2)`.

Valid transfer amounts range from $10 to $1,000.

## Database Design

The database contains three tables:

- `customers`: Customer information.
- `recipients`: Saved recipients belonging to customers.
- `transfers`: Transfer records, including amount, fee, total, status, and creation time.

A composite foreign key ensures that a transfer cannot reference another customer's recipient.

Transfer statuses are restricted to:

- `PENDING`
- `PAID`
- `FAILED`
- `CANCELLED`

Sample records are provided in `database/seed.sql`.

Reporting queries are provided in `database/queries.sql`:

1. Pending transfers older than one hour, including customer and recipient names.
2. Total transfer amounts and fees per customer for the current month.
3. Customers who have never sent a transfer.

## Running Tests

The automated tests can be run locally with Python and a PostgreSQL database.

### 1. Start the database

```bash
docker compose up -d db
```

### 2. Configure the local database connection

For local testing, update these values in `.env`:

```dotenv
DB_HOST=localhost
DB_PORT=5435
```

The remaining database credentials should match the values already configured in `.env`.

### 3. Create and activate a virtual environment

**Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 5. Run the tests

```bash
$env:PYTHONPATH="backend"; pytest backend/tests -v
```

For Linux:

```bash
PYTHONPATH=backend pytest backend/tests -v
```

## Continuous Integration

GitHub Actions automatically runs the automated test suite on pushes to the `main` branch and pull requests targeting `main`.

The workflow starts a PostgreSQL service, initializes the database schema and sample data, installs dependencies, and runs the tests.

Workflow configuration: `.github/workflows/tests.yml`.

## Stopping the Application

Stop the containers:

```bash
docker compose down
```

To remove the database volume and reset the database:

```bash
docker compose down -v
```

**Note:** Database initialization scripts only run when PostgreSQL initializes a fresh data directory. Removing the volume deletes the stored database data.

## Future Improvements

- Add authentication and authorization.
- Add pagination to transfer listings.
- Introduce database migrations.
- Add structured logging and monitoring.
- Add idempotency protection for transfer creation.
- Integrate payment processing and asynchronous transfer settlement.
