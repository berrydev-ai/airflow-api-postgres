import pytest

from utils import db_utils


def test_build_postgres_uri_uses_env_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("POSTGRES_USER", "sample")
    monkeypatch.setenv("POSTGRES_PASSWORD", "secret")
    monkeypatch.setenv("POSTGRES_HOST", "postgres")
    monkeypatch.setenv("POSTGRES_PORT", "5433")
    monkeypatch.setenv("POSTGRES_DB", "analytics")

    uri = db_utils.build_postgres_uri()

    assert uri == "postgresql+psycopg2://sample:secret@postgres:5433/analytics"


def test_build_postgres_uri_overrides() -> None:
    uri = db_utils.build_postgres_uri(user="foo", password="bar", host="db", port=6543, database="warehouse")

    assert uri == "postgresql+psycopg2://foo:bar@db:6543/warehouse"


def test_get_engine_uses_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AIRFLOW_DB_URI", "sqlite:///:memory:")

    engine = db_utils.get_engine()

    assert str(engine.url) == "sqlite:///:memory:"
