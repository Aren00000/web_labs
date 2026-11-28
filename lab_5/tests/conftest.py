from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from app.main import app
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService
from httpx import AsyncClient


@pytest.fixture
def mock_repo():
    repo = MagicMock(spec=UserRepository)
    repo.get_all = AsyncMock(return_value=[])
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_email = AsyncMock(return_value=None)
    repo.create = AsyncMock()
    repo.update = AsyncMock()
    repo.delete = AsyncMock()
    repo.count_admins = AsyncMock(return_value=0)
    return repo


@pytest.fixture
def user_service(mock_repo):
    return UserService(repo=mock_repo)


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(app=app, base_url='http://test') as c:
        yield c
