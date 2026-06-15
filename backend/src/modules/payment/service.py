"""Payment service."""
import hashlib, hmac, uuid
from sqlalchemy.ext.asyncio import AsyncSession
from src.config.settings import settings
from src.core.exceptions import NotFoundException, ValidationException
from src.core.logger import logger
from src.modules.payment.model import PaymentOrder, PaymentTransaction
from src.modules.payment.repository import PaymentOrderRepository, PaymentTransactionRepository
from src.modules.payment.schema import *


class PaymentService:
    def __init__(self, db: AsyncSession) -> None:
        self.order_repo = PaymentOrderRepository(db)
        self.txn_repo = PaymentTransactionRepository(db)
        self.db = db

    async def create_order(self, user_id: uuid.UUID, data: CreatePaymentOrderRequest) -> PaymentOrderResponse:
        # TODO: Create Razorpay order via integration
        # from src.integrations.razorpay.client import create_razorpay_order
        # rz_order = await create_razorpay_order(amount_paise=int(data.amount * 100), currency="INR")
        rz_order_id = f"order_dev_{uuid.uuid4().hex[:16]}"

        order = PaymentOrder(user_id=user_id, amount=data.amount, purpose=data.purpose, description=data.description, razorpay_order_id=rz_order_id, status="CREATED", metadata_=data.metadata)
        order = await self.order_repo.create(order)
        logger.info("Payment order created", order_id=str(order.id), amount=str(data.amount))
        return PaymentOrderResponse.model_validate(order)

    async def verify_payment(self, user_id: uuid.UUID, data: VerifyPaymentRequest) -> PaymentOrderResponse:
        order = await self.order_repo.find_by_razorpay_order_id(data.razorpay_order_id)
        if order is None or order.user_id != user_id:
            raise NotFoundException("Payment order not found")

        # Verify Razorpay signature
        if not self._verify_signature(data.razorpay_order_id, data.razorpay_payment_id, data.razorpay_signature):
            txn = PaymentTransaction(payment_order_id=order.id, razorpay_payment_id=data.razorpay_payment_id, amount=order.amount, status="FAILED", error_code="SIGNATURE_MISMATCH", error_description="Payment signature verification failed")
            await self.txn_repo.create(txn)
            await self.order_repo.update_status(order.id, {"status": "FAILED"})
            raise ValidationException("Payment signature verification failed")

        txn = PaymentTransaction(payment_order_id=order.id, razorpay_payment_id=data.razorpay_payment_id, razorpay_signature=data.razorpay_signature, amount=order.amount, status="CAPTURED")
        await self.txn_repo.create(txn)
        await self.order_repo.update_status(order.id, {"status": "CAPTURED"})
        order.status = "CAPTURED"
        logger.info("Payment verified", order_id=str(order.id), rz_payment_id=data.razorpay_payment_id)
        return PaymentOrderResponse.model_validate(order)

    async def list_payments(self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20) -> list[PaymentOrderResponse]:
        orders = await self.order_repo.find_by_user(user_id, page=page, page_size=page_size)
        return [PaymentOrderResponse.model_validate(o) for o in orders]

    async def get_payment(self, order_id: uuid.UUID, user_id: uuid.UUID) -> PaymentOrderResponse:
        order = await self.order_repo.find_by_id(order_id)
        if order is None or order.user_id != user_id:
            raise NotFoundException("Payment order not found")
        return PaymentOrderResponse.model_validate(order)

    def _verify_signature(self, order_id: str, payment_id: str, signature: str) -> bool:
        if settings.DEBUG:
            return True  # Skip in dev
        msg = f"{order_id}|{payment_id}"
        expected = hmac.new(settings.RAZORPAY_KEY_SECRET.encode(), msg.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
