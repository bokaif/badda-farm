from datetime import date
from typing import Optional
from urllib.parse import quote_plus

import pymysql
from fastapi import APIRouter, Form, Query, Request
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


def _get_worker_sheds(cur, worker_id: int) -> list:
    cur.execute(
        """
        SELECT s.shed_id, s.shed_name, s.location
        FROM Worker_Shed ws
        INNER JOIN Shed s ON s.shed_id = ws.shed_id
        WHERE ws.worker_id = %s
        ORDER BY s.shed_id ASC
        """,
        (worker_id,),
    )
    return cur.fetchall()


@router.get("/daily-logs")
def worker_daily_logs(request: Request, toast: str = "", error: str = ""):
    user, err = _require_worker(request)
    if err:
        return err

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)
            assigned_sheds = _get_worker_sheds(cur, user["user_id"])

            cur.execute(
                """
                SELECT c.tag_number, c.breed, s.shed_name
                FROM Cattle c
                INNER JOIN Shed s ON s.shed_id = c.shed_id
                WHERE NOT EXISTS (
                    SELECT *
                    FROM Order_Contains oc
                    INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                    WHERE oc.tag_number = c.tag_number
                      AND co.order_status = 'Confirmed'
                )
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
            "assigned_sheds": assigned_sheds,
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


# ------------------------------------------------------------------
# Group 2: Live Weight Logs & Weight Gain Monitoring
# ------------------------------------------------------------------

@router.get("/weights")
def worker_weights_page(request: Request, tag: str = Query(""), toast: str = "", error: str = ""):
    user, err = _require_worker(request)
    if err:
        return err

    selected_tag = tag.strip().upper()
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)

            cur.execute(
                """
                SELECT c.tag_number, c.breed, s.shed_name
                FROM Cattle c
                INNER JOIN Shed s ON s.shed_id = c.shed_id
                WHERE NOT EXISTS (
                    SELECT *
                    FROM Order_Contains oc
                    INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                    WHERE oc.tag_number = c.tag_number
                      AND co.order_status = 'Confirmed'
                )
                ORDER BY c.tag_number ASC
                """
            )
            cattle = cur.fetchall()

            # Load all weights in chronological order to compute initial, latest, and gain per cow
            cur.execute(
                """
                SELECT wr.weight_id, wr.recorded_date, wr.weight,
                       wr.tag_number, c.breed, u.name AS worker_name
                FROM WeightRecord wr
                INNER JOIN Cattle c ON c.tag_number = wr.tag_number
                INNER JOIN `User` u ON u.user_id = wr.worker_id
                ORDER BY wr.recorded_date ASC, wr.weight_id ASC
                """
            )
            all_weights = cur.fetchall()

            by_tag = {}
            for w in all_weights:
                by_tag.setdefault(w["tag_number"], []).append(float(w["weight"]))

            summaries = []
            for c in cattle:
                vals = by_tag.get(c["tag_number"], [])
                init_wt = vals[0] if vals else 0.0
                live_wt = vals[-1] if vals else 0.0
                gain = round(live_wt - init_wt, 1)
                summaries.append(
                    {
                        "tag_number": c["tag_number"],
                        "breed": c["breed"],
                        "shed_name": c["shed_name"],
                        "initial_weight": init_wt,
                        "live_weight": live_wt,
                        "gain": gain,
                        "readings": len(vals),
                    }
                )

            records = []
            for w in reversed(all_weights):
                if selected_tag and w["tag_number"] != selected_tag:
                    continue
                records.append(
                    {
                        "weight_id": w["weight_id"],
                        "recorded_date": str(w["recorded_date"]),
                        "weight": float(w["weight"]),
                        "tag_number": w["tag_number"],
                        "breed": w["breed"],
                        "worker_name": w["worker_name"],
                    }
                )
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="worker/weights.html",
        context={
            "page_title": "Weight Logs",
            "active_nav": "worker-weights",
            "user": user,
            "active_rate": active_rate,
            "cattle": cattle,
            "summaries": summaries,
            "records": records[:30],
            "selected_tag": selected_tag,
            "today_str": str(date.today()),
            "toast": toast,
            "error": error,
        },
    )


@router.post("/weights")
def worker_add_weight(
    request: Request,
    tag_number: str = Form(...),
    recorded_date: str = Form(...),
    weight: float = Form(...),
):
    user, err = _require_worker(request)
    if err:
        return err

    if weight <= 0:
        return _redirect("/worker/weights", error="Weight must be greater than 0")

    clean_tag = tag_number.strip().upper()
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO WeightRecord (recorded_date, weight, tag_number, worker_id)
                VALUES (%s, %s, %s, %s)
                """,
                (recorded_date, weight, clean_tag, user["user_id"]),
            )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect("/worker/weights", error="Invalid cattle tag selected")
    finally:
        conn.close()

    return _redirect("/worker/weights", toast=f"Logged {weight:g} kg for {clean_tag}")


# ------------------------------------------------------------------
# Group 2: Health Records & Medical Attention Alerts
# ------------------------------------------------------------------

@router.get("/health")
def worker_health_page(request: Request, status: str = Query("all"), toast: str = "", error: str = ""):
    user, err = _require_worker(request)
    if err:
        return err

    clean_status = status.strip() or "all"
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)

            cur.execute(
                """
                SELECT c.tag_number, c.breed, s.shed_name
                FROM Cattle c
                INNER JOIN Shed s ON s.shed_id = c.shed_id
                WHERE NOT EXISTS (
                    SELECT *
                    FROM Order_Contains oc
                    INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                    WHERE oc.tag_number = c.tag_number
                      AND co.order_status = 'Confirmed'
                )
                ORDER BY c.tag_number ASC
                """
            )
            cattle = cur.fetchall()
            cattle_map = {c["tag_number"]: c for c in cattle}

            cur.execute(
                """
                SELECT hr.health_id, hr.record_type, hr.status, hr.description,
                       hr.record_date, hr.next_checkup, hr.tag_number,
                       c.breed, u.name AS worker_name
                FROM HealthRecord hr
                INNER JOIN Cattle c ON c.tag_number = hr.tag_number
                INNER JOIN `User` u ON u.user_id = hr.worker_id
                ORDER BY hr.record_date DESC, hr.health_id DESC
                """
            )
            all_records = cur.fetchall()

            # Find each cow's latest health status to list cattle needing attention
            latest_by_tag = {}
            for r in all_records:
                if r["tag_number"] not in latest_by_tag:
                    latest_by_tag[r["tag_number"]] = r

            attention_cattle = []
            for tag, r in latest_by_tag.items():
                if tag in cattle_map and r["status"] in ("Needs Attention", "Under Treatment"):
                    info = cattle_map[tag]
                    attention_cattle.append(
                        {
                            "tag_number": tag,
                            "breed": r["breed"],
                            "shed_name": info.get("shed_name", ""),
                            "status": r["status"],
                            "record_type": r["record_type"],
                            "description": r["description"] or "",
                            "record_date": str(r["record_date"]),
                            "next_checkup": str(r["next_checkup"]) if r["next_checkup"] else "-",
                        }
                    )

            records = []
            for r in all_records:
                if clean_status == "attention" and r["status"] not in ("Needs Attention", "Under Treatment"):
                    continue
                if clean_status == "Healthy" and r["status"] != "Healthy":
                    continue
                records.append(
                    {
                        "health_id": r["health_id"],
                        "tag_number": r["tag_number"],
                        "breed": r["breed"],
                        "record_type": r["record_type"],
                        "status": r["status"],
                        "description": r["description"] or "",
                        "record_date": str(r["record_date"]),
                        "next_checkup": str(r["next_checkup"]) if r["next_checkup"] else "-",
                        "worker_name": r["worker_name"],
                    }
                )
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="worker/health.html",
        context={
            "page_title": "Health Records",
            "active_nav": "worker-health",
            "user": user,
            "active_rate": active_rate,
            "cattle": cattle,
            "attention_cattle": attention_cattle,
            "records": records,
            "selected_status": clean_status,
            "today_str": str(date.today()),
            "toast": toast,
            "error": error,
        },
    )


@router.post("/health")
def worker_add_health(
    request: Request,
    tag_number: str = Form(...),
    record_type: str = Form(...),
    status: str = Form(...),
    description: str = Form(...),
    record_date: str = Form(...),
    next_checkup: Optional[str] = Form(None),
):
    user, err = _require_worker(request)
    if err:
        return err

    clean_tag = tag_number.strip().upper()
    clean_next = next_checkup.strip() if (next_checkup and next_checkup.strip()) else None

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO HealthRecord (record_type, status, description, record_date, next_checkup, tag_number, worker_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (record_type.strip(), status.strip(), description.strip(), record_date, clean_next, clean_tag, user["user_id"]),
            )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect("/worker/health", error="Invalid cattle tag selected")
    finally:
        conn.close()

    return _redirect("/worker/health", toast=f"Saved health record for {clean_tag}")
