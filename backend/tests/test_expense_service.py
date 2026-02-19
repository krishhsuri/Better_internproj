"""Tests for ExpenseService business rules."""
import pytest
from decimal import Decimal
from datetime import date, timedelta

from app.services.expense_service import ExpenseService
from app.errors import AppError, NotFoundError


class TestExpenseService:
    """Test expense creation, validation, and CRUD."""

    def test_create_expense(self, app, sample_user, sample_category):
        with app.app_context():
            result = ExpenseService.create_expense(
                user_id=sample_user.id,
                amount=Decimal("12.99"),
                description="Coffee",
                expense_date=date.today(),
                category_id=sample_category.id,
            )
            assert result["amount"] == 12.99
            assert result["description"] == "Coffee"
            assert result["category_name"] == "Food"

    def test_create_expense_without_category(self, app, sample_user):
        with app.app_context():
            result = ExpenseService.create_expense(
                user_id=sample_user.id,
                amount=Decimal("5.00"),
                description="Snack",
                expense_date=date.today(),
            )
            assert result["category_id"] is None
            assert result["category_name"] is None

    def test_amount_must_be_positive(self, app, sample_user):
        with app.app_context():
            with pytest.raises(AppError, match="greater than zero"):
                ExpenseService.create_expense(
                    user_id=sample_user.id,
                    amount=Decimal("-5.00"),
                    description="Invalid",
                    expense_date=date.today(),
                )

    def test_zero_amount_rejected(self, app, sample_user):
        with app.app_context():
            with pytest.raises(AppError, match="greater than zero"):
                ExpenseService.create_expense(
                    user_id=sample_user.id,
                    amount=Decimal("0"),
                    description="Zero",
                    expense_date=date.today(),
                )

    def test_future_date_rejected(self, app, sample_user):
        with app.app_context():
            future = date.today() + timedelta(days=5)
            with pytest.raises(AppError, match="future"):
                ExpenseService.create_expense(
                    user_id=sample_user.id,
                    amount=Decimal("10.00"),
                    description="Future expense",
                    expense_date=future,
                )

    def test_invalid_category_rejected(self, app, sample_user):
        with app.app_context():
            with pytest.raises(NotFoundError, match="Category not found"):
                ExpenseService.create_expense(
                    user_id=sample_user.id,
                    amount=Decimal("10.00"),
                    description="Bad cat",
                    expense_date=date.today(),
                    category_id=99999,
                )

    def test_list_expenses(self, app, sample_user, sample_expense):
        with app.app_context():
            expenses = ExpenseService.list_expenses(sample_user.id)
            assert len(expenses) >= 1

    def test_update_expense(self, app, sample_user, sample_expense):
        with app.app_context():
            result = ExpenseService.update_expense(
                user_id=sample_user.id,
                expense_id=sample_expense.id,
                amount=Decimal("30.00"),
            )
            assert result["amount"] == 30.00

    def test_delete_expense(self, app, sample_user, sample_expense):
        with app.app_context():
            ExpenseService.delete_expense(sample_user.id, sample_expense.id)
            expenses = ExpenseService.list_expenses(sample_user.id)
            assert not any(e["id"] == sample_expense.id for e in expenses)

    def test_delete_nonexistent_expense(self, app, sample_user):
        with app.app_context():
            with pytest.raises(NotFoundError):
                ExpenseService.delete_expense(sample_user.id, 99999)
