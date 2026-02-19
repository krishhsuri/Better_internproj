"""Category repository — data access for Category model."""
from typing import List, Optional

from app.extensions import db
from app.models.category import Category


class CategoryRepository:
    """Handles all database operations for Category entities."""

    @staticmethod
    def create(user_id: int, name: str, color: str = "#6366f1") -> Category:
        """Create a new category for a user."""
        category = Category(user_id=user_id, name=name, color=color)
        db.session.add(category)
        db.session.commit()
        return category

    @staticmethod
    def find_by_id(category_id: int) -> Optional[Category]:
        """Find a category by primary key."""
        return db.session.get(Category, category_id)

    @staticmethod
    def find_by_user(user_id: int) -> List[Category]:
        """List all categories belonging to a user."""
        return Category.query.filter_by(user_id=user_id).order_by(Category.name).all()

    @staticmethod
    def find_by_name(user_id: int, name: str) -> Optional[Category]:
        """Find a category by name for a specific user."""
        return Category.query.filter_by(user_id=user_id, name=name).first()

    @staticmethod
    def update(category: Category, **kwargs) -> Category:
        """Update mutable fields on a category."""
        for key, value in kwargs.items():
            if hasattr(category, key) and key not in ("id", "user_id", "created_at"):
                setattr(category, key, value)
        db.session.commit()
        return category

    @staticmethod
    def delete(category: Category) -> None:
        """Delete a category from the database."""
        db.session.delete(category)
        db.session.commit()

    @staticmethod
    def has_expenses(category_id: int) -> bool:
        """Check whether any expenses reference this category."""
        from app.models.expense import Expense
        return Expense.query.filter_by(category_id=category_id).first() is not None
