"""Payment schemas + repository + service + routes."""
import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field

# ─── Schemas ───
class CreatePaymentOrderRequest(BaseModel):
    amount: Decimal = Field(..., gt=0)
    purpose: str = Field(..., pattern="^(VERIFICATION_FEE|CONSULTATION_FEE|SUBSCRIPTION|REPORT_DOWNLOAD|PREMIUM_FEATURE)$")
    description: str | None = Field(None, max_length=500)
    metadata: dict | None = None

class PaymentOrderResponse(BaseModel):
    id: uuid.UUID; user_id: uuid.UUID; amount: Decimal; currency: str
    purpose: str; razorpay_order_id: str | None = None; status: str
    created_at: datetime
    model_config = {"from_attributes": True}

class VerifyPaymentRequest(BaseModel):
    razorpay_order_id: str; razorpay_payment_id: str; razorpay_signature: str

class PaymentHistoryResponse(BaseModel):
    id: uuid.UUID; payment_order_id: uuid.UUID; razorpay_payment_id: str | None = None
    amount: Decimal; method: str | None = None; status: str; created_at: datetime
    model_config = {"from_attributes": True}
