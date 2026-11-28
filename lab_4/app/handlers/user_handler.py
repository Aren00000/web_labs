from fastapi import APIRouter, Depends

from app.dependencies import get_user_service
from app.schemas import UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix='/users', tags=['users'])


@router.get(
    '',
    response_model=list[UserResponse],
    summary='Получить всех пользователей',
)
async def get_users(service: UserService = Depends(get_user_service)):
    return await service.get_all()


@router.get(
    '/{user_id}',
    response_model=UserResponse,
    summary='Получить пользователя по ID',
)
async def get_user(
    user_id: int, service: UserService = Depends(get_user_service)
):
    return await service.get_by_id(user_id)


@router.post(
    '',
    response_model=UserResponse,
    status_code=201,
    summary='Создать пользователя',
)
async def create_user(
    data: UserCreate, service: UserService = Depends(get_user_service)
):
    return await service.create(data)


@router.put(
    '/{user_id}',
    response_model=UserResponse,
    summary='Обновить пользователя полностью',
)
async def update_user(
    user_id: int,
    data: UserCreate,
    service: UserService = Depends(get_user_service),
):
    return await service.update(user_id, data)


@router.patch(
    '/{user_id}',
    response_model=UserResponse,
    summary='Частично обновить пользователя',
)
async def patch_user(
    user_id: int,
    data: UserUpdate,
    service: UserService = Depends(get_user_service),
):
    return await service.patch(user_id, data)


@router.delete('/{user_id}', status_code=204, summary='Удалить пользователя')
async def delete_user(
    user_id: int, service: UserService = Depends(get_user_service)
):
    await service.delete(user_id)
