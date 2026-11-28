import pytest
from app.schemas import UserCreate
from fastapi import HTTPException


class TestUserServiceCreate:
    @pytest.mark.asyncio
    async def test_create_success(self, user_service, mock_repo):
        from app.models import UserModel

        fake_user = UserModel(
            id=1, name='Test', email='t@t.com', age=20, role='user'
        )
        mock_repo.create.return_value = fake_user

        data = UserCreate(name='Test', email='t@t.com', age=20, role='user')
        result = await user_service.create(data)

        assert result.id == 1
        mock_repo.create.assert_called_once_with(
            name='Test', email='t@t.com', age=20, role='user'
        )

    @pytest.mark.asyncio
    async def test_create_duplicate_email(self, user_service, mock_repo):
        from app.models import UserModel

        mock_repo.get_by_email.return_value = UserModel(
            id=1, name='Old', email='t@t.com', age=20, role='user'
        )

        data = UserCreate(name='New', email='t@t.com', age=20, role='user')

        with pytest.raises(HTTPException) as exc_info:
            await user_service.create(data)

        assert exc_info.value.status_code == 409
        assert 'already registered' in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_create_admin_under_18(self, user_service, mock_repo):
        data = UserCreate(name='Kid', email='k@k.com', age=15, role='admin')

        with pytest.raises(HTTPException) as exc_info:
            await user_service.create(data)

        assert exc_info.value.status_code == 422
        assert '18 years old' in exc_info.value.detail


class TestUserServiceDelete:
    @pytest.mark.asyncio
    async def test_delete_last_admin_forbidden(self, user_service, mock_repo):
        from app.models import UserModel

        admin = UserModel(
            id=1, name='Admin', email='a@a.com', age=25, role='admin'
        )
        mock_repo.get_by_id.return_value = admin
        mock_repo.count_admins.return_value = 1

        with pytest.raises(HTTPException) as exc_info:
            await user_service.delete(1)

        assert exc_info.value.status_code == 403
        assert 'last admin' in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_delete_not_found(self, user_service, mock_repo):
        mock_repo.get_by_id.return_value = None

        with pytest.raises(HTTPException) as exc_info:
            await user_service.delete(999)

        assert exc_info.value.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_negative_id(self, user_service, mock_repo):
        with pytest.raises(HTTPException) as exc_info:
            await user_service.delete(-1)

        assert exc_info.value.status_code == 400
