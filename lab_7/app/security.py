from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_access_token(user_id: int) -> str:
    payload = {
        'sub': str(user_id),
        'exp': datetime.now(timezone.utc)
        + timedelta(minutes=settings.token_expire_minutes),
    }
    return jwt.encode(
        payload, settings.secret_key, algorithm=settings.algorithm
    )


def decode_access_token(token: str) -> int:
    payload = jwt.decode(
        token, settings.secret_key, algorithms=[settings.algorithm]
    )
    return int(payload['sub'])
