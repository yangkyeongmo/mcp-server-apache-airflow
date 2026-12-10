"""Tests for the dagrun module using pytest framework."""

from unittest.mock import MagicMock, patch

import pytest
from fastmcp.tools import Tool

from src.airflow.dagrun import post_dag_run


class TestDagRunModule:
    """Tests for post_dag_run request bodies."""

    @pytest.fixture
    def mock_dag_run_api(self):
        """Create a mock DAG run API instance."""
        with patch("src.airflow.dagrun.dag_run_api") as mock_api:
            mock_response = MagicMock()
            mock_response.to_dict.return_value = {"dag_run_id": "run1"}
            mock_api.post_dag_run.return_value = mock_response
            yield mock_api

    async def test_post_dag_run_sends_conf(self, mock_dag_run_api):
        await post_dag_run(dag_id="test_dag", dag_run_id="run1", conf={"dry_run": True})

        sent = mock_dag_run_api.post_dag_run.call_args.kwargs["dag_run"]
        assert sent.conf == {"dry_run": True}

    async def test_post_dag_run_without_conf_sends_no_conf_key(self, mock_dag_run_api):
        await post_dag_run(dag_id="test_dag", dag_run_id="run1")

        sent = mock_dag_run_api.post_dag_run.call_args.kwargs["dag_run"]
        assert "conf" not in sent.to_dict()

    def test_post_dag_run_schema_types_conf_as_object(self):
        parameters = Tool.from_function(post_dag_run).parameters
        conf = parameters["properties"]["conf"]
        assert any(branch.get("type") == "object" for branch in conf["anyOf"])
