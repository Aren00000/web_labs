import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import UserModel
from app.repositories.post_repository import PostRepository
from app.repositories.transfer_repository import TransferRepository
from app.repositories.user_repository import UserRepository
from app.security import decode_access_token
from app.services.auth_service import AuthService
from app.services.post_service import PostService
from app.services.transfer_service import TransferService
from app.services.user_service import UserService

bearer = HTTPBearer(auto_error=False)


def get_user_repo(session: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(session)


def get_post_repo(session: AsyncSession = Depends(get_db)) -> PostRepository:
    return PostRepository(session)


def get_transfer_repo(
    session: AsyncSession = Depends(get_db),
) -> TransferRepository:
    return TransferRepository(session)


def get_user_service(
    repo: UserRepository = Depends(get_user_repo),
) -> UserService:
    return UserService(repo)


def get_auth_service(
    repo: UserRepository = Depends(get_user_repo),
) -> AuthService:
    return AuthService(repo)


def get_post_service(
    repo: PostRepository = Depends(get_post_repo),
) -> PostService:
    return PostService(repo)


def get_transfer_service(
    repo: TransferRepository = Depends(get_transfer_repo),
    user_repo: UserRepository = Depends(get_user_repo),
) -> TransferService:
    return TransferService(repo, user_repo)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    repo: UserRepository = Depends(get_user_repo),
) -> UserModel:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail='Not authenticated',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    try:
        user_id = decode_access_token(credentials.credentials)
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=401,
            detail='Invalid or expired token',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    user = await repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail='User no longer exists')
    return user
