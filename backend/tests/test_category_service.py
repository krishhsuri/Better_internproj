"""Tests for CategoryService business rules."""
import pytest

from app.services.category_service import CategoryService
from app.errors import ConflictError, BusinessRuleError, NotFoundError


class TestCategoryService:
    """Test category creation, update, and deletion rules."""

    def test_create_category(self, app, sample_user):
        with app.app_context():
            result = CategoryService.create_category(sample_user.id, "Transport", "#6366f1")
            assert result["name"] == "Transport"
            assert result["color"] == "#6366f1"
            assert "id" in result

    def test_create_duplicate_category_raises_conflict(self, app, sample_user, sample_category):
        with app.app_context():
            with pytest.raises(ConflictError, match="already exists"):
                CategoryService.create_category(sample_user.id, "Food")

    def test_list_categories(self, app, sample_user, sample_category):
        with app.app_context():
            cats = CategoryService.list_categories(sample_user.id)
            assert len(cats) >= 1
            assert any(c["name"] == "Food" for c in cats)

    def test_update_category(self, app, sample_user, sample_category):
        with app.app_context():
            result = CategoryService.update_category(sample_user.id, sample_category.id, name="Dining")
            assert result["name"] == "Dining"

    def test_delete_category_without_expenses(self, app, sample_user):
        with app.app_context():
            cat = CategoryService.create_category(sample_user.id, "TempCat")
            CategoryService.delete_category(sample_user.id, cat["id"])
            cats = CategoryService.list_categories(sample_user.id)
            assert not any(c["name"] == "TempCat" for c in cats)

    def test_delete_category_with_expenses_raises_error(self, app, sample_user, sample_expense):
        with app.app_context():
            with pytest.raises(BusinessRuleError, match="Cannot delete"):
                CategoryService.delete_category(sample_user.id, sample_expense.category_id)

    def test_delete_nonexistent_category_raises_not_found(self, app, sample_user):
        with app.app_context():
            with pytest.raises(NotFoundError):
                CategoryService.delete_category(sample_user.id, 99999)
