from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import UserModel


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[UserModel]:
        result = await self.session.execute(select(UserModel))
        return result.scalars().all()

    async def get_by_id(self, user_id: int) -> UserModel | None:
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> UserModel | None:
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        return result.scalar_one_or_none()

    async def create(
        self, name: str, email: str, age: int, role: str
    ) -> UserModel:
        user = UserModel(name=name, email=email, age=age, role=role)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def update(self, user: UserModel, **kwargs) -> UserModel:
        for key, value in kwargs.items():
            setattr(user, key, value)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def delete(self, user: UserModel) -> None:
        await self.session.delete(user)
        await self.session.commit()

    async def count_admins(self) -> int:
        result = await self.session.execute(
            select(UserModel).where(UserModel.role == 'admin')
        )
        return len(result.scalars().all())
