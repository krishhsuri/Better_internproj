"""Expense repository — data access for Expense model."""
from datetime import date
from decimal import Decimal
from typing import List, Optional, Dict, Any

from sqlalchemy import func

from app.extensions import db
from app.models.expense import Expense


class ExpenseRepository:
    """Handles all database operations for Expense entities."""

    @staticmethod
    def create(
        user_id: int,
        amount: Decimal,
        description: str,
        expense_date: date,
        category_id: Optional[int] = None,
        ai_suggested_category_id: Optional[int] = None,
    ) -> Expense:
        """Create a new expense."""
        expense = Expense(
            user_id=user_id,
            amount=amount,
            description=description,
            date=expense_date,
            category_id=category_id,
            ai_suggested_category_id=ai_suggested_category_id,
        )
        db.session.add(expense)
        db.session.commit()
        return expense

    @staticmethod
    def find_by_id(expense_id: int) -> Optional[Expense]:
        """Find an expense by primary key."""
        return db.session.get(Expense, expense_id)

    @staticmethod
    def find_by_user(
        user_id: int,
        category_id: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[Expense]:
        """List expenses with optional filters."""
        query = Expense.query.filter_by(user_id=user_id)

        if category_id is not None:
            query = query.filter_by(category_id=category_id)
        if start_date is not None:
            query = query.filter(Expense.date >= start_date)
        if end_date is not None:
            query = query.filter(Expense.date <= end_date)

        return query.order_by(Expense.date.desc()).all()

    @staticmethod
    def update(expense: Expense, **kwargs) -> Expense:
        """Update mutable fields on an expense."""
        for key, value in kwargs.items():
            if hasattr(expense, key) and key not in ("id", "user_id", "created_at"):
                setattr(expense, key, value)
        db.session.commit()
        return expense

    @staticmethod
    def delete(expense: Expense) -> None:
        """Delete an expense."""
        db.session.delete(expense)
        db.session.commit()

    @staticmethod
    def spending_by_category(user_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """Aggregate total spending per category for a date range."""
        from app.models.category import Category

        query = (
            db.session.query(
                Category.id,
                Category.name,
                Category.color,
                func.sum(Expense.amount).label("total"),
            )
            .join(Category, Expense.category_id == Category.id)
            .filter(Expense.user_id == user_id)
        )

        if start_date:
            query = query.filter(Expense.date >= start_date)
        if end_date:
            query = query.filter(Expense.date <= end_date)

        rows = query.group_by(Category.id, Category.name, Category.color).all()
        return [{"category_id": r.id, "category_name": r.name, "color": r.color, "total": float(r.total)} for r in rows]

    @staticmethod
    def spending_by_date(user_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """Aggregate total spending per date for charting."""
        query = (
            db.session.query(
                Expense.date,
                func.sum(Expense.amount).label("total"),
            )
            .filter(Expense.user_id == user_id)
        )

        if start_date:
            query = query.filter(Expense.date >= start_date)
        if end_date:
            query = query.filter(Expense.date <= end_date)

        rows = query.group_by(Expense.date).order_by(Expense.date).all()
        return [{"date": r.date.isoformat(), "total": float(r.total)} for r in rows]

    @staticmethod
    def total_spending(user_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None) -> float:
        """Calculate total spending for a date range."""
        query = db.session.query(func.sum(Expense.amount)).filter(Expense.user_id == user_id)

        if start_date:
            query = query.filter(Expense.date >= start_date)
        if end_date:
            query = query.filter(Expense.date <= end_date)

        result = query.scalar()
        return float(result) if result else 0.0
