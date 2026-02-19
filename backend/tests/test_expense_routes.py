"""Tests for expense API routes (integration)."""
from datetime import date


class TestExpenseRoutes:
    """Test expense CRUD via HTTP endpoints."""

    def test_create_expense(self, client, auth_headers, sample_category):
        response = client.post("/api/expenses", json={
            "amount": 15.99,
            "description": "Bus fare",
            "date": date.today().isoformat(),
            "category_id": sample_category.id,
        }, headers=auth_headers)
        assert response.status_code == 201
        data = response.get_json()
        assert data["amount"] == 15.99
        assert data["description"] == "Bus fare"

    def test_list_expenses(self, client, auth_headers, sample_expense):
        response = client.get("/api/expenses", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_list_expenses_with_category_filter(self, client, auth_headers, sample_expense, sample_category):
        response = client.get(f"/api/expenses?category_id={sample_category.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert all(e["category_id"] == sample_category.id for e in data)

    def test_update_expense(self, client, auth_headers, sample_expense):
        response = client.put(f"/api/expenses/{sample_expense.id}", json={
            "amount": 50.00,
            "description": "Dinner",
            "date": date.today().isoformat(),
        }, headers=auth_headers)
        assert response.status_code == 200
        assert response.get_json()["amount"] == 50.00

    def test_delete_expense(self, client, auth_headers, sample_expense):
        response = client.delete(f"/api/expenses/{sample_expense.id}", headers=auth_headers)
        assert response.status_code == 200

    def test_unauthenticated_request_rejected(self, client):
        response = client.get("/api/expenses")
        assert response.status_code == 401

    def test_create_expense_invalid_amount(self, client, auth_headers):
        response = client.post("/api/expenses", json={
            "amount": -5,
            "description": "Bad",
            "date": date.today().isoformat(),
        }, headers=auth_headers)
        assert response.status_code == 400
