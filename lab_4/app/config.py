from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = 'Lab 4 API'
    debug: bool = False
    db_url: str = 'sqlite+aiosqlite:///./users.db'

    model_config = {'env_prefix': 'APP_'}


settings = Settings()
