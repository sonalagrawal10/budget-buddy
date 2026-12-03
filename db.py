"""
db.py - Database layer of Budget Buddy.

This module is the ONLY place that talks to SQLite. It creates the tables and
provides small functions to read and write users and transactions.
All queries use "?" placeholders (parameterised queries) so that user input
can never change the meaning of an SQL statement (prevents SQL injection).
"""
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

# The database file is created automatically next to this script.
DB_PATH = Path(__file__).parent / "budget_buddy.db"


def get_connection():
    """Open a new connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")  # enforce user_id references
    return conn


def init_db():
    """Create the tables if they do not exist yet (runs on every app start)."""
    with closing(get_connection()) as conn, conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name       TEXT NOT NULL,
                username        TEXT NOT NULL UNIQUE,
                password_hash   TEXT NOT NULL,
                salt            TEXT NOT NULL,
                monthly_budget  REAL NOT NULL DEFAULT 0,
                created_at      TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS transactions (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id   INTEGER NOT NULL REFERENCES users(id),
                type      TEXT NOT NULL CHECK (type IN ('Income', 'Expense')),
                amount    REAL NOT NULL CHECK (amount > 0),
                category  TEXT NOT NULL,
                date      TEXT NOT NULL,   -- stored as YYYY-MM-DD
                note      TEXT DEFAULT ''
            );
            """
        )


# ----------------------------------------------------------------- users ----
def create_user(full_name, username, password_hash, salt):
    """Insert a new user. Returns False if the username is already taken."""
    try:
        with closing(get_connection()) as conn, conn:
            conn.execute(
                "INSERT INTO users (full_name, username, password_hash, salt, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (full_name, username, password_hash, salt, date.today().isoformat()),
            )
        return True
    except sqlite3.IntegrityError:  # UNIQUE constraint on username failed
        return False


def get_user(username):
    """Return the user as a dictionary, or None if the username does not exist."""
    with closing(get_connection()) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT id, full_name, username, password_hash, salt "
            "FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    return dict(row) if row else None


def get_monthly_budget(user_id):
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT monthly_budget FROM users WHERE id = ?", (user_id,)
        ).fetchone()
    return float(row[0]) if row else 0.0


def set_monthly_budget(user_id, amount):
    with closing(get_connection()) as conn, conn:
        conn.execute(
            "UPDATE users SET monthly_budget = ? WHERE id = ?", (amount, user_id)
        )


# ---------------------------------------------------------- transactions ----
def add_transaction(user_id, t_type, amount, category, t_date, note=""):
    with closing(get_connection()) as conn, conn:
        conn.execute(
            "INSERT INTO transactions (user_id, type, amount, category, date, note) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, t_type, amount, category, str(t_date), note),
        )


def get_transactions(user_id):
    """Return all transactions of one user as a pandas DataFrame (newest first)."""
    with closing(get_connection()) as conn:
        return pd.read_sql_query(
            "SELECT id, type, amount, category, date, note FROM transactions "
            "WHERE user_id = ? ORDER BY date DESC, id DESC",
            conn,
            params=(user_id,),
        )


def delete_transaction(user_id, transaction_id):
    # user_id is checked too, so a user can only delete their own records.
    with closing(get_connection()) as conn, conn:
        conn.execute(
            "DELETE FROM transactions WHERE id = ? AND user_id = ?",
            (transaction_id, user_id),
        )


def add_sample_data(user_id):
    """Insert demo transactions (relative to today) so the app can be demonstrated."""
    # (type, amount, category, days ago, note)
    samples = [
        ("Income", 12000, "Pocket money", 36, "Monthly allowance"),
        ("Income", 12000, "Pocket money", 6, "Monthly allowance"),
        ("Income", 3000, "Gift", 20, "Birthday gift"),
        ("Expense", 4500, "Rent", 34, "Hostel rent"),
        ("Expense", 4500, "Rent", 4, "Hostel rent"),
        ("Expense", 850, "Food", 31, "Groceries"),
        ("Expense", 620, "Food", 12, "Dinner with friends"),
        ("Expense", 240, "Food", 2, "Lunch"),
        ("Expense", 1200, "Shopping", 15, "New shoes"),
        ("Expense", 400, "Travel", 9, "Bus pass"),
        ("Expense", 350, "Travel", 1, "Auto and metro"),
        ("Expense", 599, "Bills", 7, "Mobile recharge"),
        ("Expense", 450, "Entertainment", 5, "Movie night"),
        ("Expense", 1800, "Education", 22, "Course books"),
    ]
    today = date.today()
    rows = [
        (user_id, t, amt, cat, (today - timedelta(days=d)).isoformat(), note)
        for t, amt, cat, d, note in samples
    ]
    with closing(get_connection()) as conn, conn:
        conn.executemany(
            "INSERT INTO transactions (user_id, type, amount, category, date, note) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            rows,
        )
