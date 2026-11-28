from fastapi import APIRouter, Depends

from app.dependencies import get_current_user, get_post_service
from app.models import UserModel
from app.schemas import PostCreate, PostResponse, PostsListResponse
from app.services.post_service import PostService

router = APIRouter(tags=['posts'])


@router.post(
    '/users/me/posts',
    response_model=PostResponse,
    status_code=201,
    summary='Создать пост',
)
async def create_post(
    data: PostCreate,
    service: PostService = Depends(get_post_service),
    current: UserModel = Depends(get_current_user),
):
    return await service.create(current.id, data)


@router.get(
    '/posts/slow', response_model=PostsListResponse, summary='N+1 проблема'
)
async def posts_slow(
    service: PostService = Depends(get_post_service),
    current: UserModel = Depends(get_current_user),
):
    return await service.list_posts(optimized=False)


@router.get(
    '/posts/fast',
    response_model=PostsListResponse,
    summary='Оптимизировано selectinload',
)
async def posts_fast(
    service: PostService = Depends(get_post_service),
    current: UserModel = Depends(get_current_user),
):
    return await service.list_posts(optimized=True)
