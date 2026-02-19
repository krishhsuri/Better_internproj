"""Shared test fixtures for all test modules."""
import pytest
from types import SimpleNamespace
from decimal import Decimal
from datetime import date

from app import create_app
from app.extensions import db as _db
from app.models import User, Category, Expense


@pytest.fixture(scope="session")
def app():
    """Create a Flask app configured for testing."""
    app = create_app("testing")
    return app


@pytest.fixture(autouse=True)
def setup_db(app):
    """Create all tables before each test and drop them after."""
    with app.app_context():
        _db.create_all()
        yield
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    """Flask test client."""
    return app.test_client()


@pytest.fixture
def db_session(app):
    """Database session for direct model manipulation."""
    with app.app_context():
        yield _db.session


@pytest.fixture
def sample_user(app):
    """Create a sample user and return a SimpleNamespace with scalar attrs."""
    with app.app_context():
        user = User(email="test@example.com", name="Test User")
        user.set_password("password123")
        _db.session.add(user)
        _db.session.commit()
        # Eagerly read scalar values before leaving the session scope
        return SimpleNamespace(
            id=user.id,
            email=user.email,
            name=user.name,
        )


@pytest.fixture
def auth_headers(client, sample_user):
    """Login the sample user and return Authorization headers."""
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "password123",
    })
    token = response.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_category(app, sample_user):
    """Create a sample category and return a SimpleNamespace with scalar attrs."""
    with app.app_context():
        cat = Category(user_id=sample_user.id, name="Food", color="#22c55e")
        _db.session.add(cat)
        _db.session.commit()
        return SimpleNamespace(
            id=cat.id,
            user_id=cat.user_id,
            name=cat.name,
            color=cat.color,
        )


@pytest.fixture
def sample_expense(app, sample_user, sample_category):
    """Create a sample expense and return a SimpleNamespace with scalar attrs."""
    with app.app_context():
        exp = Expense(
            user_id=sample_user.id,
            category_id=sample_category.id,
            amount=Decimal("25.50"),
            description="Lunch at restaurant",
            date=date.today(),
        )
        _db.session.add(exp)
        _db.session.commit()
        return SimpleNamespace(
            id=exp.id,
            user_id=exp.user_id,
            category_id=exp.category_id,
            amount=exp.amount,
            description=exp.description,
        )
