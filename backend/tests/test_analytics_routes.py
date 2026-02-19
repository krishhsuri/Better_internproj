"""Tests for analytics API routes (integration)."""
from unittest.mock import patch


class TestAnalyticsRoutes:
    """Test analytics summary and insights endpoints."""

    def test_summary_returns_200(self, client, auth_headers, sample_expense):
        response = client.get("/api/analytics/summary", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert "total_spent" in data
        assert "average_per_day" in data
        assert "by_category" in data
        assert "by_date" in data
        assert data["total_spent"] > 0

    def test_summary_empty_user(self, client, auth_headers):
        """A user with no expenses should still get a valid summary."""
        response = client.get("/api/analytics/summary", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data["total_spent"] == 0

    def test_summary_with_date_filter(self, client, auth_headers, sample_expense):
        response = client.get("/api/analytics/summary?start_date=2020-01-01&end_date=2030-12-31", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data["start_date"] == "2020-01-01"
        assert data["end_date"] == "2030-12-31"

    def test_insights_returns_200(self, client, auth_headers):
        """Insights should return 200 even without data (graceful AI fallback)."""
        response = client.get("/api/analytics/insights", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert "insights" in data

    def test_unauthenticated_summary_rejected(self, client):
        response = client.get("/api/analytics/summary")
        assert response.status_code == 401

    def test_unauthenticated_insights_rejected(self, client):
        response = client.get("/api/analytics/insights")
        assert response.status_code == 401
