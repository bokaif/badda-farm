import hashlib
import hmac
import os
import secrets
from typing import Optional

import pymysql
from pymysql.constants import CLIENT
from pymysql.cursors import DictCursor
from fastapi import Request

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "badda_farm"),
    "charset": "utf8mb4",
    "cursorclass": DictCursor,
    "client_flag": CLIENT.FOUND_ROWS,
    "autocommit": False,
}

SESSION_SECRET = os.getenv("SESSION_SECRET", "badda-farm-session-secret")
SESSION_COOKIE = "bf_session"


def get_conn():
    return pymysql.connect(**DB_CONFIG)


def hash_password(plain: str) -> str:
    salt = secrets.token_hex(8)
    dk = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
    return f"pbkdf2_sha256${salt}${dk}"


def verify_password(plain: str, stored: str) -> bool:
    if stored.startswith("pbkdf2_sha256$"):
        parts = stored.split("$")
        if len(parts) != 3:
            return False
        _, salt, expected_hex = parts
        dk = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
        return hmac.compare_digest(dk, expected_hex)
    return hmac.compare_digest(plain, stored)


def sign_session(user_id: int) -> str:
    payload = str(user_id)
    sig = hmac.new(SESSION_SECRET.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def read_session_user_id(request: Request) -> Optional[int]:
    token = request.cookies.get(SESSION_COOKIE)
    if not token or "." not in token:
        return None
    payload, sig = token.split(".", 1)
    expected = hmac.new(SESSION_SECRET.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    return int(payload) if payload.isdigit() else None


def resolve_role(row: dict) -> Optional[str]:
    if row.get("admin_id") is not None:
        return "Admin"
    if row.get("worker_id") is not None:
        return "Worker"
    if row.get("customer_id") is not None:
        return "Customer"
    return None


def format_age(months: Optional[int]) -> str:
    m = max(0, int(months or 0))
    return f"{m // 12}y {m % 12}m"


def _initials(name: str) -> str:
    parts = (name or "").split()
    return "".join(p[0] for p in parts[:2]).upper() or "BF"


def get_current_user(request: Request) -> Optional[dict]:
    user_id = read_session_user_id(request)
    if not user_id:
        return None
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT u.user_id, u.name, u.email, u.phone,
                       a.user_id AS admin_id,
                       w.user_id AS worker_id,
                       c.user_id AS customer_id
                FROM `User` u
                LEFT JOIN Admin a ON a.user_id = u.user_id
                LEFT JOIN Worker w ON w.user_id = u.user_id
                LEFT JOIN Customer c ON c.user_id = u.user_id
                WHERE u.user_id = %s
                """,
                (user_id,),
            )
            row = cur.fetchone()
    finally:
        conn.close()

    if not row:
        return None
    role = resolve_role(row)
    if not role:
        return None
    return {
        "user_id": row["user_id"],
        "name": row["name"],
        "email": row["email"],
        "phone": row["phone"],
        "role": role,
        "initials": _initials(row["name"]),
    }


def get_active_rate(cur) -> dict:
    cur.execute(
        """
        SELECT rate_id, price_per_kg, effective_date
        FROM PricingRate
        ORDER BY effective_date DESC, rate_id DESC
        LIMIT 1
        """
    )
    row = cur.fetchone()
    return row or {"rate_id": None, "price_per_kg": 0, "effective_date": None}
