# Wiremit Transfer Service

A REST API for managing customer transfers to saved recipients. Built with Python, FastAPI, PostgreSQL, and Docker Compose.

## Features

- Create transfers with automatic fee calculation
- Validate customers, recipients, and transfer amounts
- Retrieve individual transfers
- Cancel pending transfers
- List customer transfers with optional status filtering
- PostgreSQL persistence and database constraints
- Automated tests with pytest

## Technology Stack

- Python 3.13
- FastAPI
- PostgreSQL 18
- Psycopg 3
- Pydantic Settings
- Docker and Docker Compose
- Pytest and HTTPX

## Getting Started

### Prerequisites

- Docker
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/Dexter-Mtetwa/wiremit-transfer-service.git
cd wiremit-transfer-service
```

### 2. Configure environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Set a local database password in `.env`.

### 3. Start the application

```bash
docker compose up --build -d
```

Docker Compose starts PostgreSQL and the FastAPI application. On the database's first initialization, the schema and sample data are loaded automatically.

### 4. Verify the application

```bash
curl http://localhost:8000/health
```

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

Reporting queries are provided in `database/queries.sql`.

## Running Tests

Create and activate a Python virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
```

Ensure PostgreSQL is running and the `.env` file points to that database.

Run the tests:

```bash
PYTHONPATH=backend pytest backend/tests -v
```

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