import logging
import time
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, field_validator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('lab3')

app = FastAPI(
    title='Lab 3 Validation API',
    description='API с валидацией, бизнес-правилами и обработкой ошибок',
    version='1.0.0',
)

users_db = []
next_id = 1


class ErrorResponse(BaseModel):
    error: str
    detail: str
    timestamp: float


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.error(
        f'{exc.status_code} - {exc.detail} - {request.method} {request.url.path}'
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            'error': 'HTTP_ERROR',
            'detail': exc.detail,
            'status_code': exc.status_code,
            'timestamp': time.time(),
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.critical(f'500 - {str(exc)} - {request.method} {request.url.path}')
    return JSONResponse(
        status_code=500,
        content={
            'error': 'INTERNAL_SERVER_ERROR',
            'detail': 'Something went wrong on the server',
            'timestamp': time.time(),
        },
    )


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, examples=['Aren'])
    email: EmailStr
    age: int = Field(..., ge=1, le=150, examples=[20])
    role: str = Field(default='user', pattern='^(admin|user|moderator)$')

    @field_validator('name')
    @classmethod
    def name_must_not_contain_digits(cls, v: str) -> str:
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


@app.get(
    '/users',
    response_model=list[UserResponse],
    summary='Получить всех пользователей',
)
def get_users():
    logger.info('GET /users')
    return users_db


@app.get(
    '/users/{user_id}',
    response_model=UserResponse,
    summary='Получить пользователя по ID',
)
def get_user(user_id: int):
    logger.info(f'GET /users/{user_id}')
    if user_id <= 0:
        raise HTTPException(status_code=400, detail='User ID must be positive')
    for user in users_db:
        if user['id'] == user_id:
            return user
    raise HTTPException(
        status_code=404, detail=f'User with id={user_id} not found'
    )


@app.post(
    '/users',
    response_model=UserResponse,
    status_code=201,
    summary='Создать пользователя',
)
def create_user(user: UserCreate):
    global next_id
    logger.info(f'POST /users - {user.email}')

    for existing in users_db:
        if existing['email'] == user.email:
            raise HTTPException(
                status_code=409,
                detail=f'Email {user.email} already registered',
            )

    if user.role == 'admin' and user.age < 18:
        raise HTTPException(
            status_code=422, detail='Admin must be at least 18 years old'
        )

    new_user = {
        'id': next_id,
        'name': user.name,
        'email': user.email,
        'age': user.age,
        'role': user.role,
    }
    users_db.append(new_user)
    next_id += 1
    logger.info(f'Created user id={new_user["id"]}')
    return new_user


@app.put(
    '/users/{user_id}',
    response_model=UserResponse,
    summary='Обновить пользователя полностью',
)
def update_user(user_id: int, user: UserCreate):
    logger.info(f'PUT /users/{user_id}')
    if user_id <= 0:
        raise HTTPException(status_code=400, detail='User ID must be positive')

    for existing in users_db:
        if existing['email'] == user.email and existing['id'] != user_id:
            raise HTTPException(
                status_code=409,
                detail=f'Email {user.email} already registered',
            )

    if user.role == 'admin' and user.age < 18:
        raise HTTPException(
            status_code=422, detail='Admin must be at least 18 years old'
        )

    for i, existing in enumerate(users_db):
        if existing['id'] == user_id:
            users_db[i] = {
                'id': user_id,
                'name': user.name,
                'email': user.email,
                'age': user.age,
                'role': user.role,
            }
            logger.info(f'Updated user id={user_id}')
            return users_db[i]
    raise HTTPException(
        status_code=404, detail=f'User with id={user_id} not found'
    )


@app.patch(
    '/users/{user_id}',
    response_model=UserResponse,
    summary='Частично обновить пользователя',
)
def patch_user(user_id: int, user: UserUpdate):
    logger.info(f'PATCH /users/{user_id}')
    if user_id <= 0:
        raise HTTPException(status_code=400, detail='User ID must be positive')

    for i, existing in enumerate(users_db):
        if existing['id'] == user_id:
            update_data = user.model_dump(exclude_unset=True)

            if 'email' in update_data:
                for other in users_db:
                    if (
                        other['email'] == update_data['email']
                        and other['id'] != user_id
                    ):
                        raise HTTPException(
                            status_code=409,
                            detail=f'Email {update_data["email"]} already registered',
                        )

            if 'role' in update_data and update_data['role'] == 'admin':
                current_age = update_data.get('age', existing['age'])
                if current_age < 18:
                    raise HTTPException(
                        status_code=422,
                        detail='Admin must be at least 18 years old',
                    )

            users_db[i].update(update_data)
            logger.info(f'Patched user id={user_id}')
            return users_db[i]
    raise HTTPException(
        status_code=404, detail=f'User with id={user_id} not found'
    )


@app.delete(
    '/users/{user_id}', status_code=204, summary='Удалить пользователя'
)
def delete_user(user_id: int):
    logger.info(f'DELETE /users/{user_id}')
    if user_id <= 0:
        raise HTTPException(status_code=400, detail='User ID must be positive')
    for i, existing in enumerate(users_db):
        if existing['id'] == user_id:
            if existing['role'] == 'admin':
                admin_count = sum(1 for u in users_db if u['role'] == 'admin')
                if admin_count <= 1:
                    raise HTTPException(
                        status_code=403, detail='Cannot delete the last admin'
                    )
            users_db.pop(i)
            logger.info(f'Deleted user id={user_id}')
            return
    raise HTTPException(
        status_code=404, detail=f'User with id={user_id} not found'
    )
