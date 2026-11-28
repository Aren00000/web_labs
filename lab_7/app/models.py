from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class UserModel(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    name: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    age: Mapped[int] = mapped_column(Integer)
    role: Mapped[str] = mapped_column(String(20), default='user')
    hashed_password: Mapped[str] = mapped_column(String(128))
    bio: Mapped[str | None] = mapped_column(String(500), nullable=True)
    balance: Mapped[int] = mapped_column(Integer, default=1000)
    version: Mapped[int] = mapped_column(Integer, default=1)


class PostModel(Base):
    __tablename__ = 'posts'

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    title: Mapped[str] = mapped_column(String(100))
    author: Mapped['UserModel'] = relationship(lazy='raise')


class TransferModel(Base):
    __tablename__ = 'transfers'

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    from_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    to_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    amount: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
