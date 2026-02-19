"""Expense service — business logic for expense management."""
import logging
from datetime import date
from decimal import Decimal
from typing import List, Dict, Any, Optional

from app.errors import NotFoundError, AppError
from app.repositories.expense_repo import ExpenseRepository
from app.repositories.category_repo import CategoryRepository
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


class ExpenseService:
    """Business rules for creating, updating, and deleting expenses."""

    @staticmethod
    def _validate_expense_data(amount: Decimal, expense_date: date, category_id: Optional[int], user_id: int) -> None:
        """Validate common expense fields.

        Raises:
            AppError: If any validation fails.
        """
        if amount <= 0:
            raise AppError("Amount must be greater than zero")
        if expense_date > date.today():
            raise AppError("Expense date cannot be in the future")
        if category_id is not None:
            cat = CategoryRepository.find_by_id(category_id)
            if cat is None or cat.user_id != user_id:
                raise NotFoundError("Category not found")

    @staticmethod
    def create_expense(
        user_id: int,
        amount: Decimal,
        description: str,
        expense_date: date,
        category_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Create an expense and attempt AI categorization.

        AI failures are logged but do not block expense creation.
        """
        ExpenseService._validate_expense_data(amount, expense_date, category_id, user_id)

        # AI categorization (best-effort)
        ai_suggested_category_id = None
        try:
            ai_suggested_category_id = AIService.suggest_category(user_id, description)
        except Exception:
            logger.warning("AI categorization failed for expense '%s'; continuing without suggestion", description)

        expense = ExpenseRepository.create(
            user_id=user_id,
            amount=amount,
            description=description,
            expense_date=expense_date,
            category_id=category_id,
            ai_suggested_category_id=ai_suggested_category_id,
        )
        logger.info("Expense created: id=%d amount=%.2f user_id=%d", expense.id, expense.amount, user_id)
        return ExpenseService._serialize(expense)

    @staticmethod
    def list_expenses(
        user_id: int,
        category_id: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[Dict[str, Any]]:
        """Return filtered list of expenses for a user."""
        expenses = ExpenseRepository.find_by_user(
            user_id=user_id, category_id=category_id, start_date=start_date, end_date=end_date
        )
        return [ExpenseService._serialize(e) for e in expenses]

    @staticmethod
    def update_expense(user_id: int, expense_id: int, **kwargs) -> Dict[str, Any]:
        """Update an existing expense.

        Raises:
            NotFoundError: If expense does not exist or does not belong to user.
        """
        expense = ExpenseRepository.find_by_id(expense_id)
        if expense is None or expense.user_id != user_id:
            raise NotFoundError("Expense not found")

        # Validate updated fields
        amount = kwargs.get("amount", expense.amount)
        expense_date = kwargs.get("date", expense.date)
        category_id = kwargs.get("category_id", expense.category_id)
        ExpenseService._validate_expense_data(Decimal(str(amount)), expense_date, category_id, user_id)

        expense = ExpenseRepository.update(expense, **kwargs)
        logger.info("Expense updated: id=%d", expense_id)
        return ExpenseService._serialize(expense)

    @staticmethod
    def delete_expense(user_id: int, expense_id: int) -> None:
        """Delete an expense.

        Raises:
            NotFoundError: If expense does not exist or does not belong to user.
        """
        expense = ExpenseRepository.find_by_id(expense_id)
        if expense is None or expense.user_id != user_id:
            raise NotFoundError("Expense not found")

        ExpenseRepository.delete(expense)
        logger.info("Expense deleted: id=%d", expense_id)

    @staticmethod
    def _serialize(expense) -> Dict[str, Any]:
        """Convert an Expense model to a JSON-safe dictionary."""
        return {
            "id": expense.id,
            "amount": float(expense.amount),
            "description": expense.description,
            "date": expense.date.isoformat(),
            "category_id": expense.category_id,
            "category_name": expense.category.name if expense.category else None,
            "category_color": expense.category.color if expense.category else None,
            "ai_suggested_category_id": expense.ai_suggested_category_id,
            "ai_suggested_category_name": expense.ai_suggested_category.name if expense.ai_suggested_category else None,
            "created_at": expense.created_at.isoformat(),
            "updated_at": expense.updated_at.isoformat() if expense.updated_at else None,
        }
