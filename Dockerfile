FROM apache/airflow:3.1.0

USER root

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm -f /tmp/requirements.txt

USER airflow

COPY utils /opt/airflow/utils
COPY dags /opt/airflow/dags
COPY plugins /opt/airflow/plugins
COPY config/airflow.cfg /opt/airflow/airflow.cfg
COPY scripts /opt/airflow/scripts

ENV PYTHONPATH="/opt/airflow/utils:${PYTHONPATH}"
