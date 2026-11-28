import time

from fastapi import APIRouter, Depends
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import UserModel

router = APIRouter(prefix='/debug', tags=['debug'])


@router.get('/explain', summary='План запроса с индексом и без')
async def explain(role: str = 'user', session: AsyncSession = Depends(get_db)):
    without = await session.execute(
        text(
            'EXPLAIN QUERY PLAN SELECT id, name FROM users NOT INDEXED WHERE role = :role'
        ),
        {'role': role},
    )
    with_index = await session.execute(
        text(
            'EXPLAIN QUERY PLAN SELECT id, name FROM users WHERE role = :role'
        ),
        {'role': role},
    )

    start = time.perf_counter()
    for _ in range(50):
        await session.execute(select(UserModel).where(UserModel.role == role))
    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        'without_index': [row[3] for row in without],
        'with_index': [row[3] for row in with_index],
        'iterations': 50,
        'total_time_ms': round(elapsed_ms, 2),
    }
