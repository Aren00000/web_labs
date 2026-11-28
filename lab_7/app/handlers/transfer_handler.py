from fastapi import APIRouter, Depends

from app.dependencies import get_current_user, get_transfer_service
from app.models import UserModel
from app.schemas import TransferCreate, TransferResponse
from app.services.transfer_service import TransferService

router = APIRouter(prefix='/transfers', tags=['transfers'])


@router.post(
    '',
    response_model=TransferResponse,
    status_code=201,
    summary='Перевод (транзакция)',
)
async def transfer(
    data: TransferCreate,
    service: TransferService = Depends(get_transfer_service),
    current: UserModel = Depends(get_current_user),
):
    return await service.transfer(current, data)


@router.get('', response_model=list[TransferResponse], summary='Мои переводы')
async def my_transfers(
    service: TransferService = Depends(get_transfer_service),
    current: UserModel = Depends(get_current_user),
):
    return await service.get_my_transfers(current.id)
