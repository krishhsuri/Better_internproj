## 1. Structure

### Backend — Layered Architecture

The backend is a Python Flask application organized into four strict layers, each with a single responsibility:

```
HTTP Request
    │
Route Layer          (Flask blueprints — HTTP handling + schema validation)
    │
Service Layer        (Business logic, orchestration, AI calls)
    │
Repository Layer     (SQLAlchemy queries — data access abstraction)
    │
Model Layer          (Table definitions + relationships)
    │
SQLite Database
```

#### Route Layer (`app/routes/`)

Routes are thin HTTP handlers. They parse incoming requests, validate payloads using Marshmallow schemas, and delegate everything to the service layer. They never contain business logic or database queries.

**Blueprints registered:**

| Blueprint | Prefix | Endpoints |
|-----------|--------|-----------|
| `auth_bp` | `/api/auth` | `POST /register`, `POST /login` |
| `categories_bp` | `/api/categories` | `GET /`, `POST /`, `PUT /<id>`, `DELETE /<id>` |
| `expenses_bp` | `/api/expenses` | `GET /` (with filters), `POST /`, `PUT /<id>`, `DELETE /<id>` |
| `analytics_bp` | `/api/analytics` | `GET /summary`, `GET /insights` |
| `health_bp` | `/api/health` | `GET /` |

**Example flow — Creating an expense:**
1. `POST /api/expenses` hits `routes/expenses.py`
2. The route validates the JSON body against `CreateExpenseSchema` (Marshmallow) — checks that `amount` is a positive number, `description` is a non-empty string, `date` is a valid ISO date
3. Extracts `user_id` from the JWT token via `get_jwt_identity()`
4. Calls `ExpenseService.create_expense(user_id, amount, description, date, category_id)`
5. Returns the service response as JSON with status 201

**Authentication:** All routes except `/api/auth/*` and `/api/health` require a valid JWT token. The `@jwt_required()` decorator from Flask-JWT-Extended handles this. If the token is missing or expired, a 401 response is returned automatically.

#### Service Layer (`app/services/`)

Services contain all business logic. They validate data beyond schema checks, enforce rules, coordinate between repositories, and call external services (AI).

| Service | Key Responsibilities |
|---------|---------------------|
| `AuthService` | Checks for duplicate emails on registration, verifies password hashes on login, generates JWT access tokens |
| `CategoryService` | Enforces unique category names per user, prevents deletion of categories that have linked expenses (`BusinessRuleError`) |
| `ExpenseService` | Validates amount > 0, rejects future dates, verifies category belongs to user, calls `AIService.suggest_category()` on creation |
| `AnalyticsService` | Aggregates spending by category and date, defaults to last 30 days if no date range given, calls `AIService.generate_insights()` |
| `AIService` | Wraps Groq API calls for category suggestion and spending insights, graceful fallback on every failure path |

**Business rules enforced in services (not in routes or repositories):**
- Expense amount must be greater than zero → `BusinessRuleError`
- Expense date cannot be in the future → `BusinessRuleError`
- Category name must be unique per user → `ConflictError`
- Cannot delete a category that has expenses → `BusinessRuleError`
- Category must belong to the current user → `NotFoundError`

#### Repository Layer (`app/repositories/`)

Repositories are thin abstractions over SQLAlchemy. They handle all database interactions — creating, querying, updating, and deleting records. They never contain business logic.

| Repository | Key Methods |
|------------|------------|
| `UserRepository` | `create(email, name, password_hash)`, `find_by_email(email)`, `find_by_id(id)` |
| `CategoryRepository` | `create(...)`, `find_by_id(id)`, `find_by_user(user_id)`, `find_by_name(user_id, name)`, `has_expenses(category_id)`, `update(...)`, `delete(...)` |
| `ExpenseRepository` | `create(...)`, `find_by_id(id)`, `find_by_user(user_id, filters)`, `update(...)`, `delete(...)`, `spending_by_category(...)`, `spending_by_date(...)`, `total_spending(...)` |

**Why this pattern?** If we ever switch from SQLite to PostgreSQL (or from SQLAlchemy to raw SQL), only repository files change. Services and routes remain untouched.

#### Model Layer (`app/models/`)

SQLAlchemy models define the database tables, columns, types, constraints, and relationships.

#### Schema Layer (`app/schemas/`)

Marshmallow schemas validate all incoming API data before it reaches services:

| Schema | Validates |
|--------|----------|
| `RegisterSchema` | email (valid format), name (non-empty), password (min 6 chars) |
| `LoginSchema` | email, password |
| `CreateExpenseSchema` | amount (positive), description, date (ISO format), category_id (optional) |
| `UpdateExpenseSchema` | All fields optional but at least one required |
| `ExpenseFilterSchema` | category_id, start_date, end_date (all optional query params) |
| `CreateCategorySchema` | name (required), color (optional hex) |
| `UpdateCategorySchema` | name and/or color |
| `AnalyticsQuerySchema` | start_date, end_date (optional) |

#### Error Handling (`app/errors.py`)

A centralized error handler catches all exceptions and returns consistent JSON:

```json
{ "error": "Category not found", "code": 404 }
```

Custom exception hierarchy:
```
AppError (base, 400)
├── NotFoundError (404)
├── ConflictError (409)
├── AuthError (401)
├── BusinessRuleError (422)
└── ValidationError (400)
```

Flask's global error handlers also catch generic 404 and 500 errors, so no request ever returns raw HTML.

#### Configuration (`app/config.py`)

Three environment configs:

| Config | Database | Debug | AI Key |
|--------|----------|-------|--------|
| `DevelopmentConfig` | `sqlite:///expense_tracker.db` | True | From `.env` |
| `TestingConfig` | `sqlite:///:memory:` (in-memory) | True | `"test-key"` (mocked) |
| `ProductionConfig` | From `DATABASE_URL` env var | False | From env var |

All secrets (`SECRET_KEY`, `JWT_SECRET_KEY`, `GROQ_API_KEY`) are read from environment variables, never hardcoded.

#### Observability

- **Request logging middleware:** An `@app.after_request` hook in `__init__.py` logs every request with method, path, status code, and response time in milliseconds:
  ```
  INFO request: GET /api/expenses 200 12ms
  INFO request: POST /api/expenses 201 145ms
  ```
- **Health check:** `GET /api/health` tests DB connectivity and returns `{"status": "healthy", "database": "connected"}` (200) or `{"status": "unhealthy", "database": "disconnected"}` (503)
- **Error logging:** All caught exceptions are logged with full context before returning JSON
- **AI logging:** Every Groq API call and response is logged for debugging

---

### Database Tables

```
┌──────────────────────────────────────┐
│              users                   │
├──────────────────────────────────────┤
│ id            INTEGER PK             │
│ email         VARCHAR UNIQUE NOT NULL│
│ name          VARCHAR NOT NULL       │
│ password_hash VARCHAR NOT NULL       │
│ created_at    DATETIME               │
│ updated_at    DATETIME               │
└─────────────────┬────────────────────┘
                  │
                  │ 1:N
                  ▼
┌──────────────────────────────┐     ┌───────────────────────────────────────────────┐
│          categories          │     │                expenses                       │
├──────────────────────────────┤     ├───────────────────────────────────────────────┤
│ id         INTEGER PK        │     │ id                       INTEGER PK           │
│ user_id    INTEGER FK→users  │◄────│ category_id              INTEGER FK→categories│
│ name       VARCHAR NOT NULL  │     │ user_id                  INTEGER FK→users     │
│ color      VARCHAR (#hex)    │     │ amount                   NUMERIC(10,2)        │
│ created_at DATETIME          │     │ description              VARCHAR NOT NULL     │
│ updated_at DATETIME          │     │ date                     DATE NOT NULL        │
└──────────────────────────────┘     │ ai_suggested_category    FK→categories        │
  UNIQUE(user_id, name)              │ created_at               DATETIME             │
                                     │ updated_at               DATETIME             │
                                     └───────────────────────────────────────────────┘
```

**Key design decisions:**
- **`Numeric(10, 2)`** for `amount` — never `Float`, because floating-point causes rounding errors with money (e.g., `0.1 + 0.2 ≠ 0.3`)
- **`ai_suggested_category_id`** is a separate FK column from `category_id` — this keeps the AI suggestion independent from the user's actual choice, making AI accuracy trackable
- **`UNIQUE(user_id, name)`** on categories — two different users can each have a "Food" category, but the same user cannot create two "Food" categories
- **`category_id` is nullable** — expenses can be "Uncategorized"

---

### Frontend — React + Vite

The frontend is a single-page React application built with Vite.

#### Tech Stack
- **React 18** with hooks (no class components)
- **React Router DOM v7** for client-side routing
- **Axios** for API communication
- **Recharts** for data visualization (PieChart, BarChart)
- **CSS custom properties** for theming (dark premium theme)
- **Inter font** from Google Fonts

#### Application Structure

```
src/
├── main.jsx              Entry point — renders <App /> into #root
├── App.jsx               Router setup, protected routes, layout
├── index.css             Global styles — design system with CSS vars
├── api/
│   └── client.js         Axios instance + API functions
├── context/
│   └── AuthContext.jsx   Auth state (user, token, login, logout)
└── pages/
    ├── LoginPage.jsx     Split-screen login form
    ├── RegisterPage.jsx  Split-screen registration form
    ├── DashboardPage.jsx Stats cards + PieChart + BarChart + AI insights
    ├── ExpensesPage.jsx  Filterable table + CRUD modal + AI badges
    └── CategoriesPage.jsx Grid of color-coded category cards + CRUD
```

#### Routing & Auth Flow

```
App.jsx
├── "/" → (no auth)     → Redirect to /login
├── "/login"            → LoginPage (guest only — redirects to /dashboard if logged in)
├── "/register"         → RegisterPage (guest only)
└── Protected routes (require JWT):
    ├── "/dashboard"    → DashboardPage (wrapped in AppLayout with sidebar)
    ├── "/expenses"     → ExpensesPage
    └── "/categories"   → CategoriesPage
```

**AuthContext** (`context/AuthContext.jsx`):
- Stores `user` and `token` in React state + `localStorage`
- Exposes `login(userData, token)` and `logout()` functions
- `isAuthenticated` boolean derived from token presence
- On page refresh, token is restored from `localStorage`

#### API Client (`api/client.js`)

A centralized Axios instance with two interceptors:

1. **Request interceptor:** Attaches `Authorization: Bearer <token>` header to every outgoing request
2. **Response interceptor:** On 401 responses, clears localStorage and redirects to `/login`

API functions grouped by domain:
```javascript
authAPI    → { login(), register() }
categoryAPI → { list(), create(), update(), delete() }
expenseAPI  → { list(filters), create(), update(), delete() }
analyticsAPI → { getSummary(dateRange), getInsights() }
```

#### Page-by-Page Breakdown

**LoginPage / RegisterPage:**
- Split-screen layout — branding on left, form on right
- Form validation with error display
- On success → calls `AuthContext.login()` → redirects to `/dashboard`
- Link to switch between login/register

**DashboardPage:**
- Fetches `/api/analytics/summary` on mount
- Displays 3 stat cards: Total Spent, Average Per Day, Top Category
- PieChart showing spending distribution by category
- BarChart showing spending by date
- AI Insights panel (calls `/api/analytics/insights`) — shows LLM-generated analysis or fallback message
- Loading spinner during data fetch, empty state when no data

**ExpensesPage:**
- Fetches `/api/expenses` and `/api/categories` on mount
- Filter bar: category dropdown + date range pickers → re-fetches on change
- Table with columns: Date, Description, Category (badge with color dot), Amount, Actions (edit/delete)
- "Add Expense" button → opens modal with form
- When an expense has `ai_suggested_category_id`, shows an ✨ AI badge
- Modal for create/edit with fields: amount, description, date, category dropdown
- Toast notifications for success/error feedback
- Confirm dialog before delete

**CategoriesPage:**
- Fetches `/api/categories` on mount
- Grid of category cards, each showing color block + name + edit/delete buttons
- "Add Category" button → opens modal
- Modal with name input + color picker
- Prevents deletion if category has expenses (backend returns `BusinessRuleError`, shown as toast)

#### Design System (`index.css`)

All styles use CSS custom properties for consistent theming:

```css
--bg-primary: #0a0a0f       (deep dark background)
--bg-card: #1a1a2e           (card surfaces)
--accent: #6366f1            (indigo — primary actions)
--success: #22c55e           (confirmations)
--danger: #ef4444            (delete actions)
--border: #2a2a40            (subtle borders)
```

Components: `.card`, `.btn-primary`, `.btn-danger`, `.form-input`, `.modal`, `.toast`, `.stat-card`, `.category-badge`, `.ai-badge`, `.loading-spinner`, `.empty-state`

Responsive: At `768px`, sidebar collapses to icon-only mode, charts stack vertically.

---

## 2. AI Usage

### Runtime AI Features

The app uses Groq's Llama 3.3 70B model through [`ai_service.py`](backend/app/services/ai_service.py) for two features:

#### Auto-Categorization

**When:** User creates an expense without selecting a category (or with any category).

**Flow:**
1. `ExpenseService.create_expense()` calls `AIService.suggest_category(user_id, description)`
2. `AIService` fetches user's categories from the database
3. Sends prompt to Groq: *"Given these categories: [Food (id=1), Transport (id=2), ...], which fits 'Coffee at Starbucks'? Respond with JSON: {"category_id": <id>}"*
4. Parses the JSON response → returns `category_id` or `None`
5. The suggestion is stored in `expense.ai_suggested_category_id` (separate from user's choice)
6. Frontend shows an ✨ AI badge next to the suggested category

**If anything fails** (no API key, network error, invalid response, JSON parse error):
- `suggest_category()` returns `None`
- The expense still saves successfully
- No error is shown to the user — AI is purely advisory

#### Spending Insights

**When:** User loads the Dashboard page.

**Flow:**
1. Frontend calls `GET /api/analytics/insights`
2. `AnalyticsService.get_insights()` aggregates 30-day spending data by category
3. Sends data to `AIService.generate_insights(user_id, spending_data)`
4. Prompt: *"Analyze this spending data and provide 3-5 concise insights. Focus on patterns, largest categories, and savings."*
5. Returns LLM-generated text (e.g., "• Food & Dining accounts for 40% of spending — consider meal prepping")

**If anything fails:**
- Returns `"Unable to generate insights at this time. Please try again later."`
- Dashboard still loads with charts and stats

### AI Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Non-blocking** | Every AI call is inside `try/except`. Core CRUD works 100% without AI. |
| **Observable** | All requests and responses logged: `AI categorization request: description='Coffee'` |
| **Reversible** | AI suggestion stored in separate column. Users override by picking a different category. |
| **Isolated** | Only `ai_service.py` imports `groq`. Switching providers = changing one file. |
| **Graceful degradation** | `_get_client()` returns `None` if no API key → all methods return safe defaults |

### AI in Development

See [`GROQ.md`](GROQ.md) for the full log of AI-assisted development:

| Area | What AI Generated | What I Modified |
|------|-------------------|----------------|
| Architecture | 4-layer pattern, blueprint structure | Removed abstract base classes (unnecessary complexity) |
| Models | Table definitions, relationships, FKs | Changed `Float` → `Numeric(10,2)` for money; added separate `ai_suggested_category_id` FK |
| AI Service | Service structure, prompt formatting | Added error logging (AI had `pass` in except), lazy client init |
| Frontend | Component structure, state management | Replaced inline styles with CSS classes, added loading/empty states, toast notifications |
| Tests | Fixture pattern, assertion style | Added edge cases (zero amount, future dates, non-existent IDs) |
| Rejected | Redux for state management | Used React Context instead — Redux is overkill for this scope |
| Rejected | `db.Column(db.JSON)` for metadata | Unnecessary complexity |

Every AI-generated line was verified against [`CONSTRAINTS.md`](CONSTRAINTS.md) and tested.

---

## 3. Risks

| # | Risk | Severity | How It's Mitigated |
|---|------|----------|--------------------|
| 1 | **AI returns wrong category** | Low | Stored in separate `ai_suggested_category_id` column, shown with "AI" badge. User can always override. Never auto-assigned without user seeing it. |
| 2 | **API key leaked in source code** | High | `.env` is in `.gitignore`. Config reads from `os.getenv()` only. `.env.example` has placeholder values. |
| 3 | **SQL injection** | High | SQLAlchemy ORM parameterizes all queries automatically. Marshmallow schemas validate and sanitize all inputs before they reach services. No raw SQL anywhere. |
| 4 | **JWT token stolen** | Medium | 24-hour expiry (`JWT_ACCESS_TOKEN_EXPIRES = 86400`). Frontend interceptor auto-redirects to login on 401. Tokens stored in `localStorage` (acceptable for this scope; `httpOnly` cookies would be better for production). |
| 5 | **Floating-point money errors** | Medium | `Numeric(10, 2)` column type in SQLAlchemy. `Decimal` used in Python service layer. Never `float`. This prevents classic bugs like `0.1 + 0.2 = 0.30000000000000004`. |
| 6 | **AI provider outage** | Low | Every AI method has `try/except` with a safe fallback return. `_get_client()` returns `None` if key is missing. App is fully functional without AI — tested by running all 44 tests with mocked AI. |
| 7 | **Deleting a category breaks expenses** | Medium | `CategoryService.delete_category()` checks `CategoryRepository.has_expenses(category_id)` first. If expenses exist, raises `BusinessRuleError("Cannot delete category with existing expenses")`. |
| 8 | **Unauthorized access to another user's data** | High | Every service method takes `user_id` from `get_jwt_identity()` (from the verified JWT token, not from request body). Repository queries always filter by `user_id`. User A cannot see or modify User B's data. |
| 9 | **Test pollution between test cases** | Low | `conftest.py` has an `autouse` fixture that creates all tables before each test and drops them after. Each test starts with a clean in-memory SQLite database. |
| 10 | **Frontend shows stale data** | Low | Every page fetches fresh data on mount via `useEffect`. After create/update/delete operations, the page re-fetches the full list. No client-side cache to go stale. |

---

## 4. Extension Approach

The layered architecture makes new features **plug-in addable** without changing existing code.

### Example: Adding Recurring Expenses

| Step | New File | What It Does |
|------|----------|-------------|
| 1 | `models/recurring_expense.py` | `RecurringExpense` model with `frequency`, `next_date`, `amount`, FK to `user` and `category` |
| 2 | `repositories/recurring_expense_repo.py` | CRUD + `find_due_today(user_id)` query |
| 3 | `services/recurring_expense_service.py` | Business logic: validate frequency, calculate next date, generate expense on due date |
| 4 | `schemas/recurring.py` | Marshmallow schema for create/update validation |
| 5 | `routes/recurring.py` | `GET /`, `POST /`, `PUT /<id>`, `DELETE /<id>` endpoints |
| 6 | `__init__.py` | Add 1 line: `app.register_blueprint(recurring_bp, url_prefix="/api/recurring")` |
| 7 | `tests/test_recurring_service.py` | Unit tests for the new service |

**Zero changes to existing files** beyond the 1-line blueprint registration.

### Other Extensions

| Feature | What Changes | Existing Code Touched |
|---------|-------------|----------------------|
| **Budget alerts** | New `Budget` model + `BudgetService` (checks spending against limit on expense creation) + new route | Only `ExpenseService.create_expense()` gets one line: `BudgetService.check_limit(user_id)` |
| **CSV import** | New route `POST /api/expenses/import` + service with `csv.DictReader` → loops `ExpenseRepository.create()` | None |
| **Multi-currency** | Add `currency` column to `Expense` model, conversion service, UI selector | Migration + minor UI change |
| **Swap AI provider** | Change `ai_service.py` only (already proven — switched from Anthropic to Groq) | One file |
| **SQLite → PostgreSQL** | Change `DATABASE_URL` env var | Zero code changes |
| **Add new API consumer** (mobile app) | Nothing — API is already RESTful JSON | None |

### Why This Works

- **Services don't know about HTTP** — they can be reused by CLI tools, background jobs (e.g., Celery for recurring expenses), or other services
- **Repositories abstract the ORM** — switching databases only touches the repository layer
- **Schemas validate at the boundary** — new routes just define their own Marshmallow schema
- **Tests are modular** — each feature gets its own `test_*.py` file, shared fixtures come from `conftest.py`
- **Config is environment-driven** — deploying to production means setting env vars, not changing code

---

## Test Summary

**44 tests** across 7 files, all passing in ~14 seconds:

| File | Count | What's Tested |
|------|-------|--------------|
| `test_ai_service.py` | 6 | Category suggestion (success, no match, API failure, no client), insights (failure fallback, no data) |
| `test_analytics_routes.py` | 6 | Summary with data, empty user, date filters, insights, auth required on both endpoints |
| `test_auth_routes.py` | 7 | Register (success, duplicate, invalid email, short password), login (success, wrong password, nonexistent) |
| `test_category_service.py` | 7 | Create, duplicate name conflict, list, update, delete (with/without expenses), nonexistent delete |
| `test_expense_routes.py` | 7 | Create, list, filter by category, update, delete, auth required, invalid amount |
| `test_expense_service.py` | 9 | Create (with/without category), positive amount, zero rejected, future date rejected, invalid category, list, update, delete, nonexistent delete |
| `test_health.py` | 1 | Health endpoint returns 200 with DB status |

All tests use an in-memory SQLite database (`sqlite:///:memory:`), created fresh for each test via the `autouse` fixture in `conftest.py`. AI calls are mocked — no real API calls during testing.
