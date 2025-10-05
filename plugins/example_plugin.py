"""Example placeholder plugin for custom sensors/operators."""

from __future__ import annotations

from airflow.plugins_manager import AirflowPlugin


class ExampleAirflowPlugin(AirflowPlugin):
    name = "example_plugin"
    operators = []
    hooks = []
    executors = []
    macros = []
    flask_blueprints = []
    appbuilder_views = []
    appbuilder_menu_items = []
