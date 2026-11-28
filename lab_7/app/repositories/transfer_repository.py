from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import TransferModel


class TransferRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(
        self, from_id: int, to_id: int, amount: int
    ) -> TransferModel:
        transfer = TransferModel(from_id=from_id, to_id=to_id, amount=amount)
        self.session.add(transfer)
        await self.session.flush()
        await self.session.refresh(transfer)
        return transfer

    async def get_for_user(self, user_id: int) -> list[TransferModel]:
        result = await self.session.execute(
            select(TransferModel).where(
                or_(
                    TransferModel.from_id == user_id,
                    TransferModel.to_id == user_id,
                )
            )
        )
        return result.scalars().all()
