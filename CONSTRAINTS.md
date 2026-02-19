# Constraints for AI Code Generation

These rules govern all AI-generated code in this project. They exist to prevent common mistakes that degrade maintainability and correctness.

## NEVER

- Hardcode secrets or API keys in source files
- Use generic variable names (`x`, `data`, `result`, `temp`)
- Skip error handling — every external call must have a try/except or fallback
- Write functions longer than 50 lines
- Put business logic in route handlers
- Use `SELECT *` or expose raw SQL errors to the frontend
- Commit `.env` files or database files

## ALWAYS

- Use type hints in all Python function signatures
- Validate all inputs at the API boundary (marshmallow schemas)
- Use environment variables for configuration (`os.getenv`)
- Write docstrings for non-obvious functions
- Return specific, actionable error messages — not "Something went wrong"
- Log errors with context (user ID, operation, input summary)
- Use `Decimal` for monetary amounts, never `float` in the database layer

## Database Rules

- Use Flask-Migrate (Alembic) for all schema changes
- Add indexes on foreign key columns
- Use transactions — never leave partial writes
- All financial columns must be `Numeric(10, 2)`, not `Float`
- Never expose raw database errors in API responses

## API Rules

- All endpoints return JSON with consistent structure
- Use appropriate HTTP status codes (201 for creation, 404 for not found, etc.)
- Protected endpoints must use `@jwt_required()`
- Request bodies are validated via marshmallow schemas before reaching services

## Testing Rules

- Mock all external API calls (Claude, email, etc.)
- Tests must be independent — no shared state between test functions
- Use in-memory SQLite for test speed
- Test both success and failure paths
