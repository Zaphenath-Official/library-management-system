
from fastapi import APIRouter, Depends, status

from features.api_gateway.dependencies import get_current_user
from features.api_gateway.schemas.payments import (
    MpesaPaymentInput,
    MpesaPaymentResponse,
)
from features.payments.service import initiate_mpesa_payment


router = APIRouter(
    prefix="/payments",
    tags=["External"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "/mpesa/initiate",
    response_model=MpesaPaymentResponse,
    status_code=status.HTTP_202_ACCEPTED,
    operation_id="initiateMpesaPayment",
)
async def initiate_payment(payment_data: MpesaPaymentInput):
    return await initiate_mpesa_payment(
        fine_id=payment_data.fine_id,
        phone=payment_data.phone,
    )
