# AI Usage Log

This document records how AI was used during development, what was accepted, and what was modified or rejected.

## Project Architecture

**Prompt:** "Design a layered Flask backend architecture for an expense tracker with AI categorization."

- ✅ **Accepted:** Four-layer structure (routes → services → repositories → models)
- ✅ **Accepted:** Centralized error handling with custom exception classes
- ✏️ **Modified:** Simplified from suggested abstract base classes to plain classes — abstract repositories added unnecessary complexity for this scope

## Database Models

**Prompt:** "Generate SQLAlchemy models for User, Category, Expense with proper relationships and constraints."

- ✅ **Accepted:** Model structure, foreign keys, relationship definitions
- ✏️ **Modified:** Changed `Float` to `Numeric(10, 2)` for the `amount` column — financial data must not use floating-point
- ✏️ **Modified:** Added `ai_suggested_category_id` as a separate FK (AI originally put it as a JSON field)
- ❌ **Rejected:** Suggested using `db.Column(db.JSON)` for metadata — unnecessary complexity

## AI Service

**Prompt:** "Write an AI service that calls Groq API to suggest expense categories with fallback handling."

- ✅ **Accepted:** Service structure, prompt formatting, JSON parsing of response
- ✏️ **Modified:** Added explicit `logging.error` for API failures (AI only had `pass` in except blocks)
- ✏️ **Modified:** Made insights prompt more specific with structured output format
- ✏️ **Modified:** Added client lazy initialization to handle missing API key gracefully
- ✏️ **Modified:** Switched from Anthropic SDK to Groq SDK (OpenAI-compatible chat completions API)

## Frontend Components

**Prompt:** "Generate React page components for dashboard with Recharts, expense list with filters and CRUD modal."

- ✅ **Accepted:** Component structure, state management pattern, form handling
- ✏️ **Modified:** Replaced inline styles with CSS classes from the design system
- ✏️ **Modified:** Added loading states, empty states, and toast notifications (AI initial version lacked these)
- ❌ **Rejected:** Suggested using Redux — overkill for this scope, used React Context instead

## Test Suite

**Prompt:** "Generate pytest tests for CategoryService, ExpenseService, auth routes, and expense routes."

- ✅ **Accepted:** Test structure, fixture pattern, assertion style
- ✏️ **Modified:** Added edge case tests (zero amount, future dates, non-existent IDs)
- ✏️ **Modified:** AI service tests — added explicit mock patching instead of suggested monkeypatch approach

## Verification Process

Every piece of AI-generated code was:
1. Read line-by-line for constraint violations
2. Checked against the rules in [CONSTRAINTS.md](./CONSTRAINTS.md)
3. Tested either via pytest or manual browser testing
4. Modified where necessary to match project standards
