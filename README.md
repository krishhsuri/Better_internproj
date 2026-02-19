# Expense Tracker

AI-powered personal expense tracking system built with **Flask** (Python) + **React** + **SQLite**.

Users can log expenses, organize them into color-coded categories, and receive AI-generated category suggestions and spending insights via the Groq API.
- **AI**: Groq API (Llama 3.3 70B) for expense categorization and spending insights

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- (Optional) Groq API key for AI features

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt

# Initialize database
flask --app app:create_app db init
flask --app app:create_app db migrate -m "initial"
flask --app app:create_app db upgrade

# (Optional) Set AI key
# copy .env.example .env   # Optional: AI features (get free key from https://console.groq.com)
# edit .env to add your GROQ_API_KEY=your-groq-api-key

python run.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** → Register → Start tracking.

### Seed Demo Data (Optional)

```bash
cd backend
python seed_data.py
```

This creates a demo account (`demo@example.com` / `password123`) with 8 categories and 40+ realistic expenses.

### Run Tests

```bash
cd backend
python -m pytest tests/ -v
```

---

## Architecture

```
React Frontend (UI only, no business logic)
        │  HTTP / JSON
Flask API Layer (routes, request validation)
        │
Business Logic Layer
  ├─ AuthService       – register, login, JWT
  ├─ CategoryService   – CRUD + deletion guard
  ├─ ExpenseService    – CRUD + validation + AI call
  ├─ AnalyticsService  – summaries, trends
  └─ AIService         – Groq API (graceful fallback)
        │
Repository Layer (thin SQLAlchemy abstraction)
        │
SQLite Database
```

Each layer has a single responsibility. Services never touch HTTP. Routes never touch the database directly.

### Observability

- **Request logging:** Every API request is logged with method, path, status code, and response time (ms).
- **Health check:** `GET /api/health` verifies app and database connectivity (returns 200 or 503).
- **Error logging:** All errors are logged with context before returning structured JSON responses.
- **AI observability:** All Groq API calls and responses are logged for debugging.

---

## Key Technical Decisions

### 1. SQLite Instead of PostgreSQL

- **Why:** Zero-config — reviewers can `git clone`, install, and run without Docker or a database server.
- **Trade-off:** Single-writer concurrency; not suitable for production multi-user deployment.
- **Migration path:** Change one line in `config.py` (`SQLALCHEMY_DATABASE_URI`) to point at PostgreSQL.

### 2. Repository Pattern for Data Access

- **Why:** Isolates SQLAlchemy queries, making services testable with in-memory databases and swappable if the ORM changes.
- **Trade-off:** More files, but each is ≤50 lines with a clear purpose.

### 3. AI Suggestions Stored Separately

- **Why:** The `ai_suggested_category_id` column lets users accept, override, or ignore AI suggestions without data loss. This also enables future accuracy analysis.
- **Trade-off:** Extra nullable FK on the expenses table.

### 4. AI Failures Never Block Core Functionality

- **Why:** `AIService` returns `None` on any failure (missing key, network error, bad response). Expense creation always succeeds.
- **Trade-off:** Users may not get suggestions when the API is down, but core workflows are unaffected.

### 5. Validation at Three Layers

| Layer | What it catches |
|-------|----------------|
| **Frontend** | Immediate feedback (empty fields, format) |
| **Marshmallow schemas** | Type safety, constraints (amount > 0, valid email) |
| **Database** | Foreign keys, unique constraints, NOT NULL |

- **Trade-off:** Some duplication across layers, but better UX and defense-in-depth.

### 6. Centralized Error Handling

- **Why:** `errors.py` defines structured error classes (`NotFoundError`, `BusinessRuleError`, etc.) with consistent JSON responses and logging.
- **Trade-off:** Every service raises domain errors instead of returning error tuples — cleaner but requires understanding the error hierarchy.

---

## AI Usage

### Auto-Categorization
When creating an expense, the backend sends the description + the user's category list to Groq. Groq returns a suggested `category_id`. The suggestion is shown in the UI with an "✨ AI" badge.

### Spending Insights
The dashboard's insights panel sends 30-day spending data to Groq for natural-language analysis (e.g., "You spent 40% more on dining this month").

### Code Generation (This Project)
See [GROQ.md](./GROQ.md) for a detailed log of what was AI-generated versus manually written.

---

## Testing

| Test File | Coverage |
|-----------|----------|
| `test_category_service.py` | Create, duplicate name, update, delete with/without expenses |
| `test_expense_service.py` | Create, amount > 0, date ≤ today, invalid category, CRUD |
| `test_auth_routes.py` | Register, duplicate email, validation, login, wrong password |
| `test_expense_routes.py` | Full CRUD via API, auth required, filters, validation |
| `test_analytics_routes.py` | Summary, insights, date filters, auth required, empty data |
| `test_ai_service.py` | Mocked Groq: success, no match, API failure, missing key |
| `test_health.py` | Health endpoint returns 200 with DB status |

**44 tests total**, all using an in-memory SQLite database for speed and isolation.

---

## What I'd Do Differently with More Time

- **Recurring expenses** — New table + service, existing code untouched
- **Bulk CSV import** — New endpoint, reuse `ExpenseService.create_expense`
- **Budget alerts** — New `Budget` model + background check
- **Multi-currency** — Add `currency` column, use exchange rate API
- **Caching** — Redis for analytics queries
- **CI/CD** — GitHub Actions running `pytest` on every push
- **Mobile-responsive refinement** — More breakpoints, native-feel interactions

---

## Project Structure

```
backend/
├── app/
│   ├── __init__.py       # Flask app factory
│   ├── config.py         # Environment config
│   ├── extensions.py     # SQLAlchemy, JWT, Migrate
│   ├── errors.py         # Centralized error handling
│   ├── models/           # User, Category, Expense
│   ├── repositories/     # Data access layer
│   ├── services/         # Business logic
│   ├── schemas/          # Marshmallow validation
│   └── routes/           # API endpoints (incl. health check)
├── tests/                # pytest suite (44 tests)
├── requirements.txt
└── run.py

frontend/
├── src/
│   ├── api/client.js     # Axios + JWT interceptor
│   ├── context/          # AuthContext
│   ├── pages/            # Dashboard, Expenses, Categories, Login, Register
│   ├── App.jsx           # Router + layout
│   └── index.css         # Dark premium theme
├── package.json
└── vite.config.js
```
