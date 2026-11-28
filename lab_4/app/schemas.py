from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(..., ge=1, le=150)
    role: str = Field(default='user', pattern='^(admin|user|moderator)$')

    @field_validator('name')
    @classmethod
    def name_no_digits(cls, v: str) -> str:
        if any(c.isdigit() for c in v):
            raise ValueError('Name must not contain digits')
        return v.strip().title()


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=1, le=150)
    role: Optional[str] = Field(None, pattern='^(admin|user|moderator)$')


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int
    role: str

    model_config = {'from_attributes': True}
