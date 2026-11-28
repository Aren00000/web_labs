import logging
import time

from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

logger = logging.getLogger('lab7')

engine = create_async_engine(settings.db_url, echo=settings.debug)
async_session = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with async_session() as session:
        yield session


@event.listens_for(engine.sync_engine, 'before_cursor_execute')
def before_cursor_execute(
    conn, cursor, statement, parameters, context, executemany
):
    conn.info['query_start'] = time.perf_counter()
    log = conn.info.get('query_log')
    if log is not None:
        log.append(statement)


@event.listens_for(engine.sync_engine, 'after_cursor_execute')
def after_cursor_execute(
    conn, cursor, statement, parameters, context, executemany
):
    start = conn.info.get('query_start')
    if start is None:
        return
    duration_ms = (time.perf_counter() - start) * 1000
    if duration_ms >= settings.slow_query_ms:
        logger.warning(f'SLOW QUERY ({duration_ms:.2f} ms): {statement}')
