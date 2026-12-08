from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.database import get_db_connection
from app.main import app

client = TestClient(app)


@pytest.fixture
def test_customer():
    """Create temporary customer and recipient records for API tests."""
    email = f"test-{uuid4().hex}@example.com"

    with get_db_connection() as conn:
        customer = conn.execute(
            """
            INSERT INTO customers (first_name, last_name, email)
            VALUES ('Test', 'Customer', %s)
            RETURNING id
            """,
            (email,),
        ).fetchone()

        recipient = conn.execute(
            """
            INSERT INTO recipients (
                customer_id, first_name, last_name,
                account_number, bank_name
            )
            VALUES (%s, 'Test', 'Recipient', '999999', 'Test Bank')
            RETURNING id
            """,
            (customer["id"],),
        ).fetchone()

    yield {
        "customer_id": customer["id"],
        "recipient_id": recipient["id"],
    }

    with get_db_connection() as conn:
        conn.execute(
            "DELETE FROM transfers WHERE customer_id = %s",
            (customer["id"],),
        )
        conn.execute(
            "DELETE FROM recipients WHERE customer_id = %s",
            (customer["id"],),
        )
        conn.execute(
            "DELETE FROM customers WHERE id = %s",
            (customer["id"],),
        )


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_transfer(test_customer):
    response = client.post(
        "/transfers",
        json={
            "customerId": test_customer["customer_id"],
            "recipientId": test_customer["recipient_id"],
            "amount": 100.00,
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["amount"] == 100
    assert data["fee"] == 3
    assert data["total"] == 103
    assert data["status"] == "PENDING"


def test_create_transfer_with_invalid_amount():
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 5.00,
        },
    )

    assert response.status_code == 400


def test_get_nonexistent_transfer():
    response = client.get("/transfers/999999999")

    assert response.status_code == 404