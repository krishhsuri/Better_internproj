"""User repository — data access for User model."""
from typing import Optional

from app.extensions import db
from app.models.user import User


class UserRepository:
    """Handles all database operations for User entities."""

    @staticmethod
    def create(email: str, name: str, password: str) -> User:
        """Create a new user with a hashed password."""
        user = User(email=email, name=name)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def find_by_email(email: str) -> Optional[User]:
        """Look up a user by email address."""
        return User.query.filter_by(email=email).first()

    @staticmethod
    def find_by_id(user_id: int) -> Optional[User]:
        """Look up a user by primary key."""
        return User.query.get(user_id)
