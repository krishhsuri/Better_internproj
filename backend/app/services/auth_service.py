"""Authentication service — register and login logic."""
import logging
from typing import Dict, Any

from flask_jwt_extended import create_access_token

from app.errors import AuthError, ConflictError
from app.repositories.user_repo import UserRepository

logger = logging.getLogger(__name__)


class AuthService:
    """Handles user registration and login."""

    @staticmethod
    def register(email: str, name: str, password: str) -> Dict[str, Any]:
        """Register a new user.

        Raises:
            ConflictError: If the email is already registered.
        """
        if UserRepository.find_by_email(email):
            raise ConflictError("A user with this email already exists")

        user = UserRepository.create(email=email, name=name, password=password)
        logger.info("User registered: %s", user.email)
        token = create_access_token(identity=str(user.id))
        return {"user": {"id": user.id, "email": user.email, "name": user.name}, "access_token": token}

    @staticmethod
    def login(email: str, password: str) -> Dict[str, Any]:
        """Authenticate a user and return a JWT.

        Raises:
            AuthError: If credentials are invalid.
        """
        user = UserRepository.find_by_email(email)
        if user is None or not user.check_password(password):
            raise AuthError("Invalid email or password")

        logger.info("User logged in: %s", user.email)
        token = create_access_token(identity=str(user.id))
        return {"user": {"id": user.id, "email": user.email, "name": user.name}, "access_token": token}
