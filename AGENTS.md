# Repository Guidelines

## Project Structure & Module Organization
`airflow-api-postgres/` contains the dockerised Airflow stack; treat this folder as the project root. Keep DAG modules inside `dags/` (one DAG per file, minimal top-level code) and shared helpers in `utils/` such as `db_utils.py`. Custom macros, sensors, or operators belong in `plugins/`. Runtime configuration lives in `config/airflow.cfg`, while `scripts/entrypoint.sh` orchestrates container bootstrap. The `logs/` directory is a mounted volume—do not commit its contents.

## Build, Test, and Development Commands
- `docker compose up airflow-init`: seeds the metadata database and creates the initial admin user.
- `docker compose up --build`: launches scheduler, webserver/API, and Postgres with the latest images.
- `docker compose exec airflow-webserver airflow dags list`: confirms Airflow can load every DAG module.
- `docker compose exec airflow-webserver airflow dags trigger api_to_postgres`: runs a manual smoke check against a specific DAG.
Stop services with `docker compose down --volumes` when you need a clean slate.

## Coding Style & Naming Conventions
Target Python 3.12 and follow PEP 8 with 4-space indentation. Format code with `black` and lint using `ruff` (`ruff check dags utils`). Name DAG files and IDs in `snake_case`, and prefer descriptive task IDs like `task_load_orders`. Configuration keys in `.env` should remain uppercase with words separated by underscores.

## Testing Guidelines
Create module-level tests in `airflow-api-postgres/tests/`, mirroring the source path (e.g., `tests/utils/test_db_utils.py`). Name test functions `test_<behavior>` for quick discovery. Run unit suites with `docker compose exec airflow-webserver pytest -q`. For DAG validation, execute `docker compose exec airflow-webserver airflow dags test api_to_postgres 2024-01-01`. Aim for ≥80% coverage using `docker compose exec airflow-webserver pytest --cov=utils --cov=dags` before opening a pull request.

## Commit & Pull Request Guidelines
Write commits using Conventional Commits (`feat:`, `fix:`, `chore:`) and keep messages under 72 characters. Each pull request should describe the change, list validation steps (commands executed), and link any tracked issue. Request review only after local tests pass and include screenshots for UI- or dashboard-facing updates.

## Security & Configuration Tips
Never commit `.env`; use the provided template and store secrets in your local environment. When new connections or variables are required, script their creation via `docker compose exec airflow-webserver airflow connections add`. Rotate credentials routinely and document any required environment changes in the pull request body.
