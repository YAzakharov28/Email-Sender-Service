from pathlib import Path

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class PostgresConfig(BaseModel):
    name: str
    user: str
    password: str
    port: int
    host: str

    def _get_postgres_url(self, driver_name: str):
        return URL.create(
            drivername=f"postgresql+{driver_name}",
            username=self.user,
            password=self.password,
            port=self.port,
            host=self.host,
            database=self.name,
        ).render_as_string(hide_password=False)

    @property
    def async_url(self) -> str:
        return self._get_postgres_url("asyncpg")

    @property
    def sync_url(self) -> str:
        return self._get_postgres_url("psycopg2")


class RedisConfig(BaseModel):
    password: str
    host: str
    port: int

    def _get_redis_url(self, db: int) -> str:
        return f"redis://:{self.password}@{self.host}:{self.port}/{db}"

    @property
    def refresh_token_url(self) -> str:
        return self._get_redis_url(0)

    @property
    def broker_url(self) -> str:
        return self._get_redis_url(1)

    @property
    def backend_url(self) -> str:
        return self._get_redis_url(2)

class JWTConfig(BaseModel):
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    refresh_token_expire_days: int


class CookieConfig(BaseModel):
    access_cookie_name: str = "access_token"
    refresh_cookie_name: str = "refresh_token"
    token_cookie_secure: bool = False
    token_cookie_domain: str | None = None


class EmailingConfig(BaseModel):
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_password: str


class Settings(BaseSettings):
    app_name: str = "Email Sender Service"
    temp_dir: Path = BASE_DIR / "temp"
    postgres: PostgresConfig = Field(default_factory=PostgresConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    jwt: JWTConfig = Field(default_factory=JWTConfig)
    cookie: CookieConfig = Field(default_factory=CookieConfig)
    emailing: EmailingConfig = Field(default_factory=EmailingConfig)

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_nested_delimiter="__",
        extra="ignore",
    )


settings = Settings()
