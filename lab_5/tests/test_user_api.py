from unittest.mock import AsyncMock, MagicMock

import pytest
from app.dependencies import get_user_service
from app.main import app
from app.models import UserModel


class TestUserAPI:
    @pytest.mark.asyncio
    async def test_get_users_empty(self, client):
        mock_service = MagicMock()
        mock_service.get_all = AsyncMock(return_value=[])

        app.dependency_overrides[get_user_service] = lambda: mock_service

        response = await client.get('/users')

        assert response.status_code == 200
        assert response.json() == []

        app.dependency_overrides.clear()

    @pytest.mark.asyncio
    async def test_get_user_by_id(self, client):
        fake_user = UserModel(
            id=1, name='Aren', email='a@a.com', age=20, role='user'
        )
        mock_service = MagicMock()
        mock_service.get_by_id = AsyncMock(return_value=fake_user)

        app.dependency_overrides[get_user_service] = lambda: mock_service

        response = await client.get('/users/1')

        assert response.status_code == 200
        data = response.json()
        assert data['name'] == 'Aren'

        app.dependency_overrides.clear()

    @pytest.mark.asyncio
    async def test_create_user_success(self, client):
        fake_user = UserModel(
            id=1, name='Aren', email='a@a.com', age=20, role='user'
        )
        mock_service = MagicMock()
        mock_service.create = AsyncMock(return_value=fake_user)

        app.dependency_overrides[get_user_service] = lambda: mock_service

        payload = {
            'name': 'Aren',
            'email': 'a@a.com',
            'age': 20,
            'role': 'user',
        }
        response = await client.post('/users', json=payload)

        assert response.status_code == 201
        assert response.json()['id'] == 1

        app.dependency_overrides.clear()

    @pytest.mark.asyncio
    async def test_create_user_validation_error(self, client):
        payload = {'name': 'A', 'email': 'bad', 'age': -1}

        response = await client.post('/users', json=payload)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_delete_user_success(self, client):
        fake_user = UserModel(
            id=1, name='User', email='u@u.com', age=20, role='user'
        )
        mock_service = MagicMock()
        mock_service.delete = AsyncMock(return_value=None)

        app.dependency_overrides[get_user_service] = lambda: mock_service

        response = await client.delete('/users/1')

        assert response.status_code == 204
        mock_service.delete.assert_called_once()

        app.dependency_overrides.clear()
