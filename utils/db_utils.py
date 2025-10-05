"""Utility helpers for interacting with the metadata Postgres instance."""

from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Generator, Mapping, Optional

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


def build_postgres_uri(
    *,
    user: Optional[str] = None,
    password: Optional[str] = None,
    host: Optional[str] = None,
    port: Optional[int] = None,
    database: Optional[str] = None,
    extras: Optional[Mapping[str, str]] = None,
) -> str:
    """Construct a SQLAlchemy Postgres URI from discrete pieces."""

    user = user or os.getenv("POSTGRES_USER", "airflow")
    password = password or os.getenv("POSTGRES_PASSWORD", "airflow")
    host = host or os.getenv("POSTGRES_HOST", "postgres")
    port = port or int(os.getenv("POSTGRES_PORT", "5432"))
    database = database or os.getenv("POSTGRES_DB", "airflow")

    extras = extras or {}
    extra_kv = "&".join(f"{key}={value}" for key, value in extras.items())
    extra_segment = f"?{extra_kv}" if extra_kv else ""
    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}{extra_segment}"


def get_engine(uri: Optional[str] = None, *, echo: bool = False) -> Engine:
    """Return a SQLAlchemy engine bound to the airflow metadata Postgres."""

    connection_uri = uri or os.getenv("AIRFLOW_DB_URI") or build_postgres_uri()
    return create_engine(connection_uri, echo=echo, future=True)


@contextmanager
def get_connection(uri: Optional[str] = None) -> Generator:
    """Yield a managed SQLAlchemy connection."""

    engine = get_engine(uri)
    with engine.begin() as connection:
        yield connection


def run_query(sql: str, params: Optional[Mapping[str, object]] = None, *, uri: Optional[str] = None) -> None:
    """Execute a write query against Postgres."""

    with get_connection(uri) as connection:
        connection.execute(text(sql), params or {})


def load_dataframe(
    dataframe: pd.DataFrame,
    table_name: str,
    *,
    schema: Optional[str] = None,
    if_exists: str = "append",
    chunksize: Optional[int] = 500,
    uri: Optional[str] = None,
) -> None:
    """Persist a pandas DataFrame into Postgres using COPY semantics when available."""

    engine = get_engine(uri)
    dataframe.to_sql(
        table_name,
        engine,
        schema=schema,
        if_exists=if_exists,
        index=False,
        chunksize=chunksize,
        method="multi",
    )


def fetch_as_dataframe(sql: str, params: Optional[Mapping[str, object]] = None, *, uri: Optional[str] = None) -> pd.DataFrame:
    """Run a SELECT and return the result as a pandas DataFrame."""

    engine = get_engine(uri)
    with engine.connect() as connection:
        return pd.read_sql_query(text(sql), con=connection, params=params or {})
