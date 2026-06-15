"""Payment repository."""
import uuid
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from src.modules.payment.model import PaymentOrder, PaymentTransaction


class PaymentOrderRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, order: PaymentOrder) -> PaymentOrder:
        self.db.add(order)
        await self.db.flush()
        await self.db.refresh(order)
        return order

    async def find_by_id(self, order_id: uuid.UUID) -> PaymentOrder | None:
        stmt = select(PaymentOrder).where(PaymentOrder.id == order_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def find_by_razorpay_order_id(self, razorpay_order_id: str) -> PaymentOrder | None:
        stmt = select(PaymentOrder).where(PaymentOrder.razorpay_order_id == razorpay_order_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def find_by_user(self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20) -> list[PaymentOrder]:
        stmt = select(PaymentOrder).where(PaymentOrder.user_id == user_id).order_by(PaymentOrder.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        return list((await self.db.execute(stmt)).scalars().all())

    async def update_status(self, order_id: uuid.UUID, values: dict) -> None:
        stmt = update(PaymentOrder).where(PaymentOrder.id == order_id).values(**values)
        await self.db.execute(stmt)


class PaymentTransactionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, txn: PaymentTransaction) -> PaymentTransaction:
        self.db.add(txn)
        await self.db.flush()
        await self.db.refresh(txn)
        return txn

    async def find_by_order(self, order_id: uuid.UUID) -> list[PaymentTransaction]:
        stmt = select(PaymentTransaction).where(PaymentTransaction.payment_order_id == order_id).order_by(PaymentTransaction.created_at.desc())
        return list((await self.db.execute(stmt)).scalars().all())
