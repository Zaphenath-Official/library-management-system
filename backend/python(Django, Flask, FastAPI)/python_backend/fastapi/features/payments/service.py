
from uuid import uuid4

from features.mock_data.repository import payments, generate_id


async def initiate_mpesa_payment(fine_id: int, phone: str):
    """
    Simulate an M-Pesa payment request.

    No real payment is initiated and no money is transferred.
    """

    checkout_request_id = f"MOCK-{uuid4().hex[:12].upper()}"

    payment_id = generate_id("payment")

    payments[payment_id] = {
        "id": payment_id,
        "fine_id": fine_id,
        "phone": phone,
        "checkout_request_id": checkout_request_id,
        "status": "pending",
        "provider": "mock",
    }

    return {
        "checkoutRequestId": checkout_request_id
    }
