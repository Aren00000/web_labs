import logging

from fastapi import HTTPException

from app.repositories.user_repository import UserRepository
from app.schemas import UserCreate, UserUpdate

logger = logging.getLogger('lab4')


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def get_all(self):
        logger.info('Service: get all users')
        return await self.repo.get_all()

    async def get_by_id(self, user_id: int):
        logger.info(f'Service: get user {user_id}')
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

    async def create(self, data: UserCreate):
        logger.info(f'Service: create user {data.email}')
        existing = await self.repo.get_by_email(data.email)
        if existing:
            raise HTTPException(
                status_code=409,
                detail=f'Email {data.email} already registered',
            )
        if data.role == 'admin' and data.age < 18:
            raise HTTPException(
                status_code=422, detail='Admin must be at least 18 years old'
            )
        user = await self.repo.create(
            name=data.name, email=data.email, age=data.age, role=data.role
        )
        logger.info(f'Service: created user id={user.id}')
        return user

    async def update(self, user_id: int, data: UserCreate):
        logger.info(f'Service: update user {user_id}')
        if user_id <= 0:
            raise HTTPException(
                status_code=400, detail='User ID must be positive'
            )
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=404, detail=f'User with id={user_id} not found'
            )
        existing = await self.repo.get_by_email(data.email)
        if existing and existing.id != user_id:
            raise HTTPException(
                status_code=409,
                detail=f'Email {data.email} already registered',
            )
        if data.role == 'admin' and data.age < 18:
            raise HTTPException(
                status_code=422, detail='Admin must be at least 18 years old'
            )
        return await self.repo.update(
            user,
            name=data.name,
            email=data.email,
            age=data.age,
            role=data.role,
        )

    async def patch(self, user_id: int, data: UserUpdate):
        logger.info(f'Service: patch user {user_id}')
        if user_id <= 0:
            raise HTTPException(
                status_code=400, detail='User ID must be positive'
            )
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=404, detail=f'User with id={user_id} not found'
            )
        update_data = data.model_dump(exclude_unset=True)
        if 'email' in update_data:
            existing = await self.repo.get_by_email(update_data['email'])
            if existing and existing.id != user_id:
                raise HTTPException(
                    status_code=409,
                    detail=f'Email {update_data["email"]} already registered',
                )
        if 'role' in update_data and update_data['role'] == 'admin':
            current_age = update_data.get('age', user.age)
            if current_age < 18:
                raise HTTPException(
                    status_code=422,
                    detail='Admin must be at least 18 years old',
                )
        return await self.repo.update(user, **update_data)

    async def delete(self, user_id: int):
        logger.info(f'Service: delete user {user_id}')
        if user_id <= 0:
            raise HTTPException(
                status_code=400, detail='User ID must be positive'
            )
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=404, detail=f'User with id={user_id} not found'
            )
        if user.role == 'admin':
            admin_count = await self.repo.count_admins()
            if admin_count <= 1:
                raise HTTPException(
                    status_code=403, detail='Cannot delete the last admin'
                )
        await self.repo.delete(user)
        logger.info(f'Service: deleted user id={user_id}')
