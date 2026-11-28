from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)
    age: int = Field(..., ge=1, le=150)
    role: str = Field(default='user', pattern='^(admin|user|moderator)$')

    @field_validator('name')
    @classmethod
    def name_no_digits(cls, v: str) -> str:
        if any(c.isdigit() for c in v):
            raise ValueError('Name must not contain digits')
        return v.strip().title()


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class ProfileUpdate(BaseModel):
    version: int = Field(..., ge=1)
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    age: Optional[int] = Field(None, ge=1, le=150)
    bio: Optional[str] = Field(None, max_length=500)

    @field_validator('name')
    @classmethod
    def name_no_digits(cls, v):
        if v is None:
            return v
        if any(c.isdigit() for c in v):
            raise ValueError('Name must not contain digits')
        return v.strip().title()


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int
    role: str
    bio: Optional[str] = None
    balance: int
    version: int

    model_config = {'from_attributes': True}


class PostCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)


class PostResponse(BaseModel):
    id: int
    user_id: int
    title: str

    model_config = {'from_attributes': True}


class PostWithAuthor(BaseModel):
    id: int
    title: str
    author_name: str


class PostsListResponse(BaseModel):
    query_count: int
    items: list[PostWithAuthor]


class TransferCreate(BaseModel):
    to_id: int = Field(..., ge=1)
    amount: int = Field(..., ge=1, le=1000000)


class TransferResponse(BaseModel):
    id: int
    from_id: int
    to_id: int
    amount: int
    created_at: datetime

    model_config = {'from_attributes': True}
