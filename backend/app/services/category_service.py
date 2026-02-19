"""Category service — business logic for category management."""
import logging
from typing import List, Dict, Any

from app.errors import NotFoundError, BusinessRuleError, ConflictError
from app.repositories.category_repo import CategoryRepository

logger = logging.getLogger(__name__)


class CategoryService:
    """Business rules for creating, updating, and deleting categories."""

    @staticmethod
    def list_categories(user_id: int) -> List[Dict[str, Any]]:
        """Return all categories for a user."""
        categories = CategoryRepository.find_by_user(user_id)
        return [
            {"id": c.id, "name": c.name, "color": c.color, "created_at": c.created_at.isoformat()}
            for c in categories
        ]

    @staticmethod
    def create_category(user_id: int, name: str, color: str = "#6366f1") -> Dict[str, Any]:
        """Create a new category.

        Raises:
            ConflictError: If the user already has a category with this name.
        """
        if CategoryRepository.find_by_name(user_id, name):
            raise ConflictError(f"Category '{name}' already exists")

        category = CategoryRepository.create(user_id=user_id, name=name, color=color)
        logger.info("Category created: %s (user_id=%d)", category.name, user_id)
        return {"id": category.id, "name": category.name, "color": category.color, "created_at": category.created_at.isoformat()}

    @staticmethod
    def update_category(user_id: int, category_id: int, **kwargs) -> Dict[str, Any]:
        """Update a category.

        Raises:
            NotFoundError: If category does not exist or does not belong to user.
        """
        category = CategoryRepository.find_by_id(category_id)
        if category is None or category.user_id != user_id:
            raise NotFoundError("Category not found")

        # If renaming, check for duplicate
        new_name = kwargs.get("name")
        if new_name and new_name != category.name:
            existing = CategoryRepository.find_by_name(user_id, new_name)
            if existing:
                raise ConflictError(f"Category '{new_name}' already exists")

        category = CategoryRepository.update(category, **kwargs)
        logger.info("Category updated: id=%d", category_id)
        return {"id": category.id, "name": category.name, "color": category.color, "created_at": category.created_at.isoformat()}

    @staticmethod
    def delete_category(user_id: int, category_id: int) -> None:
        """Delete a category only if no expenses reference it.

        Raises:
            NotFoundError: If category does not exist or does not belong to user.
            BusinessRuleError: If the category still has linked expenses.
        """
        category = CategoryRepository.find_by_id(category_id)
        if category is None or category.user_id != user_id:
            raise NotFoundError("Category not found")

        if CategoryRepository.has_expenses(category_id):
            raise BusinessRuleError("Cannot delete a category that has expenses. Reassign or delete the expenses first.")

        CategoryRepository.delete(category)
        logger.info("Category deleted: id=%d", category_id)
