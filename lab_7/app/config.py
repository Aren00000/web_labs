from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = 'Lab 7 Transactions API'
    debug: bool = False
    db_url: str = 'sqlite+aiosqlite:///./data/users.db'
    secret_key: str = 'change-me'
    algorithm: str = 'HS256'
    token_expire_minutes: int = 60
    slow_query_ms: float = 50.0

    model_config = {'env_prefix': 'APP_'}


settings = Settings()
