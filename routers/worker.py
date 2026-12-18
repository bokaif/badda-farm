from urllib.parse import quote_plus

import pymysql
from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from db import get_active_rate, get_conn, get_current_user

router = APIRouter(prefix="/worker", tags=["Worker"])
templates = Jinja2Templates(directory="templates")


def _redirect(url: str, toast: str = "", error: str = "") -> RedirectResponse:
    params = []
    if toast:
        params.append(f"toast={quote_plus(toast)}")
    if error:
        params.append(f"error={quote_plus(error)}")
    if params:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}{'&'.join(params)}"
    return RedirectResponse(url=url, status_code=303)


def _require_worker(request: Request):
    user = get_current_user(request)
    if not user:
        return None, _redirect("/login", error="Please sign in first")
    if user["role"] != "Worker":
        return None, _redirect("/login", error="Worker access required")
    return user, None


@router.get("/daily-logs")
def worker_daily_logs(request: Request, toast: str = "", error: str = ""):
    user, err = _require_worker(request)
    if err:
        return err

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)

            cur.execute(
                """
                SELECT c.tag_number, c.breed, s.shed_name
                FROM Cattle c
                INNER JOIN Shed s ON s.shed_id = c.shed_id
                ORDER BY c.tag_number ASC
                """
            )
            cattle = cur.fetchall()

            cur.execute(
                """
                SELECT feed_id, feed_name, stock_qty, unit
                FROM FeedType
                ORDER BY feed_id ASC
                """
            )
            feeds = cur.fetchall()
            for f in feeds:
                f["stock_qty"] = float(f["stock_qty"])

            cur.execute(
                """
                SELECT fd.feeding_datetime, fd.quantity,
                       u.name AS worker_name,
                       c.tag_number, c.breed,
                       ft.feed_name, ft.unit
                FROM Feeds fd
                INNER JOIN `User` u ON u.user_id = fd.worker_id
                INNER JOIN Cattle c ON c.tag_number = fd.tag_number
                INNER JOIN FeedType ft ON ft.feed_id = fd.feed_id
                ORDER BY fd.feeding_datetime DESC
                LIMIT 25
                """
            )
            logs = cur.fetchall()
            for log in logs:
                log["quantity"] = float(log["quantity"])
                log["feeding_datetime"] = str(log["feeding_datetime"])
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="worker/daily_logs.html",
        context={
            "page_title": "Daily Feeding Log",
            "active_nav": "worker-daily",
            "user": user,
            "active_rate": active_rate,
            "cattle": cattle,
            "feeds": feeds,
            "logs": logs,
            "toast": toast,
            "error": error,
        },
    )


@router.post("/daily-logs")
def worker_submit_feeding(
    request: Request,
    tag_number: str = Form(...),
    feed_id: int = Form(...),
    quantity: float = Form(...),
):
    user, err = _require_worker(request)
    if err:
        return err

    clean_tag = tag_number.strip().upper()
    if quantity <= 0:
        return _redirect("/worker/daily-logs", error="Quantity must be greater than 0")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE FeedType
                SET stock_qty = stock_qty - %s
                WHERE feed_id = %s
                  AND stock_qty >= %s
                """,
                (quantity, feed_id, quantity),
            )
            if cur.rowcount == 0:
                conn.rollback()
                return _redirect("/worker/daily-logs", error="Not enough feed stock available")

            cur.execute(
                """
                INSERT INTO Feeds (worker_id, feed_id, tag_number, feeding_datetime, quantity)
                VALUES (%s, %s, %s, NOW(), %s)
                """,
                (user["user_id"], feed_id, clean_tag, quantity),
            )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect("/worker/daily-logs", error="Invalid cattle tag or duplicate entry")
    except Exception:
        conn.rollback()
        return _redirect("/worker/daily-logs", error="Failed to save feeding log")
    finally:
        conn.close()

    return _redirect("/worker/daily-logs", toast=f"Logged feeding for {clean_tag}")
