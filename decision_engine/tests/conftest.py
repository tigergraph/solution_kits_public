"""TGCloud pytest harness for Decision Engine golden tests."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
import pyTigerGraph as tg
from dotenv import load_dotenv

load_dotenv()

KIT_ROOT = Path(__file__).resolve().parents[1]


def pytest_addoption(parser):
    parser.addoption("--drop", action="store", default="False")
    parser.addoption(
        "--skip-setup",
        action="store",
        default="True",
        help="If True (default), assume schema/data/queries already installed.",
    )


@pytest.fixture(scope="session")
def graphname():
    return os.getenv("TG_GRAPH") or os.getenv("graphname") or "Decision_Engine"


@pytest.fixture(scope="session")
def tg_conn(graphname):
    host = os.getenv("TG_HOST") or os.getenv("hostName")
    user = os.getenv("TG_USER") or os.getenv("userName") or "tigergraph"
    password = os.getenv("TG_PASSWORD") or os.getenv("password") or ""

    if not host:
        pytest.skip("TG_HOST / hostName not set — skipping live TG tests")

    conn = tg.TigerGraphConnection(
        host=host, graphname=graphname, username=user, password=password
    )
    try:
        secret = conn.createSecret()
        conn.getToken(secret)
    except Exception:
        pass

    yield conn


@pytest.fixture(scope="session")
def model_id():
    return "maintenance_triage_policy"


@pytest.fixture(scope="session")
def version_id():
    return "maintenance_triage_policy_v1"


def run_evaluate(conn, request_id: str, model_id: str, context: dict, event_time: str):
    params = {
        "request_id": request_id,
        "model_id": model_id,
        "context_json": json.dumps(context),
        "event_time": event_time,
        "write_audit": False,  # required param (no default in GSQL for TG compatibility)
    }
    return conn.runInstalledQuery("evaluate_decision", params)


def first_scalar(results, key):
    for block in results:
        if isinstance(block, dict) and key in block:
            return block[key]
    return None
