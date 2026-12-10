from functools import lru_cache
from urllib.parse import unquote, urlparse
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "NEXUS CONTROL ULTIMATE"
    APP_ENV: str = "development"
    APP_SECRET: str = "insecure-dev-secret-change-me"

    # Database - MariaDB
    DATABASE_URL: str = "mysql+asyncmy://"
    DB_DRIVER: str = "mysql+asyncmy"
    DB_USER: str | None = None
    DB_PASSWORD: str | None = None
    DB_HOST: str | None = None
    DB_PORT: int = 3306
    DB_NAME: str | None = None

    # Authentication / JWT
    JWT_SECRET: str = "insecure-dev-jwt-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Telegram
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_ADMIN_ID: int = 0

    # Server
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000
    PUBLIC_BASE_URL: str = "http://localhost:8000"
    WEBSOCKET_URL: str = "ws://localhost:8000"

    # Upload
    MAX_UPLOAD_SIZE_MB: int = 50

    # Security
    RATE_LIMIT_PER_MINUTE: int = 60

    # Device
    DEVICE_HEARTBEAT_TIMEOUT_SECONDS: int = 90

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    def build_database_url(self) -> URL:
        """Membuat objek SQLAlchemy URL secara aman agar '@' pada password tidak merusak host."""
        if self.DB_USER and self.DB_HOST and self.DB_NAME:
            return URL.create(
                drivername=self.DB_DRIVER,
                username=self.DB_USER,
                password=self.DB_PASSWORD or "",
                host=self.DB_HOST,
                port=self.DB_PORT,
                database=self.DB_NAME,
            )

        raw_url = (self.DATABASE_URL or "").strip()
        if "://" not in raw_url:
            raise ValueError("Format DATABASE_URL tidak valid.")

        driver_part, rest = raw_url.split("://", 1)
        if "@" not in rest:
            parsed = urlparse(f"mysql://{rest}")
            return URL.create(
                drivername=driver_part,
                username=unquote(parsed.username or ""),
                password=unquote(parsed.password or ""),
                host=parsed.hostname or "localhost",
                port=parsed.port or 3306,
                database=(parsed.path or "").lstrip("/") or None,
            )

        userinfo, host_and_path = rest.rsplit("@", 1)
        if ":" in userinfo:
            username, password = userinfo.split(":", 1)
        else:
            username, password = userinfo, ""

        host_part, _, db_part = host_and_path.partition("/")
        if ":" in host_part:
            host, port_str = host_part.rsplit(":", 1)
            port = int(port_str)
        else:
            host, port = host_part, 3306

        return URL.create(
            drivername=driver_part,
            username=unquote(username),
            password=unquote(password),
            host=host,
            port=port,
            database=db_part or None,
        )

    @property
    def sqlalchemy_database_url(self) -> URL:
        return self.build_database_url()


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
