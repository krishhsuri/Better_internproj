# Architecture Overview

## Principles

1. **Separation of Concerns** — Each layer has one job.
2. **Fail Gracefully** — AI failures don't break core functionality.
3. **Type Safety** — Marshmallow schemas validate all API inputs.
4. **Testability** — Services are pure logic; repositories abstract I/O.

## Layer Responsibilities

| Layer | Responsibility | Never does |
|-------|---------------|------------|
| **Routes** | HTTP handling, call schemas, delegate to services | Database queries, business rules |
| **Services** | Business logic, validation, orchestration | HTTP concepts, raw SQL |
| **Repositories** | SQLAlchemy queries, data persistence | Business rules, serialization |
| **Models** | Table definitions, relationships | Logic beyond password hashing |

## Data Flow

```
Request → Route → Schema (validate) → Service (logic) → Repository (DB) → Response
```

Errors at any stage are caught by the centralized error handler in `errors.py` and returned as structured JSON.

## AI Integration Design

- **Non-blocking:** Expense creation succeeds even if AI fails.
- **Observable:** All AI requests and responses are logged via Python's `logging` module.
- **Reversible:** Users can always override AI suggestions by selecting a different category.
- **Isolated:** `AIService` is the only module that imports the `groq` library — swapping AI providers requires changing one file.

## Database Design

```
users ─────┐
           ├── categories (user_id FK)
           └── expenses   (user_id FK, category_id FK, ai_suggested_category_id FK)
```

- `category_id` = user's chosen category (nullable — "Uncategorized")
- `ai_suggested_category_id` = AI's suggestion (nullable — recorded for accuracy tracking)
- Unique constraint: one category name per user

## Change Resilience

Adding a new feature (e.g., "Recurring Expenses") requires:
1. New model (`RecurringExpense`)
2. New repository
3. New service
4. New route blueprint

**Zero changes to existing files** beyond registering the new blueprint in `__init__.py`.
