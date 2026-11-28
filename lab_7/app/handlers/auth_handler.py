from fastapi import APIRouter, Depends

from app.dependencies import get_auth_service, get_current_user
from app.models import UserModel
from app.schemas import Token, UserLogin, UserRegister, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix='/auth', tags=['auth'])


@router.post(
    '/register',
    response_model=UserResponse,
    status_code=201,
    summary='Регистрация',
)
async def register(
    data: UserRegister, service: AuthService = Depends(get_auth_service)
):
    return await service.register(data)


@router.post('/login', response_model=Token, summary='Логин, получение JWT')
async def login(
    data: UserLogin, service: AuthService = Depends(get_auth_service)
):
    return await service.login(data)


@router.get('/me', response_model=UserResponse, summary='Текущий пользователь')
async def me(current: UserModel = Depends(get_current_user)):
    return current
