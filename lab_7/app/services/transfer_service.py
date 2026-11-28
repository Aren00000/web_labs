import logging

from fastapi import HTTPException

from app.models import UserModel
from app.repositories.transfer_repository import TransferRepository
from app.repositories.user_repository import UserRepository
from app.schemas import TransferCreate

logger = logging.getLogger('lab7')


class TransferService:
    def __init__(self, repo: TransferRepository, user_repo: UserRepository):
        self.repo = repo
        self.user_repo = user_repo

    async def transfer(self, sender: UserModel, data: TransferCreate):
        if data.to_id == sender.id:
            raise HTTPException(
                status_code=400, detail='Cannot transfer to yourself'
            )
        logger.info(
            f'Transfer: {sender.id} -> {data.to_id} amount={data.amount}'
        )
        try:
            debited = await self.user_repo.debit(sender.id, data.amount)
            if not debited:
                raise HTTPException(
                    status_code=422, detail='Insufficient funds'
                )
            credited = await self.user_repo.credit(data.to_id, data.amount)
            if not credited:
                raise HTTPException(
                    status_code=404,
                    detail=f'User with id={data.to_id} not found',
                )
            record = await self.repo.add(sender.id, data.to_id, data.amount)
            await self.repo.session.commit()
            logger.info(f'Transfer: committed id={record.id}')
            return record
        except Exception:
            await self.repo.session.rollback()
            logger.warning('Transfer: rolled back')
            raise

    async def get_my_transfers(self, user_id: int):
        return await self.repo.get_for_user(user_id)
