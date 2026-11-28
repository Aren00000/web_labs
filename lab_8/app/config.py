from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = 'Lab 8 Secure API'
    debug: bool = False
    db_url: str = 'sqlite+aiosqlite:///./data/users.db'
    secret_key: str = 'change-me'
    algorithm: str = 'HS256'
    token_expire_minutes: int = 60
    slow_query_ms: float = 50.0
    cors_origins: str = 'http://localhost,http://localhost:8080'

    model_config = {'env_prefix': 'APP_'}

    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(',')]


settings = Settings()
