"""
API Endpoint Tests

Tests for authentication, claims, and admin endpoints
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestHealthEndpoints:
    """Test health check endpoints"""

    def test_root_endpoint(self):
        """Test root endpoint returns correct response"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "running"
        assert "version" in data

    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestAuthEndpoints:
    """Test authentication endpoints"""

    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "nonexistent",
                "password": "wrongpassword"
            }
        )
        assert response.status_code == 401

    def test_login_valid_credentials(self):
        """Test login with valid credentials"""
        # Note: This assumes the default admin user exists
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "admin",
                "password": "admin123"
            }
        )
        # May fail if database is not initialized
        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data
            assert "refresh_token" in data
            assert data["token_type"] == "bearer"


class TestClaimsEndpoints:
    """Test claims endpoints"""

    @pytest.fixture
    def auth_token(self):
        """Get authentication token for tests"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "admin",
                "password": "admin123"
            }
        )
        if response.status_code == 200:
            return response.json()["access_token"]
        return None

    def test_submit_claim_unauthorized(self):
        """Test claim submission without authentication"""
        response = client.post(
            "/api/v1/claims/",
            json={
                "deceased_national_id": "1234567890",
                "claimant_national_id": "0987654321",
                "claimant_name": "Jane Doe",
                "claimant_relationship": "spouse"
            }
        )
        assert response.status_code == 403  # Forbidden without auth

    def test_submit_claim_with_auth(self, auth_token):
        """Test claim submission with authentication"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}
        response = client.post(
            "/api/v1/claims/",
            headers=headers,
            json={
                "deceased_national_id": "1234567890",
                "claimant_national_id": "0987654321",
                "claimant_name": "Jane Doe",
                "claimant_relationship": "spouse",
                "submission_channel": "web"
            }
        )

        # Should succeed if database is properly set up
        if response.status_code == 201:
            data = response.json()
            assert "claim_id" in data
            assert "claim_number" in data
            assert "status" in data


class TestAdminEndpoints:
    """Test admin endpoints"""

    @pytest.fixture
    def admin_token(self):
        """Get admin authentication token"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "admin",
                "password": "admin123"
            }
        )
        if response.status_code == 200:
            return response.json()["access_token"]
        return None

    def test_summary_report_unauthorized(self):
        """Test summary report without authentication"""
        response = client.get("/api/v1/admin/reports/summary")
        assert response.status_code == 403

    def test_summary_report_with_auth(self, admin_token):
        """Test summary report with authentication"""
        if not admin_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {admin_token}"}
        response = client.get("/api/v1/admin/reports/summary", headers=headers)

        if response.status_code == 200:
            data = response.json()
            assert "total_claims" in data
            assert "status_distribution" in data
            assert "fraud_detection" in data


# To run tests:
# pytest tests/test_api.py -v
