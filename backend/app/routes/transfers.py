from decimal import Decimal

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.database import get_db_connection
from app.services.fee import calculate_fee

router = APIRouter()


# Request model for creating a new transfer
class TransferCreate(BaseModel):
    customerId: int = Field(gt=0)
    recipientId: int = Field(gt=0)
    amount: Decimal = Field(
        ge=Decimal("10.00"),
        le=Decimal("1000.00"),
        max_digits=12,
        decimal_places=2,
    )


# Response model for a transfer
@router.post("/transfers", status_code=status.HTTP_201_CREATED)
def create_transfer(transfer: TransferCreate):
    try:
        with get_db_connection() as conn:
            customer = conn.execute(
                "SELECT id FROM customers WHERE id = %s",
                (transfer.customerId,),
            ).fetchone()

            if not customer:
                raise HTTPException(
                    status_code=400,
                    detail="Customer does not exist",
                )

            recipient = conn.execute(
                """
                SELECT id FROM recipients
                WHERE id = %s AND customer_id = %s
                """,
                (transfer.recipientId, transfer.customerId),
            ).fetchone()

            if not recipient:
                raise HTTPException(
                    status_code=400,
                    detail="Recipient does not belong to this customer",
                )

            fee = calculate_fee(transfer.amount)
            total = transfer.amount + fee

            result = conn.execute(
                """
                INSERT INTO transfers (
                    customer_id, recipient_id, amount, fee, total, status
                )
                VALUES (%s, %s, %s, %s, %s, 'PENDING')
                RETURNING *
                """,
                (
                    transfer.customerId,
                    transfer.recipientId,
                    transfer.amount,
                    fee,
                    total,
                ),
            ).fetchone()

            return result

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not create transfer",
        )


# Get a transfer by ID
@router.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    try:
        with get_db_connection() as conn:
            transfer = conn.execute(
                """
                SELECT *
                FROM transfers
                WHERE id = %s
                """,
                (transfer_id,),
            ).fetchone()

            if not transfer:
                raise HTTPException(
                    status_code=404,
                    detail="Transfer not found",
                )

            return transfer

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve transfer",
        )


# Cancel a transfer by ID
@router.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    try:
        with get_db_connection() as conn:
            transfer = conn.execute(
                """
                SELECT status
                FROM transfers
                WHERE id = %s
                FOR UPDATE
                """,
                (transfer_id,),
            ).fetchone()

            if not transfer:
                raise HTTPException(
                    status_code=404,
                    detail="Transfer not found",
                )

            if transfer["status"] != "PENDING":
                raise HTTPException(
                    status_code=409,
                    detail="Only pending transfers can be cancelled",
                )

            cancelled = conn.execute(
                """
                UPDATE transfers
                SET status = 'CANCELLED'
                WHERE id = %s
                RETURNING *
                """,
                (transfer_id,),
            ).fetchone()

            return cancelled

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not cancel transfer",
        )


# Get all transfers for a specific customer, optionally filtered by status
@router.get("/customers/{customer_id}/transfers")
def get_customer_transfers(
    customer_id: int,
    status: str | None = None,
):
    valid_statuses = {"PENDING", "PAID", "FAILED", "CANCELLED"}

    if status and status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid transfer status",
        )

    try:
        with get_db_connection() as conn:
            customer = conn.execute(
                "SELECT id FROM customers WHERE id = %s",
                (customer_id,),
            ).fetchone()

            if not customer:
                raise HTTPException(
                    status_code=404,
                    detail="Customer not found",
                )

            if status:
                transfers = conn.execute(
                    """
                    SELECT *
                    FROM transfers
                    WHERE customer_id = %s AND status = %s
                    ORDER BY created_at DESC
                    """,
                    (customer_id, status),
                ).fetchall()
            else:
                transfers = conn.execute(
                    """
                    SELECT *
                    FROM transfers
                    WHERE customer_id = %s
                    ORDER BY created_at DESC
                    """,
                    (customer_id,),
                ).fetchall()

            return transfers

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve customer transfers",
        )