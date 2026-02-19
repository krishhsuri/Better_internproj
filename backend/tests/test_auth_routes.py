"""Tests for auth API routes."""


class TestAuthRoutes:
    """Test registration and login endpoints."""

    def test_register_success(self, client):
        response = client.post("/api/auth/register", json={
            "email": "newuser@example.com",
            "name": "New User",
            "password": "securepass",
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data["user"]["email"] == "newuser@example.com"
        assert "access_token" in data

    def test_register_duplicate_email(self, client, sample_user):
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "name": "Duplicate",
            "password": "password123",
        })
        assert response.status_code == 409

    def test_register_invalid_email(self, client):
        response = client.post("/api/auth/register", json={
            "email": "not-an-email",
            "name": "Bad",
            "password": "password123",
        })
        assert response.status_code == 400

    def test_register_short_password(self, client):
        response = client.post("/api/auth/register", json={
            "email": "short@example.com",
            "name": "Short",
            "password": "12345",
        })
        assert response.status_code == 400

    def test_login_success(self, client, sample_user):
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "password123",
        })
        assert response.status_code == 200
        assert "access_token" in response.get_json()

    def test_login_wrong_password(self, client, sample_user):
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "wrongpass",
        })
        assert response.status_code == 401

    def test_login_nonexistent_email(self, client):
        response = client.post("/api/auth/login", json={
            "email": "nobody@example.com",
            "password": "password123",
        })
        assert response.status_code == 401
