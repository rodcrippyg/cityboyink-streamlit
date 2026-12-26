"""City Boy Ink — booking back end: storage, validation, notification.

Built to REQUIREMENT-SHEET-booking-backend.md (Dec 26, 2026), answering the
Independent Auditor Review in CODEX-AUDIT-PACKET.md (findings F1–F6).

Design:
- The database is the source of truth for bookings. A booking exists only
  once it is written here; the customer confirmation renders from the
  stored record.
- Connection comes from the environment / Streamlit secrets:
    DATABASE_URL = postgres://...   -> managed PostgreSQL (psycopg)
    DATABASE_URL = sqlite:///<path> -> SQLite file
    DATABASE_URL unset              -> SQLite at BOOKINGS_DB_PATH or
                                       ./bookings.db beside this file
  Production on Streamlit Cloud needs a managed Postgres DATABASE_URL in
  the app secrets — the local SQLite default is for local proof and is
  NOT durable hosting storage. Nothing here fakes that.
- Duplicate protection: a per-form submission token (same token twice ->
  the same booking back) plus a content fingerprint (identical name +
  phone + type + service + date resubmitted within 15 minutes -> the
  existing booking back, no second record, no second notification).
- Notification: SMTP when configured via SMTP_HOST/SMTP_PORT/SMTP_USER/
  SMTP_PASS (+ optional SMTP_FROM, NOTIFY_TO). Otherwise the record is
  stamped queued-not-sent with the reason. Delivery is never claimed
  that did not happen.
"""

from __future__ import annotations

import hashlib
import html
import os
import re
import smtplib
import sqlite3
import uuid
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path

# ------------------------------------------------------------------ config

SHOP_NOTIFY_DEFAULT = "cityboyink585@gmail.com"
DEV_OWNER_PASSWORD = "cityboy-owner-dev"  # local proof only; see owner_password()

REQUEST_TYPES = ["Free consultation", "Tattoo appointment", "Piercing"]

TATTOO_SERVICES = [
    "Custom tattooing",
    "Traditional tattooing",
    "Medical tattooing",
    "Cosmetic tattooing",
]
ALL_SERVICES = TATTOO_SERVICES + ["Piercing"]

# Auditor F3: services a request type may carry. A consultation is *about*
# a service, so it may name any of them; a piercing request may not carry
# a tattooing service, and a tattoo appointment may not carry Piercing.
SERVICES_BY_TYPE = {
    "Free consultation": ALL_SERVICES,
    "Tattoo appointment": TATTOO_SERVICES,
    "Piercing": ["Piercing"],
}

STATUSES = ["new", "confirmed", "done", "cancelled"]

DUPLICATE_WINDOW = timedelta(minutes=15)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS bookings (
    booking_id       TEXT PRIMARY KEY,
    created_at       TEXT NOT NULL,
    request_type     TEXT NOT NULL,
    service          TEXT NOT NULL,
    name             TEXT NOT NULL,
    phone            TEXT NOT NULL,
    email            TEXT,
    pref_date        TEXT NOT NULL,
    pref_time        TEXT,
    placement        TEXT,
    size             TEXT,
    idea             TEXT,
    status           TEXT NOT NULL DEFAULT 'new',
    dedupe_key       TEXT NOT NULL,
    submission_token TEXT,
    notify_status    TEXT NOT NULL DEFAULT 'pending',
    notify_detail    TEXT,
    notify_at        TEXT,
    updated_at       TEXT
);
CREATE INDEX IF NOT EXISTS idx_bookings_dedupe ON bookings (dedupe_key, created_at);
CREATE UNIQUE INDEX IF NOT EXISTS idx_bookings_token ON bookings (submission_token);
"""


def _secret(name: str, default: str | None = None) -> str | None:
    """Env first, then Streamlit secrets (when running inside Streamlit)."""
    val = os.environ.get(name)
    if val:
        return val
    try:
        import streamlit as st

        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass
    return default


def owner_password() -> tuple[str, bool]:
    """(password, using_dev_default). Production sets OWNER_PASSWORD."""
    pw = _secret("OWNER_PASSWORD")
    if pw:
        return pw, False
    return DEV_OWNER_PASSWORD, True


# ------------------------------------------------------------------ database

class _DB:
    """Thin wrapper so the same code runs on SQLite (local) and Postgres."""

    def __init__(self):
        url = _secret("DATABASE_URL")
        self.kind = "sqlite"
        self._pg_conn = None
        if url and url.startswith(("postgres://", "postgresql://")):
            import psycopg
            from psycopg.rows import dict_row

            self.kind = "postgres"
            self._pg_conn = psycopg.connect(url, row_factory=dict_row, autocommit=True)
            self._run_schema(lambda sql: self._pg_conn.execute(sql))
        else:
            if url and url.startswith("sqlite:///"):
                path = url[len("sqlite:///"):]
            else:
                path = _secret("BOOKINGS_DB_PATH") or str(Path(__file__).with_name("bookings.db"))
            self._sqlite_path = path
            conn = self._sqlite()
            try:
                conn.executescript(_SCHEMA)
                conn.commit()
            finally:
                conn.close()

    def _run_schema(self, execute):
        for stmt in _SCHEMA.split(";"):
            if stmt.strip():
                execute(stmt)

    def _sqlite(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._sqlite_path)
        conn.row_factory = sqlite3.Row
        return conn

    def execute(self, sql: str, params: tuple = ()) -> list[dict]:
        if self.kind == "postgres":
            cur = self._pg_conn.execute(sql.replace("?", "%s"), params)
            if cur.description is None:
                return []
            return [dict(r) for r in cur.fetchall()]
        conn = self._sqlite()
        try:
            cur = conn.execute(sql, params)
            rows = [dict(r) for r in cur.fetchall()] if cur.description else []
            conn.commit()
            return rows
        finally:
            conn.close()


_DB_SINGLETON: _DB | None = None


def db() -> _DB:
    global _DB_SINGLETON
    if _DB_SINGLETON is None:
        _DB_SINGLETON = _DB()
    return _DB_SINGLETON


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _new_booking_id(conn: _DB) -> str:
    for _ in range(20):
        bid = "CBI-" + uuid.uuid4().hex[:6].upper()
        if not conn.execute("SELECT booking_id FROM bookings WHERE booking_id = ?", (bid,)):
            return bid
    raise RuntimeError("could not allocate a booking id")


def _dedupe_key(data: dict) -> str:
    raw = "|".join(
        [
            re.sub(r"\s+", " ", data["name"].strip().lower()),
            re.sub(r"\D", "", data["phone"]),
            data["request_type"],
            data["service"],
            data["pref_date"].isoformat(),
        ]
    )
    return hashlib.sha256(raw.encode()).hexdigest()


# ------------------------------------------------------------------ validation

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_booking(data: dict, today: date | None = None) -> list[str]:
    """Server-side validation. Returns a list of error strings (empty = ok).

    Enforces the auditor's F3 (type/service consistency), F4 (fields adapt
    to type) and F5 (no past dates) regardless of what the form sent.
    """
    today = today or date.today()
    errors: list[str] = []
    rtype = data.get("request_type", "")
    service = data.get("service", "")

    if rtype not in REQUEST_TYPES:
        errors.append("Choose a request type.")
        return errors
    if service not in SERVICES_BY_TYPE[rtype]:
        errors.append(f"{service or 'That service'} is not available for a {rtype.lower()}.")

    if not (data.get("name") or "").strip():
        errors.append("Your name is required.")
    digits = re.sub(r"\D", "", data.get("phone") or "")
    if len(digits) < 7:
        errors.append("A valid phone number is required.")
    email = (data.get("email") or "").strip()
    if email and not _EMAIL_RE.match(email):
        errors.append("That email address does not look right.")

    pref = data.get("pref_date")
    if pref is None:
        errors.append("Pick a preferred date.")
    elif pref < today:
        errors.append("The preferred date cannot be in the past.")

    placement = (data.get("placement") or "").strip()
    size = (data.get("size") or "").strip()
    idea = (data.get("idea") or "").strip()
    if rtype == "Tattoo appointment":
        if not placement:
            errors.append("Where on your body? Placement is required.")
        if not size:
            errors.append("Approximate size is required.")
        if not idea:
            errors.append("Tell us your idea.")
    elif rtype == "Free consultation":
        if not idea:
            errors.append("Tell us what you want to talk through.")
    elif rtype == "Piercing":
        if not placement:
            errors.append("Which piercing? Placement is required.")
    return errors


# ------------------------------------------------------------------ create / read / update

def create_booking(data: dict, submission_token: str | None) -> tuple[dict, bool]:
    """Insert a booking, or return the existing one on a duplicate submit.

    Returns (record, created). created=False means duplicate protection
    fired — the caller must not re-notify the shop.
    Assumes validate_booking() already passed.
    """
    conn = db()
    if submission_token:
        rows = conn.execute(
            "SELECT * FROM bookings WHERE submission_token = ?", (submission_token,)
        )
        if rows:
            return rows[0], False

    key = _dedupe_key(data)
    cutoff = (_now() - DUPLICATE_WINDOW).isoformat()
    rows = conn.execute(
        "SELECT * FROM bookings WHERE dedupe_key = ? AND created_at >= ? "
        "ORDER BY created_at DESC",
        (key, cutoff),
    )
    if rows:
        return rows[0], False

    now = _now().isoformat()
    record = {
        "booking_id": _new_booking_id(conn),
        "created_at": now,
        "request_type": data["request_type"],
        "service": data["service"],
        "name": data["name"].strip(),
        "phone": data["phone"].strip(),
        "email": (data.get("email") or "").strip() or None,
        "pref_date": data["pref_date"].isoformat(),
        "pref_time": (data.get("pref_time") or "").strip() or None,
        "placement": (data.get("placement") or "").strip() or None,
        "size": (data.get("size") or "").strip() or None,
        "idea": (data.get("idea") or "").strip() or None,
        "status": "new",
        "dedupe_key": key,
        "submission_token": submission_token,
        "notify_status": "pending",
        "notify_detail": None,
        "notify_at": None,
        "updated_at": now,
    }
    conn.execute(
        "INSERT INTO bookings (booking_id, created_at, request_type, service, "
        "name, phone, email, pref_date, pref_time, placement, size, idea, "
        "status, dedupe_key, submission_token, notify_status, notify_detail, "
        "notify_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        tuple(record[k] for k in (
            "booking_id", "created_at", "request_type", "service", "name",
            "phone", "email", "pref_date", "pref_time", "placement", "size",
            "idea", "status", "dedupe_key", "submission_token",
            "notify_status", "notify_detail", "notify_at", "updated_at",
        )),
    )
    return record, True


def list_bookings() -> list[dict]:
    return db().execute("SELECT * FROM bookings ORDER BY created_at DESC")


def get_booking(booking_id: str) -> dict | None:
    rows = db().execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,))
    return rows[0] if rows else None


def update_status(booking_id: str, status: str) -> dict | None:
    if status not in STATUSES:
        raise ValueError(f"unknown status {status!r}")
    db().execute(
        "UPDATE bookings SET status = ?, updated_at = ? WHERE booking_id = ?",
        (status, _now().isoformat(), booking_id),
    )
    return get_booking(booking_id)


# ------------------------------------------------------------------ notification

def notify_shop(record: dict) -> tuple[str, str]:
    """Email the shop about a new booking; stamp the outcome on the record.

    Returns (notify_status, detail). When SMTP is not configured the
    status is 'queued-not-sent' with the reason — never a claimed send.
    """
    conn = db()
    host = _secret("SMTP_HOST")
    user = _secret("SMTP_USER")
    password = _secret("SMTP_PASS")
    if not (host and user and password):
        status, detail = (
            "queued-not-sent",
            "SMTP not configured (SMTP_HOST/SMTP_USER/SMTP_PASS not set) — "
            "booking is stored in the database; no email was sent.",
        )
    else:
        to_addr = _secret("NOTIFY_TO") or SHOP_NOTIFY_DEFAULT
        from_addr = _secret("SMTP_FROM") or user
        port = int(_secret("SMTP_PORT", "587"))
        lines = [
            f"New booking request — {record['booking_id']}",
            "",
            f"Request: {record['request_type']} / {record['service']}",
            f"Name: {record['name']}",
            f"Phone: {record['phone']}",
            f"Email: {record.get('email') or '—'}",
            f"Preferred date: {record['pref_date']} ({record.get('pref_time') or 'no time preference'})",
            f"Placement: {record.get('placement') or '—'}",
            f"Approx. size: {record.get('size') or '—'}",
            f"Idea / notes: {record.get('idea') or '—'}",
            "",
            "This is a request, not a confirmed appointment — call the "
            "customer to confirm a time. The booking record lives in the "
            "owner dashboard.",
        ]
        msg = EmailMessage()
        msg["Subject"] = f"City Boy Ink booking {record['booking_id']} — {record['request_type']}"
        msg["From"] = from_addr
        msg["To"] = to_addr
        msg.set_content("\n".join(lines))
        try:
            # Opportunistic TLS: upgrade with STARTTLS when the server
            # offers it (certificate verified by the default context);
            # port 465 uses implicit TLS. A plain localhost sink in local
            # proof simply does not offer STARTTLS.
            if port == 465:
                with smtplib.SMTP_SSL(host, port, timeout=20) as smtp:
                    smtp.login(user, password)
                    smtp.send_message(msg)
            else:
                with smtplib.SMTP(host, port, timeout=20) as smtp:
                    smtp.ehlo()
                    if "starttls" in smtp.esmtp_features:
                        smtp.starttls()
                        smtp.ehlo()
                    smtp.login(user, password)
                    smtp.send_message(msg)
            status, detail = "sent", f"Email sent to {to_addr} via {host}."
        except Exception as exc:  # delivery failed — say so, keep the record
            status, detail = "queued-not-sent", f"SMTP send failed: {exc}"
    conn.execute(
        "UPDATE bookings SET notify_status = ?, notify_detail = ?, "
        "notify_at = ?, updated_at = ? WHERE booking_id = ?",
        (status, detail, _now().isoformat(), _now().isoformat(), record["booking_id"]),
    )
    record = get_booking(record["booking_id"]) or record
    return status, detail


# ------------------------------------------------------------------ rendering safety

def esc(value) -> str:
    """Escape a customer-provided value for HTML rendered with
    unsafe_allow_html (auditor F6)."""
    return html.escape(str(value if value is not None else ""), quote=True)
