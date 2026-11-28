from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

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
