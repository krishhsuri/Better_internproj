"""
Seed script — populates the database with realistic sample data for testing.

Usage:
    cd d:\Better_internproj\backend
    venv\Scripts\activate
    python seed_data.py

This will create:
  - 1 demo user (demo@example.com / password123)
  - 8 color-coded categories
  - 40+ expenses spread across the last 60 days
"""

import random
from datetime import date, timedelta
from decimal import Decimal

from app import create_app
from app.extensions import db
from app.models import User, Category, Expense

# ─── Configuration ──────────────────────────────────────────────

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "password123"
DEMO_NAME = "Demo User"

CATEGORIES = [
    {"name": "Food & Dining",     "color": "#ef4444"},
    {"name": "Transportation",    "color": "#f97316"},
    {"name": "Shopping",          "color": "#eab308"},
    {"name": "Entertainment",     "color": "#22c55e"},
    {"name": "Bills & Utilities", "color": "#3b82f6"},
    {"name": "Health & Fitness",  "color": "#8b5cf6"},
    {"name": "Education",         "color": "#ec4899"},
    {"name": "Groceries",         "color": "#14b8a6"},
]

# (description, category_name, min_amount, max_amount)
EXPENSE_TEMPLATES = [
    # Food & Dining
    ("Lunch at Subway",               "Food & Dining",     6.00,  15.00),
    ("Dinner at Italian restaurant",  "Food & Dining",    20.00,  55.00),
    ("Coffee at Starbucks",           "Food & Dining",     3.50,   7.00),
    ("Takeout Thai food",             "Food & Dining",    12.00,  25.00),
    ("Pizza delivery",                "Food & Dining",    10.00,  22.00),
    ("Brunch with friends",           "Food & Dining",    15.00,  35.00),

    # Transportation
    ("Uber ride to work",             "Transportation",    8.00,  20.00),
    ("Monthly bus pass",              "Transportation",   45.00,  75.00),
    ("Gas station fill-up",           "Transportation",   30.00,  60.00),
    ("Parking meter downtown",        "Transportation",    2.00,   8.00),
    ("Auto rickshaw",                 "Transportation",    3.00,  10.00),

    # Shopping
    ("New headphones",                "Shopping",         25.00,  80.00),
    ("T-shirt from H&M",             "Shopping",         12.00,  30.00),
    ("Amazon order — charger",        "Shopping",         10.00,  25.00),
    ("Running shoes",                 "Shopping",         50.00, 100.00),

    # Entertainment
    ("Netflix subscription",          "Entertainment",    12.99,  15.99),
    ("Movie tickets",                 "Entertainment",    10.00,  18.00),
    ("Spotify subscription",          "Entertainment",     9.99,   9.99),
    ("Concert tickets",               "Entertainment",    30.00,  75.00),
    ("Board game cafe",               "Entertainment",    10.00,  20.00),

    # Bills & Utilities
    ("Electricity bill",              "Bills & Utilities", 40.00, 100.00),
    ("Internet bill",                 "Bills & Utilities", 30.00,  60.00),
    ("Mobile phone bill",             "Bills & Utilities", 20.00,  50.00),
    ("Water bill",                    "Bills & Utilities", 15.00,  35.00),

    # Health & Fitness
    ("Gym membership",                "Health & Fitness",  25.00,  50.00),
    ("Pharmacy — vitamins",           "Health & Fitness",  10.00,  30.00),
    ("Doctor visit copay",            "Health & Fitness",  15.00,  40.00),
    ("Yoga class",                    "Health & Fitness",  10.00,  20.00),

    # Education
    ("Udemy course — Python",         "Education",        10.00,  15.00),
    ("Programming book",              "Education",        15.00,  40.00),
    ("Coursera subscription",         "Education",        39.00,  49.00),

    # Groceries
    ("Weekly groceries",              "Groceries",        30.00,  80.00),
    ("Fruits and vegetables",         "Groceries",        10.00,  25.00),
    ("Milk, eggs, bread",             "Groceries",         5.00,  15.00),
    ("Snacks and drinks",             "Groceries",         8.00,  20.00),
]


def seed():
    """Insert demo data into the database."""
    app = create_app()

    with app.app_context():
        # ─── Guard: don't double-seed ───────────────────
        existing = User.query.filter_by(email=DEMO_EMAIL).first()
        if existing:
            print(f"⚠  Demo user ({DEMO_EMAIL}) already exists — skipping seed.")
            print("   To re-seed, delete expense_tracker.db and re-run migrations + seed.")
            return

        # ─── Create demo user ──────────────────────────
        user = User(email=DEMO_EMAIL, name=DEMO_NAME)
        user.set_password(DEMO_PASSWORD)
        db.session.add(user)
        db.session.flush()  # get user.id
        print(f"✓  Created user: {DEMO_EMAIL} (password: {DEMO_PASSWORD})")

        # ─── Create categories ─────────────────────────
        cat_map = {}
        for cat_data in CATEGORIES:
            cat = Category(user_id=user.id, name=cat_data["name"], color=cat_data["color"])
            db.session.add(cat)
            db.session.flush()
            cat_map[cat_data["name"]] = cat.id
            print(f"   ✓  Category: {cat_data['name']} ({cat_data['color']})")

        # ─── Create expenses ──────────────────────────
        today = date.today()
        expense_count = 0

        for desc, cat_name, min_amt, max_amt in EXPENSE_TEMPLATES:
            # Each template creates 1-2 entries at random past dates
            num_entries = random.randint(1, 2)
            for _ in range(num_entries):
                days_ago = random.randint(0, 59)
                exp_date = today - timedelta(days=days_ago)
                amount = Decimal(str(round(random.uniform(min_amt, max_amt), 2)))

                expense = Expense(
                    user_id=user.id,
                    category_id=cat_map[cat_name],
                    amount=amount,
                    description=desc,
                    date=exp_date,
                )
                db.session.add(expense)
                expense_count += 1

        db.session.commit()
        print(f"\n✓  Seeded {expense_count} expenses across {len(CATEGORIES)} categories.")
        print(f"\n🚀 Login with:")
        print(f"   Email:    {DEMO_EMAIL}")
        print(f"   Password: {DEMO_PASSWORD}")


if __name__ == "__main__":
    seed()
