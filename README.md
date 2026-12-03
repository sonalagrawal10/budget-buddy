# Budget Buddy - Personal Finance Management System

Budget Buddy lets a user create an account, record income and expenses,
set a monthly budget, and understand spending through summaries and charts.

## How to run
1. Install Python 3.10 or newer.
2. Open a terminal in this folder and run: `pip install -r requirements.txt`
3. Start the app: `python -m streamlit run app.py`
4. Open http://localhost:8501, create an account on the Sign Up tab, then log in.
   On an empty Dashboard, click "Load sample data" to see the app with demo data.

## Technology stack
Python | Streamlit (web UI) | SQLite (database) | Pandas (data processing) | Matplotlib (charts)

## Project structure
| File | Responsibility |
|---|---|
| `app.py` | Pages and navigation (UI layer) |
| `auth.py` | Registration, login, password hashing |
| `logic.py` | Validation, calculations, budget status, charts |
| `db.py` | SQLite tables and all SQL queries (database layer) |
| `styles.py` | Logo, landing-page content (features, contact details) and CSS |
| `.streamlit/config.toml` | Light theme and primary colour |

## Features
- Landing page with navbar (Login / Sign Up), feature overview, how it works and Contact Us
- Secure sign up and login (salted PBKDF2-SHA256 password hashing); users are logged in automatically after sign up
- Every user sees only their own data
- Add income and expenses with date, amount, category and note
- Dashboard: total income, expenses, balance, category donut chart, monthly bar chart
- History with filters, CSV download and delete
- Monthly budget with a colour-coded progress bar

## Database design
users(id, full_name, username UNIQUE, password_hash, salt, monthly_budget, created_at)
transactions(id, user_id -> users.id, type, amount, category, date, note)

## Workflow
User input -> Validation (logic.py) -> Processing (Pandas) -> Database (SQLite) -> Dashboard (charts)
