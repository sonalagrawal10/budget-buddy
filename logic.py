"""
logic.py - Business logic of Budget Buddy.

Validation, calculations (with Pandas) and chart creation (with Matplotlib).
This module does not know about the database or about Streamlit, so every
function can be tested on its own.
"""
from datetime import date as date_type

import matplotlib.pyplot as plt
import pandas as pd

GREEN, RED, GRAY = "#10b981", "#ef4444", "#888888"
PALETTE = ["#6366f1", "#10b981", "#f59e0b", "#ef4444", "#06b6d4",
           "#ec4899", "#8b5cf6", "#84cc16", "#f97316"]


# ------------------------------------------------------------ validation ----
def validate_transaction(amount, category, date):
    """Return a list of error messages (empty list = valid transaction)."""
    errors = []
    if amount is None or amount <= 0:
        errors.append("Amount must be greater than zero.")
    if not category or not category.strip():
        errors.append("Please select a category.")
    if date is None:
        errors.append("Date is required.")
    elif date > date_type.today():
        errors.append("Future dates are not allowed.")
    return errors


# ---------------------------------------------------------- calculations ----
def calculate_summary(df):
    """Total income, total expense and balance."""
    income = df.loc[df["type"] == "Income", "amount"].sum()
    expense = df.loc[df["type"] == "Expense", "amount"].sum()
    return {"income": float(income), "expense": float(expense),
            "balance": float(income - expense)}


def category_spending(df):
    """Total expense per category, largest first."""
    expenses = df[df["type"] == "Expense"]
    return expenses.groupby("category")["amount"].sum().sort_values(ascending=False)


def month_expense(df):
    """Total expense of the current month."""
    today = date_type.today()
    dates = pd.to_datetime(df["date"])
    mask = (df["type"] == "Expense") & (dates.dt.year == today.year) \
        & (dates.dt.month == today.month)
    return float(df.loc[mask, "amount"].sum())


def budget_status(spent, budget):
    """Compare this month's spending with the budget. Returns None if no budget is set."""
    if budget <= 0:
        return None
    percent = spent / budget * 100
    remaining = budget - spent
    if percent < 70:
        level, message = "safe", f"Great job! You have used {percent:.0f}% of your budget. ₹{remaining:,.0f} left."
    elif percent < 100:
        level, message = "warning", f"Careful! You have used {percent:.0f}% of your budget. Only ₹{remaining:,.0f} left."
    else:
        level, message = "danger", f"Budget exceeded by ₹{-remaining:,.0f}. Try to cut down expenses."
    return {"percent": percent, "remaining": remaining, "level": level, "message": message}


def filter_transactions(df, type_filter="All", categories=None):
    """Filter the transaction table by type and/or category."""
    result = df
    if type_filter != "All":
        result = result[result["type"] == type_filter]
    if categories:
        result = result[result["category"].isin(categories)]
    return result


# ---------------------------------------------------------------- charts ----
def donut_chart(spending):
    """Donut chart of expenses by category."""
    fig, ax = plt.subplots(figsize=(5, 4))
    fig.patch.set_alpha(0)
    wedges, _, autotexts = ax.pie(
        spending, autopct="%1.0f%%", startangle=90, pctdistance=0.8,
        colors=PALETTE[: len(spending)],
        wedgeprops={"width": 0.4, "edgecolor": "white", "linewidth": 2},
    )
    for text in autotexts:
        text.set_color("white")
        text.set_fontsize(9)
    ax.legend(wedges, spending.index, loc="center left",
              bbox_to_anchor=(1, 0.5), frameon=False, labelcolor=GRAY)
    return fig


def monthly_bar_chart(df):
    """Grouped bar chart: income vs expense for every month."""
    data = df.copy()
    dates = pd.to_datetime(data["date"])
    data["month"] = dates.dt.strftime("%b %Y")
    data["_order"] = dates.dt.to_period("M")
    monthly = (
        data.pivot_table(index=["_order", "month"], columns="type",
                         values="amount", aggfunc="sum", fill_value=0)
        .reset_index(level=0, drop=True)
    )
    for column in ("Income", "Expense"):  # a month may have only one type
        if column not in monthly:
            monthly[column] = 0

    fig, ax = plt.subplots(figsize=(5, 4))
    monthly[["Income", "Expense"]].plot(kind="bar", ax=ax, color=[GREEN, RED],
                                        width=0.7, rot=0)
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRAY)
    ax.tick_params(colors=GRAY, length=0)
    ax.set_xlabel("")
    ax.legend(frameon=False, labelcolor=GRAY)
    return fig
