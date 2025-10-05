"""Example DAG that pulls JSON from an API and persists it to Postgres."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
import requests
from airflow.decorators import dag, task

from utils import db_utils

DEFAULT_ARGS = {
    "owner": "data-platform",
    "depends_on_past": False,
    "retries": 1,
}

API_SAMPLE_URL = "https://jsonplaceholder.typicode.com/posts"
TARGET_TABLE = "external_posts"


@dag(
    dag_id="api_to_postgres",
    description="Fetch sample API data and load into the metadata Postgres database",
    default_args=DEFAULT_ARGS,
    schedule_interval="@daily",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["template", "example"],
)
def api_to_postgres() -> None:
    @task(task_id="fetch_api")
    def fetch_api() -> List[Dict[str, Any]]:
        response = requests.get(API_SAMPLE_URL, timeout=30)
        response.raise_for_status()
        return response.json()

    @task(task_id="transform")
    def transform(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        frame = pd.DataFrame(records)
        frame = frame[["id", "userId", "title", "body"]]
        frame.rename(
            columns={"userId": "user_id"},
            inplace=True,
        )
        return frame.to_dict(orient="records")

    @task(task_id="load")
    def load(payload: List[Dict[str, Any]]) -> None:
        frame = pd.DataFrame(payload)
        db_utils.load_dataframe(frame, TARGET_TABLE, if_exists="replace")

    load(transform(fetch_api()))


dag_instance = api_to_postgres()
