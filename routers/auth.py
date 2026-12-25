from urllib.parse import quote_plus

import pymysql
from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from db import (
    SESSION_COOKIE,
    get_conn,
    hash_password,
    resolve_role,
    sign_session,
    verify_password,
)

router = APIRouter(tags=["Auth"])
templates = Jinja2Templates(directory="templates")


def _home_for_role(role: str) -> str:
    if role == "Admin":
        return "/admin/cattle-sheds"
    if role == "Worker":
        return "/worker/daily-logs"
    return "/catalog"


@router.get("/login")
def login_page(request: Request, toast: str = "", error: str = ""):
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html",
        context={"toast": toast, "error": error},
    )


@router.post("/login")
def login_submit(email: str = Form(...), password: str = Form(...)):
    clean_email = email.strip().lower()
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT u.user_id, u.name, u.email, u.password,
                       a.user_id AS admin_id,
                       w.user_id AS worker_id,
                       c.user_id AS customer_id
                FROM `User` u
                LEFT JOIN Admin a ON a.user_id = u.user_id
                LEFT JOIN Worker w ON w.user_id = u.user_id
                LEFT JOIN Customer c ON c.user_id = u.user_id
                WHERE u.email = %s
                """,
                (clean_email,),
            )
            user = cur.fetchone()
    finally:
        conn.close()

    role = resolve_role(user) if user else None
    if not user or not role or not verify_password(password, user["password"]):
        return RedirectResponse(
            url=f"/login?error={quote_plus('Invalid email or password')}",
            status_code=303,
        )

    dest = _home_for_role(role)
    resp = RedirectResponse(
        url=f"{dest}?toast={quote_plus(f'Signed in as {user['name']}')}",
        status_code=303,
    )
    resp.set_cookie(SESSION_COOKIE, sign_session(user["user_id"]), httponly=True, samesite="lax")
    return resp


@router.get("/register")
def register_page(request: Request, error: str = ""):
    return templates.TemplateResponse(
        request=request,
        name="auth/register.html",
        context={"error": error},
    )


@router.post("/register")
def register_submit(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    delivery_address: str = Form(""),
    nid_number: str = Form(""),
    password: str = Form(...),
):
    clean_name = name.strip()
    clean_email = email.strip().lower()
    clean_phone = phone.strip()
    clean_addr = delivery_address.strip() or None
    clean_nid = nid_number.strip() or None
    pw_hash = hash_password(password)

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO `User` (name, email, password, phone)
                VALUES (%s, %s, %s, %s)
                """,
                (clean_name, clean_email, pw_hash, clean_phone),
            )
            new_user_id = cur.lastrowid
            cur.execute(
                """
                INSERT INTO Customer (user_id, delivery_address, nid_number)
                VALUES (%s, %s, %s)
                """,
                (new_user_id, clean_addr, clean_nid),
            )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return RedirectResponse(
            url=f"/register?error={quote_plus('An account with that email already exists')}",
            status_code=303,
        )
    except Exception:
        conn.rollback()
        return RedirectResponse(
            url=f"/register?error={quote_plus('Registration failed. Please try again.')}",
            status_code=303,
        )
    finally:
        conn.close()

    return RedirectResponse(
        url=f"/login?toast={quote_plus('Account created. Please sign in.')}",
        status_code=303,
    )


@router.get("/logout")
def logout():
    resp = RedirectResponse(url=f"/login?toast={quote_plus('Signed out')}", status_code=303)
    resp.delete_cookie(SESSION_COOKIE)
    return resp
