#!/usr/bin/env bash
set -euo pipefail

# Ensure database schema is up-to-date.
airflow db migrate

airflow users create \
  --username "${_AIRFLOW_WWW_USER_USERNAME:-admin}" \
  --password "${_AIRFLOW_WWW_USER_PASSWORD:-admin}" \
  --email "${_AIRFLOW_WWW_USER_EMAIL:-admin@example.com}" \
  --firstname "${_AIRFLOW_WWW_USER_FIRSTNAME:-Airflow}" \
  --lastname "${_AIRFLOW_WWW_USER_LASTNAME:-Admin}" \
  --role Admin \
  || echo "Admin user already exists"

POSTGRES_URI="postgresql+psycopg2://${POSTGRES_USER:-airflow}:${POSTGRES_PASSWORD:-airflow}@postgres/${POSTGRES_DB:-airflow}"

if ! airflow connections get postgres_default >/dev/null 2>&1; then
  airflow connections add postgres_default --conn-uri "${POSTGRES_URI}"
fi

if ! airflow variables get api_base_url >/dev/null 2>&1; then
  airflow variables set api_base_url "https://example.org/api"
fi

exec /entrypoint airflow version
