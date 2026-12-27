from pathlib import Path

import pytest

from opspilot.config import Settings


def test_token_is_optional(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SOCRATA_APP_TOKEN", raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/app")
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql://localhost/app_test")
    assert Settings(_env_file=None).socrata_app_token is None


def test_compose_database_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in ("POSTGRES_PASSWORD", "DATABASE_URL", "TEST_DATABASE_URL"):
        monkeypatch.delenv(key, raising=False)
    settings = Settings(_env_file=Path(__file__).parents[1] / ".env.example")
    assert settings.postgres_password is not None
    assert settings.database_url.path == "/opspilot"
    assert settings.test_database_url.path == "/opspilot_test"
    for url in (settings.database_url, settings.test_database_url):
        host = url.hosts()[0]
        assert host["port"] == 55432
        assert host["password"] == settings.postgres_password.get_secret_value()
