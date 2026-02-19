"""Category model."""
from datetime import datetime, timezone

from app.extensions import db


class Category(db.Model):
    """Expense category belonging to a specific user."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    color = db.Column(db.String(7), nullable=False, default="#6366f1")  # hex code
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Unique category name per user
    __table_args__ = (db.UniqueConstraint("user_id", "name", name="uq_user_category_name"),)

    # Relationships
    expenses = db.relationship("Expense", backref="category", lazy="dynamic", foreign_keys="Expense.category_id")

    def __repr__(self) -> str:
        return f"<Category {self.name}>"
