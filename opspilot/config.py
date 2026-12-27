from pydantic import PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Load database URLs and an optional Socrata token."""

    socrata_app_token: SecretStr | None = None
    postgres_password: SecretStr | None = None
    database_url: PostgresDsn
    test_database_url: PostgresDsn

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
    )
