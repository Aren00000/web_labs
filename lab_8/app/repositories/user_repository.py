from sqlalchemy import select, update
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
        self, name: str, email: str, age: int, role: str, hashed_password: str
    ) -> UserModel:
        user = UserModel(
            name=name,
            email=email,
            age=age,
            role=role,
            hashed_password=hashed_password,
        )
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def update_profile_optimistic(
        self, user_id: int, expected_version: int, **data
    ) -> bool:
        result = await self.session.execute(
            update(UserModel)
            .where(
                UserModel.id == user_id, UserModel.version == expected_version
            )
            .values(version=UserModel.version + 1, **data)
        )
        return result.rowcount > 0

    async def debit(self, user_id: int, amount: int) -> bool:
        result = await self.session.execute(
            update(UserModel)
            .where(UserModel.id == user_id, UserModel.balance >= amount)
            .values(balance=UserModel.balance - amount)
        )
        return result.rowcount > 0

    async def credit(self, user_id: int, amount: int) -> bool:
        result = await self.session.execute(
            update(UserModel)
            .where(UserModel.id == user_id)
            .values(balance=UserModel.balance + amount)
        )
        return result.rowcount > 0

    async def delete(self, user: UserModel) -> None:
        await self.session.delete(user)
        await self.session.flush()

    async def search(self, q: str) -> list[UserModel]:
        result = await self.session.execute(
            select(UserModel).where(UserModel.name.ilike(f'%{q}%'))
        )
        return result.scalars().all()
