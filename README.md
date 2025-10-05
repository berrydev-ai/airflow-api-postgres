# Airflow API + Postgres Template

This template bootstraps an Apache Airflow 3.1.0 project tuned for API ingestion workloads backed by a PostgreSQL metadata database. It bundles Docker Compose, starter DAGs, database utilities, opinionated linting, and pytest scaffolding so teams can focus on delivering pipelines immediately after creating a project from the GitHub template.

## Prerequisites

- Docker Engine 24+ and Docker Compose plugin
- Make sure the Docker daemon has at least 4 GB of RAM available
- Optional: Python 3.12 with a virtual environment if you prefer to run tooling outside containers

## 1. Create Your Project

1. Click **Use this template** in GitHub and create a new repository.
2. Clone your new repository locally and change into the project root: `git clone <your-repo> && cd <your-repo>/airflow-api-postgres`.
3. Copy environment defaults: `cp .env.example .env`.
4. Generate a Fernet key for Airflow secrets and update `.env`:
   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
5. Replace the placeholder admin password and adjust Postgres credentials if needed.

## 2. Build, Initialise, and Run

```bash
# Build the custom Airflow image with bundled dependencies.
docker compose build

# Run metadata migrations, seed the admin user, and create default connections.
docker compose up airflow-init

# Launch the webserver, scheduler, triggerer, and Postgres.
docker compose up --build -d
```

- Airflow UI: http://localhost:8080 (credentials from `.env`)
- Postgres port: exposed only inside the Compose network by default

Stop services with `docker compose down` or reset state with `docker compose down --volumes`.

## 3. Validate the Stack

Run the included diagnostics once containers are running:

```bash
# List registered DAGs
docker compose exec airflow-webserver airflow dags list

# Smoke test the example DAG without scheduling
docker compose exec airflow-webserver airflow dags test api_to_postgres 2024-01-01

# Execute unit tests for utilities
docker compose exec airflow-webserver pytest
```

## 4. Code Quality Workflow

- Format: `docker compose exec airflow-webserver black dags utils`
- Lint: `docker compose exec airflow-webserver ruff check`
- Test with coverage: `docker compose exec airflow-webserver pytest --cov=utils --cov=dags`

The configuration for Black, Ruff, and Pytest is defined in `pyproject.toml`. Adjust the tooling targets if you add new packages or directories.

## 5. Project Layout

```
config/            Airflow configuration overrides mounted into the container
dags/              DAG modules (includes sample API ingestion DAG)
plugins/           Hooks/operators/macros to extend Airflow behavior
scripts/           Bootstrap scripts executed by airflow-init
tests/             Pytest modules mirroring the source layout
utils/             Shared Python utilities (e.g., Postgres helpers)
docker-compose.yml Local stack definition for Airflow + Postgres
Dockerfile         Custom Airflow image with providers and dev tooling
requirements.txt   Python dependencies baked into the Airflow image
```

## 6. Customising the Template

1. Update `dags/api_to_postgres_dag.py` with your API endpoint and target Postgres table.
2. Extend `utils/db_utils.py` with helper functions for schema management or domain logic.
3. Add provider packages to `requirements.txt` and rerun `docker compose build`.
4. Register new Airflow connections or variables in `scripts/entrypoint.sh` so they exist after `airflow-init`.
5. Add tests under `tests/` that mirror your DAG or utility modules.

## 7. Operational Tips

- Keep `.env` out of version control; distribute secrets through a secure vault or CI/CD system.
- Airflow logs are written to the mounted `logs/` directory—do not commit them.
- If you need database access from the host, add a port mapping to the Postgres service in `docker-compose.yml`.
- For production deployments, migrate the infrastructure definition to your orchestration platform (e.g., Kubernetes) while reusing DAGs, utils, and plugins from this template.

## Next Steps

Replace the sample DAG with your own workflows, add any required providers, and integrate CI to run linting and tests automatically. See `AGENTS.md` for contributor expectations when collaborating on derivatives of this template.
