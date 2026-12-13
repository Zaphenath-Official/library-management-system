
from pydantic import BaseModel, Field


class MpesaPaymentInput(BaseModel):
    fine_id: int = Field(alias="fineId", gt=0)
    phone: str = Field(
        pattern=r"^254\d{9}$",
        examples=["254700000000"],
    )

    model_config = {
        "populate_by_name": True
    }


class MpesaPaymentResponse(BaseModel):
    checkout_request_id: str = Field(alias="checkoutRequestId")

    model_config = {
        "populate_by_name": True
    }
