import logging

from fastapi import HTTPException

from app.repositories.user_repository import UserRepository
from app.schemas import UserLogin, UserRegister
from app.security import create_access_token, hash_password, verify_password

logger = logging.getLogger('lab7')


class AuthService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def register(self, data: UserRegister):
        logger.info(f'Auth: register {data.email}')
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
        try:
            user = await self.repo.create(
                name=data.name,
                email=data.email,
                age=data.age,
                role=data.role,
                hashed_password=hash_password(data.password),
            )
            await self.repo.session.commit()
            logger.info(f'Auth: registered user id={user.id}')
            return user
        except Exception:
            await self.repo.session.rollback()
            raise

    async def login(self, data: UserLogin):
        logger.info(f'Auth: login attempt {data.email}')
        user = await self.repo.get_by_email(data.email)
        if not user or not verify_password(
            data.password, user.hashed_password
        ):
            raise HTTPException(
                status_code=401, detail='Invalid email or password'
            )
        token = create_access_token(user.id)
        logger.info(f'Auth: login success id={user.id}')
        return {'access_token': token, 'token_type': 'bearer'}
