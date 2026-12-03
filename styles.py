"""
styles.py - Look and feel of Budget Buddy: logo, landing-page content and CSS.
Keeping the design in one file keeps app.py short and easy to read.
"""
import base64
from datetime import date

CONTACT_NAME = "Mahak Khatri"
CONTACT_PHONE = "9981071791"

# The logo is an SVG image: a purple rounded square with a gold rupee coin and a smile.
_LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#6366f1"/><stop offset="1" stop-color="#a855f7"/>
</linearGradient></defs>
<rect width="64" height="64" rx="16" fill="url(#g)"/>
<circle cx="32" cy="28" r="17" fill="#fde68a" stroke="#f59e0b" stroke-width="2"/>
<text x="32" y="36" font-size="22" font-weight="700" text-anchor="middle"
 fill="#b45309" font-family="Arial, sans-serif">&#8377;</text>
<path d="M21 50 Q32 58 43 50" stroke="#ffffff" stroke-width="3" fill="none"
 stroke-linecap="round"/></svg>"""

LOGO_URI = "data:image/svg+xml;base64," + base64.b64encode(_LOGO_SVG.encode()).decode()


def brand_html(size=56, light=False, centered=False, margin_bottom=18):
    """HTML for the logo + app name. light=True gives white text for dark backgrounds."""
    name_color = "#ffffff" if light else "#312e81"
    tag_color = "#e0e7ff" if light else "#6b7280"
    justify = "center" if centered else "flex-start"
    return (
        f'<div style="display:flex;align-items:center;justify-content:{justify};'
        f'gap:10px;margin-bottom:{margin_bottom}px;">'
        f'<img src="{LOGO_URI}" width="{size}" height="{size}" alt="Budget Buddy logo">'
        f'<div><div style="font-size:{round(size * 0.5)}px;font-weight:800;'
        f'color:{name_color};line-height:1.1;">Budget Buddy</div>'
        f'<div style="font-size:{max(round(size * 0.26), 11)}px;color:{tag_color};">'
        f'Smart money, simple life</div></div></div>'
    )


# ------------------------------------------------- landing page content ----
NAV_LINKS_HTML = (
    '<div class="nav-links"><a href="#features">Features</a>'
    '<a href="#how-it-works">How it works</a>'
    '<a href="#contact">Contact Us</a></div>'
)

FEATURES = [
    ("🔐", "Secure Login", "Passwords are salted and hashed, never stored as plain text."),
    ("👤", "Private Accounts", "Every user can see only their own transactions."),
    ("➕", "Quick Entry", "Add income and expenses with date, category and note."),
    ("📊", "Live Dashboard", "Total income, expenses and balance at a glance."),
    ("🍩", "Category Chart", "See which category takes the biggest share of your money."),
    ("📈", "Monthly Trends", "Compare income and expenses month by month."),
    ("🎯", "Monthly Budget", "Set a spending limit and track it with a progress bar."),
    ("⚠️", "Budget Alerts", "Colour-coded warnings as you get close to your limit."),
    ("📜", "Full History", "Browse every transaction in one clean table."),
    ("🔎", "Smart Filters", "Filter your records by type and category."),
    ("⬇️", "CSV Export", "Download your transactions for Excel or reports."),
    ("✨", "Demo Mode", "Load sample data to explore the app instantly."),
]

STEPS = [
    ("1", "Create your account", "Sign up in seconds. You are logged in automatically."),
    ("2", "Add your transactions", "Record your income and expenses as they happen."),
    ("3", "Track and improve", "Use the dashboard, charts and budget to spend smarter."),
]

TECH = ["Python", "Streamlit", "SQLite", "Pandas", "Matplotlib"]


def hero_html():
    """Left side of the landing page: headline, description and key points."""
    points = ["Secure personal account for every user",
              "Instant dashboard with charts and totals",
              "Monthly budget with spending alerts",
              "Export your data as a CSV file"]
    items = "".join(f"<li>✅ {p}</li>" for p in points)
    return (
        '<div class="badge">🌱 Free personal finance tracker</div>'
        '<div class="hero-title">Smart expense tracking for <span>everyday life</span></div>'
        '<div class="hero-text">Budget Buddy helps you record your income and expenses, '
        'set a monthly budget and see exactly where your money goes, with clear charts '
        'and simple reports.</div>'
        f'<ul class="hero-points">{items}</ul>'
    )


def contact_card_html():
    """Card showing the contact details."""
    return (
        '<div class="contact-card">'
        '<div class="contact-row"><div class="contact-icon">👤</div><div>'
        '<div class="contact-label">Name</div>'
        f'<div class="contact-value">{CONTACT_NAME}</div></div></div>'
        '<div class="contact-row"><div class="contact-icon">📞</div><div>'
        '<div class="contact-label">Contact number</div>'
        f'<div class="contact-value"><a href="tel:{CONTACT_PHONE}">{CONTACT_PHONE}</a></div>'
        '</div></div></div>'
    )


def sections_html():
    """Everything below the hero: features, how it works, built with, contact, footer."""
    features = "".join(
        f'<div class="feature"><div class="feature-icon">{icon}</div>'
        f'<div class="feature-title">{title}</div><div class="feature-desc">{desc}</div></div>'
        for icon, title, desc in FEATURES
    )
    steps = "".join(
        f'<div class="step"><div class="step-no">{no}</div>'
        f'<div class="feature-title">{title}</div><div class="feature-desc">{desc}</div></div>'
        for no, title, desc in STEPS
    )
    tech = "".join(f'<span class="chip">{name}</span>' for name in TECH)
    return (
        '<div id="features"></div>'
        '<div class="section-title">Everything you need to manage your money</div>'
        '<div class="section-sub">A complete personal finance toolkit, from daily expenses '
        'to monthly budgets.</div>'
        f'<div class="feature-grid">{features}</div>'
        '<div id="how-it-works"></div>'
        '<div class="section-title">How it works</div>'
        '<div class="section-sub">Get started in three simple steps.</div>'
        f'<div class="steps">{steps}</div>'
        '<div class="section-title">Built with</div>'
        f'<div class="chips">{tech}</div>'
        '<div id="contact"></div>'
        '<div class="section-title">Contact Us</div>'
        '<div class="section-sub">Have a question or feedback? Get in touch.</div>'
        f'{contact_card_html()}'
        f'<div class="footer">© {date.today().year} Budget Buddy | Personal Finance Management System</div>'
    )


# ------------------------------------------------------------------- CSS ----
GLOBAL_CSS = """<style>
#MainMenu, footer {visibility: hidden;}
html {font-size: 15px;}
.stApp, [data-testid="stAppViewContainer"] {background: radial-gradient(circle at 88% 6%, #d1fae5 0%, rgba(209,250,229,0) 38%), radial-gradient(circle at 8% 30%, #e0e7ff 0%, rgba(224,231,255,0) 40%), #ffffff;}
[data-testid="stMain"] {scroll-behavior: smooth;}
.block-container {padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1150px;}
.stApp h1 {font-size: 1.7rem !important;}
.stApp h2 {font-size: 1.4rem !important; font-weight: 700 !important;}
.stApp h3 {font-size: 1.15rem !important;}
.stApp h5 {font-size: 1rem !important;}
h1, h2, h3, h5 {color: #1e1b4b;}

section[data-testid="stSidebar"] {background: linear-gradient(180deg, #4338ca 0%, #7c3aed 100%);}
section[data-testid="stSidebar"] * {color: #ffffff !important;}
section[data-testid="stSidebar"] hr {border-color: rgba(255,255,255,0.25);}
section[data-testid="stSidebar"] div[role="radiogroup"] label {padding: 8px 12px; border-radius: 10px;}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {background: rgba(255,255,255,0.15);}
section[data-testid="stSidebar"] button {background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.45); border-radius: 10px;}
section[data-testid="stSidebar"] button:hover {background: rgba(255,255,255,0.28);}

.stButton > button, div[data-testid="stFormSubmitButton"] > button {border-radius: 10px; font-weight: 600; padding: 0.45rem 1.2rem;}
div[data-testid="stFormSubmitButton"] > button {width: 100%;}
button[kind="primary"], button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {background: linear-gradient(90deg, #6366f1, #8b5cf6); color: #ffffff; border: none;}

.card {padding: 16px 20px; border-radius: 14px; border-left: 6px solid; margin-bottom: 14px;}
.card .label {color: #4b5563; font-size: 0.9rem; margin: 0;}
.card .value {color: #111827; font-size: 1.5rem; font-weight: 700; margin: 2px 0 0 0;}
.budget-box {background: #ffffff; border: 1px solid #e5e7eb; border-radius: 14px; padding: 16px 20px; margin-bottom: 14px;}
.budget-head {display: flex; justify-content: space-between; color: #1f2937; font-weight: 600; margin-bottom: 8px;}
.bar {background: #e5e7eb; border-radius: 999px; height: 12px; overflow: hidden;}
.bar-fill {height: 12px; border-radius: 999px;}
.budget-msg {color: #4b5563; margin: 8px 0 0 0; font-size: 0.9rem;}

.section-title {text-align: center; font-size: 1.5rem; font-weight: 700; color: #111827; margin: 56px 0 6px 0; scroll-margin-top: 20px;}
.section-sub {text-align: center; color: #6b7280; font-size: 0.95rem; margin-bottom: 8px;}
.feature-grid {display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 18px;}
.feature, .step {background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 14px 16px; box-shadow: 0 1px 4px rgba(17,24,39,0.04);}
.feature-icon {font-size: 1.4rem; margin-bottom: 4px;}
.feature-title {color: #111827; font-size: 0.95rem; font-weight: 600; margin-bottom: 2px;}
.feature-desc {color: #6b7280; font-size: 0.85rem; line-height: 1.45;}
.steps {display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 18px;}
.step-no {width: 30px; height: 30px; border-radius: 50%; background: linear-gradient(90deg, #6366f1, #8b5cf6); color: #ffffff; font-weight: 700; display: flex; align-items: center; justify-content: center; margin-bottom: 8px;}
.chips {display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-top: 14px;}
.chip {background: #eef2ff; color: #4338ca; border-radius: 999px; padding: 6px 16px; font-size: 0.9rem; font-weight: 600;}
.contact-card {max-width: 460px; margin: 18px auto 0 auto; background: #ffffff; border: 1px solid #e5e7eb; border-radius: 14px; padding: 8px 22px; box-shadow: 0 6px 20px rgba(99,102,241,0.10);}
.contact-row {display: flex; align-items: center; gap: 14px; padding: 12px 0;}
.contact-row + .contact-row {border-top: 1px solid #f1f5f9;}
.contact-icon {width: 40px; height: 40px; border-radius: 10px; background: #eef2ff; display: flex; align-items: center; justify-content: center; font-size: 1.2rem;}
.contact-label {color: #6b7280; font-size: 0.8rem;}
.contact-value {color: #111827; font-size: 1.05rem; font-weight: 600;}
.contact-value a {color: #4338ca; text-decoration: none;}
.footer {text-align: center; color: #9ca3af; font-size: 0.85rem; margin-top: 48px; padding-top: 16px; border-top: 1px solid #e5e7eb;}
@media (max-width: 900px) {.feature-grid {grid-template-columns: repeat(2, 1fr);} .steps {grid-template-columns: 1fr;}}
</style>"""

LANDING_CSS = """<style>
header[data-testid="stHeader"] {display: none;}
.block-container {padding-top: 1rem;}
.st-key-navbar {background: rgba(255,255,255,0.92); border: 1px solid #eef0f6; border-radius: 14px; padding: 8px 18px; box-shadow: 0 2px 14px rgba(99,102,241,0.08); margin-bottom: 28px;}
.nav-links {display: flex; gap: 28px; justify-content: center;}
.nav-links a {color: #4b5563 !important; text-decoration: none !important; font-weight: 500; font-size: 0.95rem;}
.nav-links a:hover {color: #6366f1 !important;}
.st-key-auth_card {background: #ffffff; border: 1px solid #eef0f6; border-radius: 16px; padding: 22px 24px; box-shadow: 0 10px 30px rgba(99,102,241,0.12);}
.auth-title {color: #111827; font-size: 1.25rem; font-weight: 700;}
.auth-sub {color: #6b7280; font-size: 0.9rem; margin-bottom: 8px;}
.badge {display: inline-block; background: #d1fae5; color: #047857; border-radius: 999px; padding: 4px 14px; font-size: 0.85rem; font-weight: 600;}
.hero-title {font-size: 2rem; font-weight: 800; line-height: 1.2; color: #111827; margin: 12px 0 10px 0;}
.hero-title span {color: #10b981;}
.hero-text {color: #4b5563; font-size: 1rem; line-height: 1.6; margin-bottom: 12px;}
.hero-points {list-style: none; padding: 0; margin: 0;}
.hero-points li {color: #374151; font-size: 0.95rem; margin: 7px 0;}
</style>"""
