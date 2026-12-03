"""
app.py - Budget Buddy: a personal finance management web application.

This is the UI layer (Streamlit). It only draws pages and calls the other
modules:  db.py (database) | auth.py (login) | logic.py (calculations, charts)
          styles.py (logo and CSS)

Run with:  python -m streamlit run app.py
"""
import html
from datetime import date

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import auth
import db
import logic
import styles

EXPENSE_CATEGORIES = ["Food", "Travel", "Rent", "Shopping", "Bills",
                      "Education", "Entertainment", "Other"]
INCOME_CATEGORIES = ["Salary", "Pocket money", "Gift", "Other"]

st.set_page_config(page_title="Budget Buddy", page_icon="💰", layout="wide")
db.init_db()
st.markdown(styles.GLOBAL_CSS, unsafe_allow_html=True)


# ------------------------------------------------------- helper functions ----
def show_figure(fig):
    """Display a Matplotlib figure and free its memory."""
    st.pyplot(fig)
    plt.close(fig)


def stat_card(label, value, icon, background, accent):
    """A coloured summary card (income / expense / balance)."""
    st.markdown(
        f'<div class="card" style="background:{background};border-color:{accent};">'
        f'<p class="label">{icon} {label}</p><p class="value">₹{value:,.0f}</p></div>',
        unsafe_allow_html=True,
    )


def budget_bar(status, spent, budget):
    """Progress bar showing how much of the monthly budget is used."""
    colors = {"safe": "#10b981", "warning": "#f59e0b", "danger": "#ef4444"}
    width = min(status["percent"], 100)
    st.markdown(
        f'<div class="budget-box"><div class="budget-head"><span>🎯 Monthly budget</span>'
        f'<span>₹{spent:,.0f} of ₹{budget:,.0f}</span></div>'
        f'<div class="bar"><div class="bar-fill" style="width:{width:.0f}%;'
        f'background:{colors[status["level"]]};"></div></div>'
        f'<p class="budget-msg">{status["message"]}</p></div>',
        unsafe_allow_html=True,
    )


def format_transactions(df):
    """Prepare the raw database table for display (readable columns)."""
    return pd.DataFrame({
        "ID": "T" + df["id"].astype(str).str.zfill(3),
        "Date": pd.to_datetime(df["date"]).dt.strftime("%d-%m-%Y"),
        "Type": df["type"].map({"Income": "🟢 Income", "Expense": "🔴 Expense"}),
        "Category": df["category"],
        "Amount": df["amount"],
        "Note": df["note"],
    })


AMOUNT_COLUMN = {"Amount": st.column_config.NumberColumn("Amount", format="₹%.0f")}


# --------------------------------------------------------- landing page ----
def login_form():
    """Login form shown inside the card on the landing page."""
    st.markdown('<div class="auth-title">Welcome back 👋</div>'
                '<div class="auth-sub">Log in to continue to your dashboard.</div>',
                unsafe_allow_html=True)
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password",
                                 placeholder="Enter your password")
        login_clicked = st.form_submit_button("Login", type="primary")
    if login_clicked:
        user = auth.login_user(username, password)
        if user:
            st.session_state["user"] = user
            st.rerun()
        else:
            st.error("Incorrect username or password.")
    st.caption("New to Budget Buddy?")
    if st.button("Create a free account", key="to_signup"):
        st.session_state["auth_view"] = "signup"
        st.rerun()


def signup_form():
    """Sign-up form. After a successful sign up the user is logged in automatically."""
    st.markdown('<div class="auth-title">Create your free account</div>'
                '<div class="auth-sub">It takes less than a minute.</div>',
                unsafe_allow_html=True)
    with st.form("signup_form"):
        full_name = st.text_input("Full name", placeholder="e.g. Priya Sharma")
        new_username = st.text_input("Choose a username", placeholder="e.g. priya_s")
        new_password = st.text_input("Create a password", type="password",
                                     placeholder="At least 6 characters")
        confirm = st.text_input("Confirm password", type="password",
                                placeholder="Re-enter your password")
        signup_clicked = st.form_submit_button("Create account", type="primary")
    if signup_clicked:
        ok, errors = auth.register_user(full_name, new_username, new_password, confirm)
        if ok:
            # Log the new user in straight away (no second login needed).
            st.session_state["user"] = auth.login_user(new_username, new_password)
            st.session_state["welcome"] = True
            st.rerun()
        else:
            for message in errors:
                st.error(message)
    st.caption("Already have an account?")
    if st.button("Log in instead", key="to_login"):
        st.session_state["auth_view"] = "login"
        st.rerun()


def landing_page():
    """Public home page: navbar with Login / Sign Up, hero, features and contact."""
    st.markdown(styles.LANDING_CSS, unsafe_allow_html=True)
    st.session_state.setdefault("auth_view", "login")

    # Top navigation bar
    with st.container(key="navbar"):
        brand_col, links_col, login_col, signup_col = st.columns(
            [2.2, 3.2, 0.9, 1.1], vertical_alignment="center")
        brand_col.markdown(styles.brand_html(size=38, margin_bottom=0),
                           unsafe_allow_html=True)
        links_col.markdown(styles.NAV_LINKS_HTML, unsafe_allow_html=True)
        if login_col.button("Login", key="nav_login"):
            st.session_state["auth_view"] = "login"
        if signup_col.button("Sign Up", key="nav_signup", type="primary"):
            st.session_state["auth_view"] = "signup"

    # Hero: introduction on the left, login / sign-up card on the right
    left, right = st.columns([1.2, 1], gap="large", vertical_alignment="center")
    left.markdown(styles.hero_html(), unsafe_allow_html=True)
    with right:
        with st.container(key="auth_card"):
            if st.session_state["auth_view"] == "login":
                login_form()
            else:
                signup_form()

    # Features, how it works, contact details and footer
    st.markdown(styles.sections_html(), unsafe_allow_html=True)


# -------------------------------------------------------------- sidebar ----
def sidebar(user):
    """Navigation menu and logout button. Returns the selected page name."""
    with st.sidebar:
        st.markdown(styles.brand_html(size=44, light=True), unsafe_allow_html=True)
        st.markdown(f"Welcome, **{html.escape(user['full_name'])}** 👋")
        st.markdown("---")
        choice = st.radio("Navigation", list(PAGES), label_visibility="collapsed")
        st.markdown("---")
        if st.button("🚪 Logout"):
            st.session_state["user"] = None
            st.rerun()
    return choice


# ------------------------------------------------------------ dashboard ----
def dashboard_page(user):
    st.markdown("## 📊 Dashboard")
    df = db.get_transactions(user["id"])

    if df.empty:
        st.info("You have no transactions yet. Add your first one, "
                "or load sample data to explore the app.")
        if st.button("✨ Load sample data", type="primary"):
            db.add_sample_data(user["id"])
            st.rerun()
        return

    summary = logic.calculate_summary(df)
    c1, c2, c3 = st.columns(3)
    with c1:
        stat_card("Total income", summary["income"], "💵", "#d1fae5", "#10b981")
    with c2:
        stat_card("Total expenses", summary["expense"], "💸", "#fee2e2", "#ef4444")
    with c3:
        stat_card("Balance", summary["balance"], "🏦", "#e0e7ff", "#6366f1")

    budget = db.get_monthly_budget(user["id"])
    status = logic.budget_status(logic.month_expense(df), budget)
    if status:
        budget_bar(status, logic.month_expense(df), budget)
    else:
        st.caption("Tip: set a monthly budget on the Budget page to track your spending limit.")

    spending = logic.category_spending(df)
    if not spending.empty:
        st.info(f"💡 Your highest spending category is **{spending.index[0]}** "
                f"(₹{spending.iloc[0]:,.0f}).")

    left, right = st.columns(2)
    with left:
        st.markdown("##### Spending by category")
        if spending.empty:
            st.caption("No expenses recorded yet.")
        else:
            show_figure(logic.donut_chart(spending))
    with right:
        st.markdown("##### Monthly income vs expenses")
        show_figure(logic.monthly_bar_chart(df))

    st.markdown("##### Recent transactions")
    st.dataframe(format_transactions(df.head(5)), hide_index=True,
                 column_config=AMOUNT_COLUMN)


# ------------------------------------------------------- add transaction ----
def add_transaction_page(user):
    st.markdown("## ➕ Add Transaction")
    # The type is chosen outside the form so the category list can change with it.
    t_type = st.radio("Transaction type", ["Expense", "Income"], horizontal=True)
    categories = EXPENSE_CATEGORIES if t_type == "Expense" else INCOME_CATEGORIES

    with st.form("add_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        amount = c1.number_input("Amount (₹)", min_value=0.0, step=10.0, format="%.2f")
        category = c2.selectbox("Category", categories)
        t_date = c1.date_input("Date", value=date.today(), max_value=date.today())
        note = c2.text_input("Note (optional)", placeholder="e.g. Lunch with friends")
        saved = st.form_submit_button("💾 Save transaction", type="primary")

    if saved:
        errors = logic.validate_transaction(amount, category, t_date)
        if errors:
            for message in errors:
                st.error(message)
        else:
            db.add_transaction(user["id"], t_type, amount, category, t_date, note)
            st.success(f"{t_type} of ₹{amount:,.0f} saved successfully! ✅")


# -------------------------------------------------------------- history ----
def history_page(user):
    st.markdown("## 📜 Transaction History")
    df = db.get_transactions(user["id"])
    if df.empty:
        st.info("No transactions yet. Use 'Add Transaction' to create your first one.")
        return

    f1, f2 = st.columns(2)
    type_filter = f1.selectbox("Type", ["All", "Income", "Expense"])
    category_filter = f2.multiselect("Category", sorted(df["category"].unique()))
    filtered = logic.filter_transactions(df, type_filter, category_filter)

    if filtered.empty:
        st.warning("No transactions match these filters.")
        return

    st.caption(f"Showing {len(filtered)} of {len(df)} transactions")
    table = format_transactions(filtered)
    st.dataframe(table, hide_index=True, column_config=AMOUNT_COLUMN)

    st.download_button("⬇️ Download as CSV", table.to_csv(index=False).encode("utf-8"),
                       "budget_buddy_transactions.csv", "text/csv")

    with st.expander("🗑️ Delete a transaction"):
        chosen = st.selectbox("Select transaction ID", table["ID"].tolist())
        if st.button("Delete selected transaction"):
            db.delete_transaction(user["id"], int(chosen[1:]))
            st.rerun()


# --------------------------------------------------------------- budget ----
def budget_page(user):
    st.markdown("## 🎯 Monthly Budget")
    current = db.get_monthly_budget(user["id"])

    with st.form("budget_form"):
        new_budget = st.number_input("Monthly spending limit (₹)", min_value=0.0,
                                     value=float(current), step=500.0)
        saved = st.form_submit_button("💾 Save budget", type="primary")
    if saved:
        db.set_monthly_budget(user["id"], new_budget)
        current = new_budget
        st.success("Budget saved!")

    df = db.get_transactions(user["id"])
    spent = logic.month_expense(df) if not df.empty else 0.0
    status = logic.budget_status(spent, current)
    if status:
        budget_bar(status, spent, current)
    else:
        st.info("Enter an amount above to start tracking your monthly budget.")


# -------------------------------------------------------------- contact ----
def contact_page(user):
    st.markdown("## 📞 Contact Us")
    st.caption("Have a question or feedback? Get in touch.")
    st.markdown(styles.contact_card_html(), unsafe_allow_html=True)


PAGES = {
    "📊 Dashboard": dashboard_page,
    "➕ Add Transaction": add_transaction_page,
    "📜 History": history_page,
    "🎯 Budget": budget_page,
    "📞 Contact Us": contact_page,
}


def main():
    user = st.session_state.get("user")
    if user is None:
        landing_page()
        return
    choice = sidebar(user)
    if st.session_state.pop("welcome", False):
        st.success(f"Welcome to Budget Buddy, {user['full_name']}! Your account is ready. "
                   "Start by adding your first transaction.")
    PAGES[choice](user)


main()
