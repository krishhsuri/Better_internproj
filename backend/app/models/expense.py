"""Expense model."""
from datetime import datetime, timezone, date

from app.extensions import db


class Expense(db.Model):
    """A single expense entry linked to a user and optionally a category."""

    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    ai_suggested_category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationship for AI-suggested category (separate from user-chosen category)
    ai_suggested_category = db.relationship(
        "Category", foreign_keys=[ai_suggested_category_id], lazy="joined"
    )

    def __repr__(self) -> str:
        return f"<Expense ${self.amount} - {self.description[:30]}>"
