from fastapi import APIRouter, Depends

from app.dependencies import get_current_user, get_user_service
from app.models import UserModel
from app.schemas import ProfileUpdate, UserResponse
from app.services.user_service import UserService

router = APIRouter(prefix='/users', tags=['users'])


@router.get(
    '',
    response_model=list[UserResponse],
    summary='Все пользователи (только с токеном)',
)
async def get_users(
    service: UserService = Depends(get_user_service),
    current: UserModel = Depends(get_current_user),
):
    return await service.get_all()


@router.get(
    '/{user_id}', response_model=UserResponse, summary='Пользователь по ID'
)
async def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current: UserModel = Depends(get_current_user),
):
    return await service.get_by_id(user_id)


@router.put(
    '/me', response_model=UserResponse, summary='Обновить свой профиль'
)
async def update_profile(
    data: ProfileUpdate,
    service: UserService = Depends(get_user_service),
    current: UserModel = Depends(get_current_user),
):
    return await service.update_profile(current, data)


@router.delete(
    '/{user_id}',
    status_code=204,
    summary='Удалить пользователя (только admin)',
)
async def delete_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current: UserModel = Depends(get_current_user),
):
    await service.delete(user_id, current)
