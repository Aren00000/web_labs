import logging

from fastapi import HTTPException

from app.models import UserModel
from app.repositories.user_repository import UserRepository
from app.schemas import ProfileUpdate

logger = logging.getLogger('lab6')


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def get_all(self):
        return await self.repo.get_all()

    async def get_by_id(self, user_id: int):
        if user_id <= 0:
            raise HTTPException(
                status_code=400, detail='User ID must be positive'
            )
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=404, detail=f'User with id={user_id} not found'
            )
        return user

    async def update_profile(self, user: UserModel, data: ProfileUpdate):
        logger.info(f'Service: update profile id={user.id}')
        update_data = data.model_dump(exclude_unset=True)
        return await self.repo.update(user, **update_data)

    async def delete(self, user_id: int, current_user: UserModel):
        if current_user.role != 'admin':
            raise HTTPException(
                status_code=403, detail='Only admin can delete users'
            )
        if user_id <= 0:
            raise HTTPException(
                status_code=400, detail='User ID must be positive'
            )
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=404, detail=f'User with id={user_id} not found'
            )
        await self.repo.delete(user)
        logger.info(
            f'Service: deleted user id={user_id} by admin id={current_user.id}'
        )
