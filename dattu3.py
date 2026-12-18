
import streamlit as st
import sqlite3
import hashlib
import secrets
import re
import html
import sys
import os
import time
import threading
import smtplib
from email.message import EmailMessage
from pathlib import Path
from dotenv import load_dotenv
from datetime import date, datetime, timedelta, time as datetime_time
from dotenv import load_dotenv


# =====================================================
# 1. CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Project Time Capsule",
    page_icon="⏳",
    layout="wide"
)

BASE_DIR = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)

# Load private email credentials from the separate .env file.
load_dotenv(BASE_DIR / ".env")

DB = BASE_DIR / "time_capsule.db"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

TODAY = date.today()

# Email settings are read from environment variables. Never hard-code passwords.
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
EMAIL_FROM = os.getenv("EMAIL_FROM", SMTP_USER)
REMINDER_LEAD_HOURS = 24

# =====================================================
# 2. COSMIC BLUE & GOLD TIME CAPSULE THEME
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --space: #03091f;
    --deep-blue: #061b49;
    --royal-blue: #0755bd;
    --electric: #16cfff;
    --ice: #c8f5ff;
    --gold: #ffc44d;
    --gold-light: #fff0ae;
    --violet: #7147d8;
}

.stApp {
    background:
        radial-gradient(ellipse at 50% -12%, rgba(0,174,255,.34), transparent 42%),
        radial-gradient(ellipse at 5% 35%, rgba(38,91,255,.24), transparent 36%),
        radial-gradient(ellipse at 95% 72%, rgba(117,49,220,.20), transparent 34%),
        linear-gradient(145deg, #020718 0%, #061b49 48%, #080d2d 100%);
    background-attachment: fixed;
    color: #eaf8ff;
    font-family: Inter, sans-serif;
}

/* Subtle cosmic glow behind the application */
.stApp:before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    opacity: .34;
    background-image:
        radial-gradient(2px 2px at 12% 18%, #b9f5ff 55%, transparent 60%),
        radial-gradient(1.5px 1.5px at 78% 12%, #fff1b5 55%, transparent 60%),
        radial-gradient(2px 2px at 88% 62%, #75dfff 55%, transparent 60%),
        radial-gradient(1px 1px at 32% 78%, #fff 55%, transparent 60%),
        radial-gradient(1.5px 1.5px at 58% 42%, #8ceaff 55%, transparent 60%);
    background-size: 260px 230px;
    animation: starDrift 24s linear infinite;
}

@keyframes starDrift {
    from { background-position: 0 0; }
    to { background-position: 260px 230px; }
}

h1,h2,h3,h4 {
    color: #d9f7ff !important;
}

/* TOP CAPSULE HEADING */
.top-capsule {
    position: relative;
    overflow: hidden;
    isolation: isolate;
    text-align: center;
    padding: 34px 18px;
    margin: 10px 0 25px;
    border-radius: 26px;
    background:
        radial-gradient(ellipse at 50% 120%, rgba(0,191,255,.28), transparent 55%),
        linear-gradient(125deg, rgba(3,15,48,.97), rgba(8,48,112,.94), rgba(26,17,75,.96));
    border: 1px solid rgba(51,213,255,.72);
    box-shadow: 0 0 18px rgba(0,190,255,.22), inset 0 0 28px rgba(0,126,255,.12), 0 15px 38px rgba(0,0,0,.3);
    animation: fadeDown 1s ease, capsuleFloat 5s ease-in-out infinite;
    transition: transform .4s ease, box-shadow .4s ease, border-color .4s ease;
}

.top-capsule:hover {
    transform: translateY(-5px) scale(1.012);
    border-color: var(--gold-light);
    box-shadow: 0 0 22px rgba(22,207,255,.55), 0 0 42px rgba(255,196,77,.24), inset 0 0 30px rgba(0,174,255,.2);
}

.top-capsule h1 {
    color: #ffd36c !important;
    font-size: clamp(27px,4.5vw,44px);
    font-weight: 900;
    letter-spacing: 1px;
    text-shadow: 0 2px 0 #8b4d05, 0 0 16px rgba(255,192,63,.48);
    transition: .4s ease;
}

.top-capsule:hover h1 {
    letter-spacing: 3px;
    text-shadow: 0 0 12px #fff0ae, 0 0 26px #ffb52e;
}

.top-capsule p {
    color: #d9f6ff;
}

/* Animated light sweep */
.top-capsule:before {
    content: "";
    position: absolute;
    top: -20%;
    left: -120%;
    width: 58%;
    height: 145%;
    z-index: -1;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,.22), rgba(77,220,255,.12), transparent);
    transform: skewX(-25deg);
    animation: capsuleShine 6s ease-in-out infinite;
    pointer-events: none;
}

.top-capsule:after {
    content: "⏳";
    position: absolute;
    right: 4%;
    bottom: -28px;
    font-size: clamp(60px, 9vw, 100px);
    opacity: .12;
    filter: drop-shadow(0 0 14px #1bcfff);
    transform: rotate(-12deg);
    animation: hourglassPulse 3s ease-in-out infinite;
    pointer-events: none;
}

@keyframes capsuleShine {
    0%, 55% { left: -120%; }
    85%, 100% { left: 150%; }
}

@keyframes capsuleFloat {
    0%,100% { transform: translateY(0); }
    50% { transform: translateY(-5px); }
}

@keyframes hourglassPulse {
    0%,100% { transform: rotate(-12deg) scale(1); opacity: .10; }
    50% { transform: rotate(8deg) scale(1.12); opacity: .22; }
}

@keyframes fadeDown {
    from {opacity:0; transform:translateY(-20px);}
    to {opacity:1; transform:translateY(0);}
}

/* Glass cards with glowing cyan/gold edges */
.panel,.metric,.capsule-card {
    background:
        linear-gradient(145deg, rgba(12,48,101,.88), rgba(9,20,57,.94));
    border: 1px solid rgba(45,202,255,.36);
    border-radius: 20px;
    padding: 20px;
    margin-bottom: 15px;
    transition: transform .35s ease, box-shadow .35s ease, border-color .35s ease, background .35s ease;
    position: relative;
    overflow: hidden;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.07), 0 10px 24px rgba(0,0,0,.18);
}

.panel:before,.metric:before,.capsule-card:before {
    content: "";
    position: absolute;
    top: 0;
    left: -110%;
    width: 70%;
    height: 2px;
    background: linear-gradient(90deg, transparent, #8ff1ff, #ffd36c, transparent);
    transition: left .65s ease;
}

.panel:hover:before,.metric:hover:before,.capsule-card:hover:before {
    left: 130%;
}

.panel:hover,.metric:hover,.capsule-card:hover {
    transform: translateY(-7px) scale(1.012);
    border-color: rgba(255,205,91,.9);
    background: linear-gradient(145deg, rgba(12,65,127,.96), rgba(23,26,83,.98));
    box-shadow: 0 0 18px rgba(20,198,255,.24), 0 0 28px rgba(255,190,61,.16), 0 18px 35px rgba(0,0,0,.3);
}

.metric .number {
    font-size: 29px;
    font-weight: 900;
    color: #ffd36c;
    text-shadow: 0 0 14px rgba(255,194,71,.25);
}

.metric .label {
    color: #bcecff;
    font-size: 13px;
}

.gold-title {
    font-size: 23px;
    font-weight: 800;
    color: #ffd36c;
    text-shadow: 0 0 12px rgba(255,196,77,.2);
}

.success-card {
    padding: 28px;
    text-align: center;
    border-radius: 22px;
    background: radial-gradient(circle at top, rgba(0,190,255,.25), transparent 60%), linear-gradient(120deg,#082b68,#19154f);
    border: 1px solid #ffd36c;
    box-shadow: 0 0 22px rgba(0,190,255,.25), 0 0 28px rgba(255,190,61,.18);
    animation: successPop .7s ease, successGlow 3s ease-in-out infinite;
}

@keyframes successPop {
    0% {transform:scale(.65);opacity:0;}
    70% {transform:scale(1.05);opacity:1;}
    100% {transform:scale(1);opacity:1;}
}
@keyframes successGlow {
    0%,100% { box-shadow: 0 0 18px rgba(0,190,255,.2), 0 0 20px rgba(255,190,61,.12); }
    50% { box-shadow: 0 0 30px rgba(0,190,255,.42), 0 0 34px rgba(255,190,61,.25); }
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#071d4a,#080d2b 68%,#100d35);
    border-right: 1px solid rgba(38,204,255,.42);
    box-shadow: 8px 0 28px rgba(0,0,0,.24);
}

/* Buttons */
div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(105deg,#0877d8,#12bde9 52%,#f0ae36) !important;
    color: #06152e !important;
    border: 1px solid #8beaff !important;
    border-radius: 13px !important;
    font-weight: 800 !important;
    min-height: 46px;
    letter-spacing: .3px;
    box-shadow: 0 5px 16px rgba(0,0,0,.22), 0 0 12px rgba(0,185,255,.15);
    transition: all .3s ease !important;
    position: relative;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    transform: translateY(-4px) scale(1.025);
    background: linear-gradient(105deg,#13cfff,#ffe08a) !important;
    box-shadow: 0 0 18px rgba(25,207,255,.6), 0 0 28px rgba(255,198,73,.32);
    border-color: #fff0ae !important;
}


/* MESSAGE INPUT: keep typed words clearly visible on every device */
.stTextArea textarea,
textarea,
.stTextInput input,
input {
    background: #f3fbff !important;
    color: #10264a !important;
    -webkit-text-fill-color: #10264a !important;
    caret-color: #0755bd !important;
    font-weight: 600 !important;
    border: 2px solid #48cfff !important;
    border-radius: 13px !important;
}
.stTextArea textarea::placeholder,
.stTextInput input::placeholder {
    color: #647c9b !important;
    -webkit-text-fill-color: #647c9b !important;
    opacity: 1 !important;
}
.stTextArea textarea:focus,
.stTextInput input:focus {
    background: #ffffff !important;
    border-color: #ffc44d !important;
    box-shadow: 0 0 0 3px rgba(22,207,255,.18), 0 0 20px rgba(255,196,77,.22) !important;
}

/* Readable saved / revealed message panel */
.message-display {
    color: #f4fbff !important;
    background: linear-gradient(135deg, rgba(7,55,112,.98), rgba(22,27,83,.98));
    border: 1px solid #55dfff;
    border-left: 5px solid #ffc44d;
    border-radius: 16px;
    padding: 18px 20px;
    margin: 12px 0;
    font-size: 16px;
    line-height: 1.75;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    box-shadow: 0 0 18px rgba(22,207,255,.16);
}
.message-display * { color: #f4fbff !important; }

/* Large rotating metallic capsule in the page banner */
.capsule-stage {
    display: flex;
    justify-content: center;
    align-items: center;
    perspective: 900px;
    height: 118px;
    margin: 8px auto 2px;
}
.rotating-capsule {
    position: relative;
    width: min(340px, 78vw);
    height: 72px;
    border-radius: 48px;
    background: linear-gradient(180deg, #e7faff 0%, #719ab9 12%, #102f5b 28%, #06152e 65%, #5d88ad 88%, #e8faff 100%);
    border: 3px solid #c8f5ff;
    box-shadow: 0 0 12px #16cfff, 0 0 28px rgba(22,207,255,.7),
                inset 0 5px 8px rgba(255,255,255,.55),
                inset 0 -8px 12px rgba(0,0,0,.65);
    transform-style: preserve-3d;
    animation: capsuleRotate 7s ease-in-out infinite, capsuleHover 3s ease-in-out infinite;
    transition: filter .35s ease;
}
.rotating-capsule:hover {
    filter: drop-shadow(0 0 16px #ffd36c) brightness(1.2);
    animation-duration: 2.8s, 2s;
}
.rotating-capsule:before,
.rotating-capsule:after {
    content: "";
    position: absolute;
    top: -5px;
    width: 28px;
    height: 72px;
    border-radius: 50%;
    background: linear-gradient(90deg,#10213d,#d9f7ff 35%,#47739c 60%,#08152d);
    border: 2px solid #c9f5ff;
    box-shadow: 0 0 10px rgba(22,207,255,.65);
}
.rotating-capsule:before { left: 8px; }
.rotating-capsule:after { right: 8px; }
.capsule-core {
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%,-50%);
    width: 48%;
    padding: 7px 4px;
    border-radius: 8px;
    text-align: center;
    color: #4b2b08 !important;
    background: linear-gradient(90deg,#ffdf83,#fff2bd,#e9a934);
    border: 1px solid #fff0ae;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 1px;
    box-shadow: 0 0 12px rgba(255,196,77,.65);
}
.capsule-orbit {
    position: absolute;
    width: min(390px, 90vw);
    height: 88px;
    border: 2px solid rgba(255,196,77,.72);
    border-radius: 50%;
    transform: rotateX(68deg);
    box-shadow: 0 0 14px rgba(255,196,77,.42);
    animation: orbitGlow 3s ease-in-out infinite;
}
@keyframes capsuleRotate {
    0%,100% { transform: rotateY(-13deg) rotateZ(-2deg); }
    50% { transform: rotateY(13deg) rotateZ(2deg); }
}
@keyframes capsuleHover {
    0%,100% { margin-top: 0; }
    50% { margin-top: -9px; }
}
@keyframes orbitGlow {
    0%,100% { opacity: .45; box-shadow: 0 0 8px rgba(255,196,77,.25); }
    50% { opacity: 1; box-shadow: 0 0 22px rgba(255,196,77,.7); }
}

/* Inputs */
.stTextInput input,.stTextArea textarea, [data-baseweb="select"] > div {
    background: rgba(239,250,255,.97) !important;
    color: #102344 !important;
    border: 1px solid #72dfff !important;
    border-radius: 12px !important;
    transition: box-shadow .25s ease, border-color .25s ease;
}

.stTextInput input:focus,.stTextArea textarea:focus {
    border-color: #ffd36c !important;
    box-shadow: 0 0 0 2px rgba(255,211,108,.28), 0 0 15px rgba(22,207,255,.22) !important;
}

.stTextArea textarea { min-height: 150px; }

.stProgress > div > div {
    background: linear-gradient(90deg,#0877d8,#19d5ff,#ffd36c);
}

hr {
    border-color: rgba(63,205,255,.28);
}

/* Professional responsive web-app polish */
.block-container { max-width: 1440px; padding-top: 1.8rem; padding-bottom: 3rem; }
[data-testid="stMetric"] {
    background: rgba(11,48,98,.55);
    border: 1px solid rgba(45,202,255,.35);
    padding: 16px;
    border-radius: 16px;
}
[data-testid="stFileUploader"] {
    background: rgba(7,44,94,.5);
    border: 1px dashed #43d7ff;
    border-radius: 14px;
    padding: 10px;
}
[data-testid="stExpander"] {
    border: 1px solid rgba(55,205,255,.35);
    border-radius: 14px;
    background: rgba(7,31,72,.5);
}
@media (max-width: 700px) {
    .block-container { padding-left: 1rem; padding-right: 1rem; }
    .top-capsule { padding: 24px 14px; }
    .capsule-card, .panel { padding: 16px; }
}
@media (prefers-reduced-motion: reduce) {
    *, *:before, *:after {
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: .01ms !important;
        scroll-behavior: auto !important;
    }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. DATABASE AND SAFE MIGRATION
# =====================================================

def connect():
    con = sqlite3.connect(DB, timeout=20)
    con.row_factory = sqlite3.Row
    return con


def create_tables():

    with connect() as con:

        con.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            salt TEXT,
            password_hash TEXT
        )
        """)

        columns = [
            row["name"]
            for row in con.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        ]

        if "user_id" not in columns:
            con.execute(
                "ALTER TABLE users ADD COLUMN user_id TEXT"
            )

        con.execute("""
        CREATE TABLE IF NOT EXISTS capsules(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            message TEXT,
            category TEXT,
            reveal_date TEXT,
            image_path TEXT,
            created_at TEXT
        )
        """)

        # Safe migrations for existing databases.
        user_columns = [r["name"] for r in con.execute("PRAGMA table_info(users)").fetchall()]
        if "email" not in user_columns:
            con.execute("ALTER TABLE users ADD COLUMN email TEXT")
        capsule_columns = [r["name"] for r in con.execute("PRAGMA table_info(capsules)").fetchall()]
        if "unlock_at" not in capsule_columns:
            con.execute("ALTER TABLE capsules ADD COLUMN unlock_at TEXT")
        if "reminder_sent" not in capsule_columns:
            con.execute("ALTER TABLE capsules ADD COLUMN reminder_sent INTEGER DEFAULT 0")

        con.execute("""
        CREATE TABLE IF NOT EXISTS goals(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            target_date TEXT,
            completed INTEGER DEFAULT 0
        )
        """)


create_tables()


def send_unlock_reminder(to_email, capsule_title, unlock_at):
    """Send one reminder email. SMTP credentials must be configured in the environment."""
    if not all([SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, EMAIL_FROM, to_email]):
        return False, "Email is not configured. Set SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD and EMAIL_FROM."
    msg = EmailMessage()
    msg["Subject"] = f"Your Time Capsule unlocks soon: {capsule_title}"
    msg["From"] = EMAIL_FROM
    msg["To"] = to_email
    msg.set_content(
        f"Hello!\n\nYour time capsule '{capsule_title}' is scheduled to unlock at "
        f"{unlock_at.strftime('%d %B %Y, %H:%M:%S')}.\n\n"
        "Get ready to revisit your memory!\n\nProject Time Capsule"
    )
    try:
        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20) as server:
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(msg)
        else:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(msg)
        return True, "Reminder sent"
    except Exception as exc:
        return False, str(exc)


def send_capsule_message_email(to_email, capsule_title, category, message, unlock_at):
    """Send the newly created capsule message to the account's registered email."""
    if not all([SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, EMAIL_FROM, to_email]):
        return False, "Email is not configured. Set SMTP_USER and SMTP_PASSWORD (Gmail App Password)."

    msg = EmailMessage()
    msg["Subject"] = f"Your new Time Capsule: {capsule_title}"
    msg["From"] = EMAIL_FROM
    msg["To"] = to_email
    # Plain-text fallback plus a polished HTML email for Gmail and other clients.
    opening_text = unlock_at.strftime('%d %B %Y at %H:%M:%S')
    safe_title = html.escape(capsule_title)
    safe_category = html.escape(category)
    safe_message = html.escape(message).replace("\n", "<br>")
    plain_body = (
        "Hello!\n\n"
        "Your Time Capsule message has been saved successfully.\n\n"
        f"Title: {capsule_title}\n"
        f"Category: {category}\n"
        f"Opening date and time: {opening_text}\n\n"
        f"Your message:\n{message}\n\n"
        "This is an automatic email from Project Time Capsule."
    )
    html_body = f"""
    <!doctype html><html><body style="margin:0;padding:0;background:#f3f4f8;font-family:Arial,sans-serif;color:#202438;">
      <div style="max-width:640px;margin:28px auto;padding:0 14px;">
        <div style="background:linear-gradient(135deg,#171b31,#493719);padding:34px 28px;border-radius:18px 18px 0 0;text-align:center;">
          <div style="font-size:34px;">⏳</div>
          <h1 style="margin:10px 0 6px;color:#ffe4a0;font-size:25px;">Project Time Capsule</h1>
          <p style="margin:0;color:#f5e8c7;font-size:14px;">Save Today. Meet Your Future Self.</p>
        </div>
        <div style="background:#ffffff;padding:30px 28px;border:1px solid #e6e7ee;border-top:0;">
          <h2 style="margin:0 0 10px;color:#252a40;font-size:21px;">Your message is safely saved ✨</h2>
          <p style="color:#626779;line-height:1.6;">Hello! Your new time capsule has been created. Here is a copy of the message you saved.</p>
          <div style="background:#faf7ef;border:1px solid #ead9ad;border-radius:12px;padding:18px;margin:22px 0;">
            <div style="font-size:12px;color:#887044;text-transform:uppercase;letter-spacing:1px;">Your capsule</div>
            <h2 style="margin:7px 0 14px;color:#342b1b;">{safe_title}</h2>
            <p style="margin:6px 0;color:#555;"><b>Category:</b> {safe_category}</p>
            <p style="margin:6px 0;color:#555;"><b>Opens:</b> {html.escape(opening_text)}</p>
          </div>
          <div style="border-left:4px solid #c49a45;padding:14px 17px;background:#f8f9fc;border-radius:5px;line-height:1.7;">
            <div style="font-size:12px;color:#777;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">Your personal message</div>
            <div style="color:#303548;">{safe_message}</div>
          </div>
          <p style="margin:24px 0 0;color:#626779;line-height:1.6;">A reminder is scheduled within 24 hours before the capsule unlocks, while the application is running and email service is configured.</p>
        </div>
        <div style="padding:18px;text-align:center;color:#85899a;font-size:12px;">Automated message from Project Time Capsule · Keep your memories close.</div>
      </div>
    </body></html>
    """
    msg.set_content(plain_body)
    msg.add_alternative(html_body, subtype="html")

    try:
        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20) as server:
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(msg)
        else:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(msg)
        return True, "Message email sent successfully."
    except Exception as exc:
        return False, f"Email could not be sent: {exc}"


def check_due_email_reminders():
    """Send reminders once during the 24 hours before each capsule unlocks."""
    now = datetime.now()
    with connect() as con:
        rows = con.execute("""
            SELECT c.id, c.title, c.unlock_at, c.reminder_sent, u.email
            FROM capsules c JOIN users u ON u.id = c.user_id
            WHERE COALESCE(c.reminder_sent, 0) = 0 AND c.unlock_at IS NOT NULL
              AND u.email IS NOT NULL AND u.email != ''
        """).fetchall()
        for row in rows:
            try:
                unlock_at = datetime.fromisoformat(row["unlock_at"])
            except (TypeError, ValueError):
                continue
            if timedelta(0) <= (unlock_at - now) <= timedelta(hours=REMINDER_LEAD_HOURS):
                sent, _message = send_unlock_reminder(row["email"], row["title"], unlock_at)
                if sent:
                    con.execute("UPDATE capsules SET reminder_sent=1 WHERE id=?", (row["id"],))


@st.cache_resource
def start_reminder_worker():
    """Run a lightweight reminder checker while the Streamlit app process is alive."""
    def worker():
        while True:
            try:
                check_due_email_reminders()
            except Exception:
                pass
            time.sleep(60)
    thread = threading.Thread(target=worker, name="time-capsule-email-reminders", daemon=True)
    thread.start()
    return thread


start_reminder_worker()


# =====================================================
# 4. VALIDATION
# =====================================================

def validate_user_id(value):
    return bool(re.fullmatch(r"[A-Za-z0-9]+", value))


def validate_username(value):
    return bool(re.fullmatch(r"[A-Za-z]+", value))


def validate_password(value):

    pattern = (
        r"^(?=.*[A-Z])"
        r"(?=.*[a-z])"
        r"(?=.*[0-9])"
        r"(?=.*[^A-Za-z0-9\s])"
        r"\S{8,}$"
    )

    return bool(re.fullmatch(pattern, value))


def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        180000
    ).hex()


# =====================================================
# 5. CORRECTED REGISTRATION FUNCTION
# =====================================================

def register_account(user_id, username, password, email):

    salt = secrets.token_hex(16)
    hashed = hash_password(password, salt)

    try:

        with connect() as con:

            # Check duplicate User ID
            existing_id = con.execute("""
                SELECT id FROM users
                WHERE user_id = ?
            """, (user_id,)).fetchone()

            if existing_id:
                return False, "This User ID is already registered."

            # Check duplicate Username
            existing_name = con.execute("""
                SELECT id FROM users
                WHERE LOWER(username) = LOWER(?)
            """, (username,)).fetchone()

            if existing_name:
                return False, "This Username is already registered."

            # Save new account
            con.execute("""
                INSERT INTO users(
                    user_id,
                    username,
                    salt,
                    password_hash,
                    email
                )
                VALUES(?,?,?,?,?)
            """, (user_id, username, salt, hashed, email))

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "User ID or Username already exists."

    except sqlite3.Error as error:
        return False, f"Database error: {error}"


# =====================================================
# 6. LOGIN FUNCTION
# =====================================================

def login_account(user_id, password):

    try:

        with connect() as con:

            user = con.execute("""
                SELECT * FROM users
                WHERE user_id = ?
            """, (user_id,)).fetchone()

        if not user:
            return None

        entered_hash = hash_password(password, user["salt"])

        if secrets.compare_digest(
            entered_hash,
            user["password_hash"]
        ):
            return user

        return None

    except sqlite3.Error:
        return None


# =====================================================
# 7. SESSION STATE
# =====================================================

if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# =====================================================
# 8. TOP HEADER
# =====================================================

st.markdown("""
<div class="top-capsule">
    <h1>PROJECT TIME CAPSULE</h1>
    <div class="capsule-stage">
        <div class="capsule-orbit"></div>
        <div class="rotating-capsule">
            <div class="capsule-core">⏳ TIME CAPSULE 🔒</div>
        </div>
    </div>
    <p>✨ Capture Today • Relive Tomorrow ✨</p>
    <p>Preserve your memories for tomorrow.</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 9. LOGIN AND REGISTRATION
# =====================================================

def authentication_page():

    left, right = st.columns([1, 1.2])

    with left:

        st.markdown("""
        <div class="panel">
            <h2>✨ Welcome to Your Future</h2>
            <p>Create memories that last forever.</p>
            <p>🔒 Secure Time Capsules</p>
            <p>📸 Photo Memories</p>
            <p>🎯 Future Goals</p>
            <p>📊 Personal Dashboard</p>
            <p>💫 Animated Gold Experience</p>
        </div>
        """, unsafe_allow_html=True)

    with right:

        login_tab, register_tab = st.tabs([
            "🔐 Login",
            "✨ Create Account"
        ])

        with login_tab:

            with st.form("login_form"):

                login_id = st.text_input("User ID")

                login_password = st.text_input(
                    "Password",
                    type="password"
                )

                login_button = st.form_submit_button(
                    "LOGIN",
                    use_container_width=True
                )

            if login_button:

                login_id = login_id.strip()

                if not login_id or not login_password:
                    st.error("Enter your User ID and password.")

                else:

                    account = login_account(
                        login_id,
                        login_password
                    )

                    if account:

                        st.session_state.user = {
                            "id": account["id"],
                            "username": account["username"]
                        }

                        st.session_state.page = "Dashboard"

                        st.success("Login successful!")
                        st.rerun()

                    else:

                        st.error(
                            "Incorrect User ID or password. "
                            "Check your registration details."
                        )

        with register_tab:

            with st.form("register_form"):

                new_user_id = st.text_input(
                    "Create User ID",
                    placeholder="Example: Datha123"
                )

                new_username = st.text_input(
                    "Username",
                    placeholder="Example: Dathathreya"
                )

                new_email = st.text_input(
                    "Registered Email Address",
                    placeholder="you@example.com"
                )

                new_password = st.text_input(
                    "Create Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                st.caption(
                    "User ID: Letters and numbers only."
                )

                st.caption(
                    "Username: English alphabets only."
                )

                st.caption(
                    "Password: Minimum 8 characters, uppercase, "
                    "lowercase, number and special symbol."
                )

                register_button = st.form_submit_button(
                    "CREATE ACCOUNT",
                    use_container_width=True
                )

            if register_button:

                new_user_id = new_user_id.strip()
                new_username = new_username.strip()

                if not new_user_id:
                    st.error("Please enter a User ID.")

                elif not validate_user_id(new_user_id):
                    st.error(
                        "User ID must contain letters and numbers only."
                    )

                elif not new_username:
                    st.error("Please enter a Username.")

                elif not validate_username(new_username):
                    st.error(
                        "Username must contain English alphabets only."
                    )

                elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", new_email.strip()):
                    st.error("Enter a valid email address.")

                elif not validate_password(new_password):
                    st.error(
                        "Password must contain at least 8 characters, "
                        "uppercase, lowercase, number and special symbol. "
                        "Spaces are not allowed."
                    )

                elif new_password != confirm_password:
                    st.error("Both passwords must match.")

                else:

                    success, result = register_account(
                        new_user_id,
                        new_username,
                        new_password,
                        new_email.strip()
                    )

                    if success:

                        st.markdown(f"""
                        <div class="success-card">
                            <h2>🎉 Account Created!</h2>
                            <h3>Welcome, {html.escape(new_username)}!</h3>
                            <p>Your account and email address have been saved successfully.</p>
                            <p>You can now log in using your User ID.</p>
                            <h1>✨ 🔒 ✨</h1>
                        </div>
                        """, unsafe_allow_html=True)

                        st.balloons()

                    else:

                        st.error(result)


if st.session_state.user is None:

    authentication_page()
    st.stop()


# =====================================================
# 10. USER DATA
# =====================================================

user = st.session_state.user
uid = user["id"]


def capsule_unlock_datetime(capsule):
    """Return stored date/time; old date-only capsules unlock at midnight."""
    stored = capsule["unlock_at"] if "unlock_at" in capsule.keys() else None
    if stored:
        return datetime.fromisoformat(stored)
    return datetime.combine(date.fromisoformat(capsule["reveal_date"]), datetime_time.min)


def get_capsules():

    with connect() as con:
        return con.execute("""
            SELECT * FROM capsules
            WHERE user_id=?
            ORDER BY reveal_date
        """, (uid,)).fetchall()


def get_goals():

    with connect() as con:
        return con.execute("""
            SELECT * FROM goals
            WHERE user_id=?
            ORDER BY target_date
        """, (uid,)).fetchall()


capsules = get_capsules()
goals = get_goals()

NOW = datetime.now()
locked = [c for c in capsules if capsule_unlock_datetime(c) > NOW]
unlocked = [c for c in capsules if capsule_unlock_datetime(c) <= NOW]

active_goals = [
    g for g in goals if not g["completed"]
]

completed_goals = [
    g for g in goals if g["completed"]
]


# =====================================================
# 11. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("## ✨ GOLDEN CAPSULE")

    st.write(f"Welcome, {user['username']}")

    st.divider()

    pages = [
        "Dashboard",
        "Create Capsule",
        "My Capsules",
        "Memories Gallery",
        "Future Goals",
        "AI Reflection"
    ]

    for item in pages:

        if st.button(
            item,
            key="nav_" + item,
            use_container_width=True
        ):

            st.session_state.page = item
            st.rerun()

    st.divider()

    if st.button("Logout", use_container_width=True):

        st.session_state.user = None
        st.session_state.page = "Dashboard"
        st.rerun()


page = st.session_state.page


# =====================================================
# 12. DASHBOARD
# =====================================================

if page == "Dashboard":

    st.title(f"Welcome Back, {user['username']} ✨")

    cols = st.columns(4)

    metrics = [
        (len(capsules), "Total Capsules", "📦"),
        (len(locked), "Locked", "🔒"),
        (len(unlocked), "Unlocked", "🔓"),
        (len(active_goals), "Active Goals", "🎯")
    ]

    for col, (number, label, icon) in zip(cols, metrics):

        with col:

            st.markdown(f"""
            <div class="metric">
                <div class="number">{icon} {number}</div>
                <div class="label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    left, right = st.columns([1.3, 1])

    with left:

        st.subheader("🗝️ Next Capsule")

        if locked:

            next_capsule = min(
                locked,
                key=lambda c: c["reveal_date"]
            )

            unlock_moment = capsule_unlock_datetime(next_capsule)
            remaining = unlock_moment - datetime.now()
            days = max(0, remaining.days)

            st.markdown(f"""
            <div class="capsule-card">
                <div class="gold-title">
                    {html.escape(next_capsule['title'])}
                </div>
                <h2>{days} Days Remaining</h2>
                <p>Opening: {unlock_moment.strftime('%d %B %Y, %H:%M:%S')}</p>
            </div>
            """, unsafe_allow_html=True)

        else:

            st.info("Create a future capsule to start your journey.")

    with right:

        st.subheader("🎯 Goal Progress")

        progress = (
            len(completed_goals) / len(goals)
            if goals else 0
        )

        st.progress(progress)

        st.write(
            f"{len(completed_goals)} of {len(goals)} goals completed"
        )


# =====================================================
# 13. CREATE CAPSULE
# =====================================================

elif page == "Create Capsule":

    st.title("✍️ Create Your Time Capsule")

    st.markdown("""
    <div class="capsule-card">
        <div class="gold-title">✨ Preserve Your Present</div>
        Write a message today. Open it in your future.
    </div>
    """, unsafe_allow_html=True)
    if not SMTP_USER or not SMTP_PASSWORD:
        st.info("Email reminders need SMTP settings (SMTP_USER and SMTP_PASSWORD) configured on the computer/server running this app.")

    with st.form("capsule_form", clear_on_submit=True):

        title = st.text_input("Capsule Title")

        category = st.selectbox(
            "Category",
            [
                "Personal Letter",
                "Memory",
                "Achievement",
                "Dream / Goal",
                "Family Message",
                "Other"
            ]
        )

        message = st.text_area(
            "Write Your Message",
            height=160
        )

        reveal_date = st.date_input(
            "Opening Date (today or any upcoming date)",
            min_value=TODAY,
            value=TODAY + timedelta(days=365)
        )
        reveal_time_text = st.text_input(
            "Opening Time (24-hour format: HH:MM:SS)",
            value="09:00:00",
            help="Enter hours, minutes and seconds. Example: 14:35:20"
        )

        photo = st.file_uploader(
            "Upload Photo",
            type=["png", "jpg", "jpeg", "webp"]
        )

        save = st.form_submit_button(
            "🔒 CREATE MY CAPSULE",
            use_container_width=True
        )

    if save:

        if not title.strip() or not message.strip():

            st.error("Enter both capsule title and message.")

        elif not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d", reveal_time_text.strip()):

            st.error("Enter a valid time in HH:MM:SS format (00:00:00 to 23:59:59).")

        elif reveal_date < date.today():

            st.error("Past dates are not allowed. Choose today or any upcoming date.")

        else:

            reveal_time = datetime.strptime(reveal_time_text.strip(), "%H:%M:%S").time()
            unlock_at = datetime.combine(reveal_date, reveal_time)
            image_path = None

            if photo:

                ext = Path(photo.name).suffix.lower()

                filename = (
                    f"{uid}_{secrets.token_hex(12)}{ext}"
                )

                path = UPLOAD_DIR / filename
                path.write_bytes(photo.getbuffer())

                image_path = str(path)

            with connect() as con:

                con.execute("""
                INSERT INTO capsules(
                    user_id,title,message,category,
                    reveal_date,image_path,created_at,unlock_at,reminder_sent
                )
                VALUES(?,?,?,?,?,?,?,?,?)
                """, (
                    uid,
                    title.strip(),
                    message.strip(),
                    category,
                    reveal_date.isoformat(),
                    image_path,
                    datetime.now().isoformat(),
                    unlock_at.isoformat(),
                    0
                ))

            # Send the newly submitted capsule message to this user's registered email.
            with connect() as con:
                email_row = con.execute(
                    "SELECT email FROM users WHERE id = ?", (uid,)
                ).fetchone()

            if email_row and email_row["email"]:
                email_sent, email_status = send_capsule_message_email(
                    email_row["email"],
                    title.strip(),
                    category,
                    message.strip(),
                    unlock_at
                )
            else:
                email_sent = False
                email_status = "No registered email address was found for this account."

            days = max(0, (unlock_at - datetime.now()).days)

            st.markdown(f"""
            <div class="success-card">
                <h2>🎉 Capsule Created Successfully!</h2>
                <h1>🔒 Your Memories Are Safe</h1>
                <p>Capsule: <b>{html.escape(title.strip())}</b></p>
                <p>Created: <b>{date.today()}</b></p>
                <p>Opening Date &amp; Time: <b>{unlock_at.strftime('%d %B %Y, %H:%M:%S')}</b></p>
                <h2>⏳ {days} Days Remaining</h2>
                <p>Your message has been saved. Check the email delivery status below for confirmation.</p>
                <p>A second reminder is sent within 24 hours before the capsule unlocks.</p>
                <p>See you in the future! ✨</p>
            </div>
            """, unsafe_allow_html=True)

            if email_sent:
                st.success(f"📧 {email_status}")
            else:
                st.warning(f"⚠️ Capsule saved, but email was not sent. {email_status}")

            st.balloons()


# =====================================================
# 14. MY CAPSULES
# =====================================================

elif page == "My Capsules":

    st.title("🗂️ My Capsules")

    search = st.text_input("Search Capsules")

    status = st.selectbox(
        "Filter",
        ["All", "Locked", "Unlocked"]
    )

    for c in capsules:

        unlock_moment = capsule_unlock_datetime(c)
        is_open = unlock_moment <= datetime.now()

        if status == "Locked" and is_open:
            continue

        if status == "Unlocked" and not is_open:
            continue

        if search.lower() not in c["title"].lower():
            continue

        st.markdown(f"""
        <div class="capsule-card">
            <div class="gold-title">
                ⏳ {html.escape(c['title'])}
            </div>
            <p>{html.escape(c['category'])}</p>
            <p>Opening Date &amp; Time: {unlock_moment.strftime('%d %B %Y, %H:%M:%S')}</p>
            <h3>{'🔓 UNLOCKED' if is_open else '🔒 LOCKED'}</h3>
        </div>
        """, unsafe_allow_html=True)

        if is_open:

            st.success("Your capsule is unlocked!")

            st.markdown(
                f'<div class="message-display">{html.escape(c["message"])}</div>',
                unsafe_allow_html=True
            )

            if c["image_path"] and Path(c["image_path"]).is_file():
                st.image(c["image_path"], use_container_width=True)

        else:

            remaining = unlock_moment - datetime.now()
            st.info(f"{remaining.days} days, {remaining.seconds // 3600} hours and {(remaining.seconds % 3600) // 60} minutes remaining.")

        if st.button("Delete Capsule", key=f"del_{c['id']}"):

            with connect() as con:

                con.execute("""
                DELETE FROM capsules
                WHERE id=? AND user_id=?
                """, (c["id"], uid))

            if c["image_path"]:
                Path(c["image_path"]).unlink(missing_ok=True)

            st.rerun()


# =====================================================
# 15. MEMORIES GALLERY
# =====================================================

elif page == "Memories Gallery":

    st.title("📸 Memories Gallery")

    photos = [
        c for c in unlocked
        if c["image_path"] and Path(c["image_path"]).is_file()
    ]

    if not photos:

        st.info("No unlocked photos available.")

    else:

        cols = st.columns(3)

        for index, c in enumerate(photos):

            with cols[index % 3]:

                st.image(c["image_path"], use_container_width=True)

                st.write(f"**{c['title']}**")

                st.caption(capsule_unlock_datetime(c).strftime("%d %B %Y, %H:%M:%S"))


# =====================================================
# 16. FUTURE GOALS
# =====================================================

elif page == "Future Goals":

    st.title("🎯 Future Goals")

    with st.form("goal_form", clear_on_submit=True):

        goal_title = st.text_input("Enter Your Goal")

        target = st.date_input(
            "Target Date",
            value=TODAY + timedelta(days=30),
            min_value=TODAY
        )

        add = st.form_submit_button("Add Goal")

    if add:

        if goal_title.strip():

            with connect() as con:

                con.execute("""
                INSERT INTO goals(
                    user_id,title,target_date
                )
                VALUES(?,?,?)
                """, (
                    uid,
                    goal_title.strip(),
                    target.isoformat()
                ))

            st.success("Goal added successfully!")
            st.rerun()

        else:

            st.error("Enter a goal.")

    for g in goals:

        st.markdown(f"""
        <div class="panel">
            <div class="gold-title">
                🎯 {html.escape(g['title'])}
            </div>
            <p>Target: {g['target_date'] or 'Not set'}</p>
            <p>{'Completed' if g['completed'] else 'In Progress'}</p>
        </div>
        """, unsafe_allow_html=True)

        if not g["completed"]:

            if st.button("Complete", key=f"done_{g['id']}"):

                with connect() as con:

                    con.execute("""
                    UPDATE goals SET completed=1
                    WHERE id=? AND user_id=?
                    """, (g["id"], uid))

                st.rerun()

        if st.button("Delete Goal", key=f"goal_del_{g['id']}"):

            with connect() as con:

                con.execute("""
                DELETE FROM goals
                WHERE id=? AND user_id=?
                """, (g["id"], uid))

            st.rerun()


# =====================================================
# 17. AI REFLECTION
# =====================================================

elif page == "AI Reflection":

    st.title("✨ Future Self Reflection")

    st.markdown("""
    <div class="capsule-card">
        <div class="gold-title">💫 Talk to Your Future Self</div>
        Think about your journey, achievements and dreams.
    </div>
    """, unsafe_allow_html=True)

    st.write("1. What are you proud of today?")
    st.write("2. What challenge did you overcome?")
    st.write("3. What do you want to achieve?")
    st.write("4. What advice would you give your future self?")

    reflection = st.text_area(
        "Write your reflection",
        height=160
    )

    if st.button("Show My Reflection"):

        if reflection.strip():
            st.success("Your reflection is ready!")
            st.write(reflection)
        else:
            st.warning("Write something first.")


# =====================================================
# 18. FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center;padding:20px;color:#e3c477;">
    <h3>⏳ PROJECT TIME CAPSULE</h3>
    Save Today. Meet Your Future Self. ✨
</div>
""", unsafe_allow_html=True)



# =====================================================
# 19. ADDITIVE RAINBOW NEON THEME (CSS ONLY)
# =====================================================
st.markdown("""

<style>
:root{--rainbow:linear-gradient(110deg,#ff3158,#ff8a24,#ffe34d,#39f58a,#31f4ef,#398bff,#a66bff,#ff62c8)}
.stApp{background:radial-gradient(ellipse at 8% 18%,rgba(255,49,88,.22),transparent 31%),radial-gradient(ellipse at 92% 18%,rgba(255,138,36,.18),transparent 29%),radial-gradient(ellipse at 12% 82%,rgba(57,245,138,.15),transparent 30%),radial-gradient(ellipse at 88% 82%,rgba(166,107,255,.22),transparent 32%),linear-gradient(145deg,#090817,#10132e 48%,#170d2b)!important;background-attachment:fixed!important}
.top-capsule{border:2px solid transparent!important;background:linear-gradient(125deg,rgba(8,13,39,.97),rgba(32,15,62,.96),rgba(9,35,62,.97)) padding-box,var(--rainbow) border-box!important;box-shadow:0 0 20px #ff315844,0 0 32px #31f4ef33,0 0 42px #a66bff2e!important}
.top-capsule h1{background:var(--rainbow);background-size:250% 250%;-webkit-background-clip:text;background-clip:text;color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;animation:rainbowMove 8s linear infinite}
.panel,.metric,.capsule-card,.success-card{border:1px solid transparent!important;background:linear-gradient(145deg,rgba(15,28,62,.96),rgba(28,17,57,.97)) padding-box,var(--rainbow) border-box!important;box-shadow:0 0 14px #31f4ef22,0 0 22px #a66bff22!important;animation:rainbowHue 12s linear infinite}
.panel:hover,.metric:hover,.capsule-card:hover{transform:translateY(-7px) scale(1.015)!important;box-shadow:0 0 18px #ff315855,0 0 24px #31f4ef55,0 0 32px #a66bff55!important}
div.stButton>button,div.stFormSubmitButton>button,.stDownloadButton>button{color:#100d25!important;background:var(--rainbow)!important;background-size:250% 250%!important;border:1px solid #fff!important;border-radius:14px!important;font-weight:900!important;box-shadow:0 4px 16px #ff315833,0 4px 20px #31f4ef33!important;animation:rainbowMove 9s linear infinite;transition:all .28s ease!important}
div.stButton>button:hover,div.stFormSubmitButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-4px) scale(1.035)!important;filter:saturate(1.4) brightness(1.12);box-shadow:0 0 13px #ff3158,0 0 23px #ffe34d,0 0 30px #31f4ef,0 0 38px #a66bff!important}
.rotating-capsule{border:3px solid white!important;background:linear-gradient(180deg,#fff4f7 0%,#ff3158 13%,#ff8a24 25%,#ffe34d 38%,#39f58a 50%,#31f4ef 62%,#398bff 75%,#a66bff 88%,#ff62c8 100%)!important;box-shadow:0 0 12px #ff3158,0 0 24px #ff8a24,0 0 34px #31f4ef,0 0 42px #a66bff,inset 0 5px 9px #ffffff99,inset 0 -8px 12px #0009!important}
.rotating-capsule:before,.rotating-capsule:after{background:linear-gradient(90deg,#ff3158,#ffe34d,#39f58a,#31f4ef,#398bff,#a66bff,#ff62c8)!important;border:2px solid white!important;box-shadow:0 0 10px #ff62c8,0 0 16px #31f4ef!important}
.capsule-core{color:#160b29!important;background:linear-gradient(90deg,#fff,#ffe34d,#ff8a24,#ff62c8)!important;border:1px solid white!important;box-shadow:0 0 12px #ffe34d,0 0 22px #ff62c8!important}
.capsule-orbit{border-color:#ff62c8!important;box-shadow:0 0 14px #ff315888,0 0 22px #31f4ef66!important;animation:orbitGlow 3s ease-in-out infinite,rainbowHue 10s linear infinite}
h1,h2,h3,h4,.gold-title{text-shadow:0 0 12px #a66bff33}
.stTextInput input,.stTextArea textarea,input,textarea,[data-baseweb=select]>div{border:2px solid #31f4ef!important;box-shadow:0 0 8px #31f4ef22!important}
.stTextInput input:focus,.stTextArea textarea:focus,input:focus,textarea:focus{border-color:#ff62c8!important;box-shadow:0 0 0 3px #ff62c829,0 0 18px #ff315833!important}
section[data-testid=stSidebar]{background:linear-gradient(180deg,#25102f,#101632 48%,#092b3a)!important;border-right:2px solid #ff62c8!important}
.stProgress>div>div{background:var(--rainbow)!important;background-size:250% 250%!important;animation:rainbowMove 8s linear infinite}
[data-testid=stFileUploader]{border:1px dashed #ff62c8!important;box-shadow:0 0 14px #ff62c822!important}
[data-testid=stExpander]{border:1px solid #31f4ef88!important;box-shadow:0 0 12px #a66bff22!important}
.message-display{border:1px solid #31f4ef!important;border-left:5px solid #ff3158!important;box-shadow:0 0 16px #31f4ef2e,0 0 18px #ff62c822!important}
@keyframes rainbowMove{0%{background-position:0% 50%}100%{background-position:250% 50%}}
@keyframes rainbowHue{0%{filter:hue-rotate(0deg)}100%{filter:hue-rotate(360deg)}}
@media(prefers-reduced-motion:reduce){.top-capsule,.top-capsule h1,.panel,.metric,.capsule-card,.success-card,div.stButton>button,div.stFormSubmitButton>button,.rotating-capsule,.capsule-orbit,.stProgress>div>div{animation:none!important}}
</style>

""", unsafe_allow_html=True)
