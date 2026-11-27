from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title='Lab 2 CRUD API',
    description='REST API для управления пользователями',
    version='1.0.0',
)

users_db = []
next_id = 1


class UserCreate(BaseModel):
    name: str
    email: str
    age: Optional[int] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: Optional[int]


@app.get(
    '/users',
    response_model=list[UserResponse],
    summary='Получить всех пользователей',
)
def get_users():
    return users_db


@app.get(
    '/users/{user_id}',
    response_model=UserResponse,
    summary='Получить пользователя по ID',
)
def get_user(user_id: int):
    for user in users_db:
        if user['id'] == user_id:
            return user
    raise HTTPException(status_code=404, detail='User not found')


@app.post(
    '/users',
    response_model=UserResponse,
    status_code=201,
    summary='Создать пользователя',
)
def create_user(user: UserCreate):
    global next_id
    new_user = {
        'id': next_id,
        'name': user.name,
        'email': user.email,
        'age': user.age,
    }
    users_db.append(new_user)
    next_id += 1
    return new_user


@app.put(
    '/users/{user_id}',
    response_model=UserResponse,
    summary='Обновить пользователя полностью',
)
def update_user(user_id: int, user: UserCreate):
    for i, existing in enumerate(users_db):
        if existing['id'] == user_id:
            users_db[i] = {
                'id': user_id,
                'name': user.name,
                'email': user.email,
                'age': user.age,
            }
            return users_db[i]
    raise HTTPException(status_code=404, detail='User not found')


@app.patch(
    '/users/{user_id}',
    response_model=UserResponse,
    summary='Частично обновить пользователя',
)
def patch_user(user_id: int, user: UserUpdate):
    for i, existing in enumerate(users_db):
        if existing['id'] == user_id:
            update_data = user.model_dump(exclude_unset=True)
            users_db[i].update(update_data)
            return users_db[i]
    raise HTTPException(status_code=404, detail='User not found')


@app.delete(
    '/users/{user_id}', status_code=204, summary='Удалить пользователя'
)
def delete_user(user_id: int):
    for i, existing in enumerate(users_db):
        if existing['id'] == user_id:
            users_db.pop(i)
            return
    raise HTTPException(status_code=404, detail='User not found')
