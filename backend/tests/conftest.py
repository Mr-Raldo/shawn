"""
Shared test configuration, fixtures, and helpers.

IMPORTANT: Environment variables MUST be set before any app module is imported
because `app.config.Settings()` is instantiated at module level.
"""
import os

# ── Set required environment variables before importing any app module ──────
os.environ.setdefault("SUPABASE_URL", "https://test.supabase.co")
os.environ.setdefault("SUPABASE_KEY", "test-anon-key-xxxxxxxxxxxxxxxxxxxxxxxxxxxx")
os.environ.setdefault("SUPABASE_SERVICE_KEY", "test-service-key-xxxxxxxxxxxxxxxxxxxxxxx")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-minimum-32-characters-long-xx")
os.environ.setdefault("MONGODB_URI", "mongodb://localhost:27017")
os.environ.setdefault("MONGODB_DB_NAME", "test_registry")

import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient
from datetime import datetime

from app.auth.jwt_handler import create_access_token, create_refresh_token, hash_password

# ── Shared test user records ─────────────────────────────────────────────────

TEST_USER_ADMIN = {
    "id": "admin-user-uuid-0001",
    "username": "admin",
    "email": "admin@test.com",
    "full_name": "Admin User",
    "role": "admin",
    "is_active": True,
    "hashed_password": hash_password("AdminPass123"),
    "last_login": None,
    "created_at": "2026-01-01T00:00:00",
}

TEST_USER_INVESTIGATOR = {
    "id": "inv-user-uuid-0002",
    "username": "investigator1",
    "email": "inv@test.com",
    "full_name": "Test Investigator",
    "role": "investigator",
    "is_active": True,
    "hashed_password": hash_password("InvPass123"),
    "last_login": None,
    "created_at": "2026-01-01T00:00:00",
}

TEST_USER_OPERATOR = {
    "id": "op-user-uuid-0003",
    "username": "operator1",
    "email": "op@test.com",
    "full_name": "Test Operator",
    "role": "operator",
    "is_active": True,
    "hashed_password": hash_password("OpPass123"),
    "last_login": None,
    "created_at": "2026-01-01T00:00:00",
}

TEST_USER_INACTIVE = {
    "id": "inactive-user-uuid-0004",
    "username": "inactive_user",
    "email": "inactive@test.com",
    "full_name": "Inactive User",
    "role": "operator",
    "is_active": False,
    "hashed_password": hash_password("InactivePass123"),
    "last_login": None,
}

TEST_CLAIM = {
    "id": "claim-uuid-abcdef-001",
    "claim_number": "CLM-20260221-ABCD1234",
    "deceased_national_id": "ID12345678",
    "claimant_national_id": "ID87654321",
    "claimant_name": "Jane Doe",
    "claimant_relationship": "spouse",
    "status": "pending",
    "submission_date": "2026-02-21T10:00:00",
    "submission_channel": "web",
    "final_decision": None,
    "decision_reason": None,
    "device_info": {},
    "location_data": {},
    "created_at": "2026-02-21T10:00:00",
}

TEST_CLAIM_APPROVED = {**TEST_CLAIM, "id": "claim-uuid-approved-002",
    "claim_number": "CLM-20260221-APPR0001",
    "status": "approved", "final_decision": "approved",
    "decision_reason": "Low fraud risk detected.",
}

TEST_RISK_SCORE = {
    "id": "score-uuid-001",
    "claim_id": "claim-uuid-abcdef-001",
    "rule_based_score": 15.0,
    "ai_fraud_score": 10.0,
    "combined_score": 13.0,
    "risk_level": "safe",
}

TEST_AUDIT_LOG = {
    "id": "audit-uuid-001",
    "claim_id": "claim-uuid-abcdef-001",
    "stage": "stage_1_validation",
    "action": "Validation passed",
    "status": "success",
    "timestamp": "2026-02-21T10:00:00",
}

# ── Helper: generate JWT tokens ──────────────────────────────────────────────

def make_token(user: dict) -> str:
    return create_access_token({
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"],
    })


def make_refresh_token(user: dict) -> str:
    return create_refresh_token({
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"],
    })


# ── Helper: build a chainable Supabase mock ──────────────────────────────────

def make_mock_db(data=None, count=None):
    """
    Return a MagicMock that mimics the Supabase fluent query builder.
    All builder methods return `self` so chains resolve to the same
    object; `.execute()` returns a result with `.data` and `.count`.
    """
    db = MagicMock()
    result = MagicMock()
    result.data = data if data is not None else []
    result.count = count if count is not None else len(result.data)

    chain = MagicMock()
    chain.execute.return_value = result

    # Every builder method returns the same chain object
    for method in ("select", "insert", "update", "delete",
                   "eq", "neq", "gte", "lte", "gt", "lt",
                   "range", "order", "limit", "offset"):
        getattr(chain, method).return_value = chain

    db.table.return_value = chain
    return db, chain, result


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def app():
    """
    Provide the FastAPI application with MongoDB startup event mocked.
    Session-scoped so the app is created only once per test run.
    """
    with patch(
        "app.external.mongodb_client.mongodb_client.health_check",
        new_callable=AsyncMock,
        return_value=True,
    ):
        from app.main import app as _app
        return _app


@pytest.fixture
def client(app):
    """Test client for each test (not context-managed so startup events don't run)."""
    return TestClient(app, raise_server_exceptions=True)


# ── Token / header fixtures ───────────────────────────────────────────────────

@pytest.fixture
def admin_token():
    return make_token(TEST_USER_ADMIN)


@pytest.fixture
def investigator_token():
    return make_token(TEST_USER_INVESTIGATOR)


@pytest.fixture
def operator_token():
    return make_token(TEST_USER_OPERATOR)


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def investigator_headers(investigator_token):
    return {"Authorization": f"Bearer {investigator_token}"}


@pytest.fixture
def operator_headers(operator_token):
    return {"Authorization": f"Bearer {operator_token}"}
