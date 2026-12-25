from datetime import date, timedelta
from typing import List, Optional
from urllib.parse import quote_plus

import pymysql
from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from db import format_age, get_active_rate, get_conn, get_current_user, hash_password

router = APIRouter(prefix="/admin", tags=["Admin"])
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


def _require_user(request: Request, roles: tuple):
    user = get_current_user(request)
    if not user:
        return None, _redirect("/login", error="Please sign in first")
    if user["role"] not in roles:
        return None, _redirect("/login", error="Access denied")
    return user, None


# ------------------------------------------------------------------
# Group 1: Cattle & Sheds
# ------------------------------------------------------------------

@router.get("/cattle-sheds")
def cattle_sheds_page(
    request: Request,
    q: str = Query(""),
    breed: str = Query(""),
    shed_id: str = Query(""),
    status: str = Query("all"),
    toast: str = "",
    error: str = "",
):
    user, err = _require_user(request, ("Admin", "Worker"))
    if err:
        return err

    selected_shed_id = int(shed_id) if (shed_id and shed_id.strip().isdigit()) else None
    clean_q = q.strip()
    clean_breed = breed.strip()
    clean_status = status.strip() or "all"

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)

            cur.execute(
                """
                SELECT shed_id, shed_name, location, capacity
                FROM Shed
                ORDER BY shed_id ASC
                """
            )
            sheds = cur.fetchall()

            cur.execute(
                """
                SELECT c.shed_id, COUNT(*) AS occupied
                FROM Cattle c
                WHERE NOT EXISTS (
                    SELECT *
                    FROM Order_Contains oc
                    INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                    WHERE oc.tag_number = c.tag_number
                      AND co.order_status = 'Confirmed'
                )
                GROUP BY c.shed_id
                """
            )
            occ_map = {row["shed_id"]: row["occupied"] for row in cur.fetchall()}
            for s in sheds:
                s["occupied"] = occ_map.get(s["shed_id"], 0)
                s["occupancy_pct"] = min(100, int(round((s["occupied"] / max(1, s["capacity"])) * 100)))

            cur.execute(
                """
                SELECT oc.tag_number, co.order_status
                FROM Order_Contains oc
                INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                WHERE co.order_status IN ('Confirmed', 'Reserved', 'Pending')
                """
            )
            sold_tags = set()
            reserved_tags = set()
            for row in cur.fetchall():
                if row["order_status"] == "Confirmed":
                    sold_tags.add(row["tag_number"])
                else:
                    reserved_tags.add(row["tag_number"])

            where_clauses = []
            params = []
            if selected_shed_id is not None:
                where_clauses.append("c.shed_id = %s")
                params.append(selected_shed_id)
            if clean_breed:
                where_clauses.append("c.breed = %s")
                params.append(clean_breed)
            if clean_q:
                like_term = f"%{clean_q}%"
                where_clauses.append("(c.tag_number LIKE %s OR c.breed LIKE %s)")
                params.extend([like_term, like_term])

            where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
            cur.execute(
                f"""
                SELECT c.tag_number, c.breed, c.gender, c.date_of_birth,
                       TIMESTAMPDIFF(MONTH, c.date_of_birth, CURDATE()) AS age_months,
                       c.shed_id, s.shed_name, c.rate_id, pr.price_per_kg, c.selling_price,
                       p.seller_name, p.purchase_price, p.purchase_date
                FROM Cattle c
                INNER JOIN Shed s ON s.shed_id = c.shed_id
                INNER JOIN PricingRate pr ON pr.rate_id = c.rate_id
                LEFT JOIN Purchase p ON p.tag_number = c.tag_number
                {where_sql}
                ORDER BY c.tag_number ASC
                """,
                tuple(params),
            )
            raw_cattle = cur.fetchall()

            weight_map = {}
            health_map = {}
            if raw_cattle:
                tags = [c["tag_number"] for c in raw_cattle]
                placeholders = ",".join(["%s"] * len(tags))

                cur.execute(
                    f"""
                    SELECT wr.tag_number, wr.recorded_date, wr.weight, u.name AS worker_name
                    FROM WeightRecord wr
                    INNER JOIN `User` u ON u.user_id = wr.worker_id
                    WHERE wr.tag_number IN ({placeholders})
                    ORDER BY wr.recorded_date ASC, wr.weight_id ASC
                    """,
                    tuple(tags),
                )
                for row in cur.fetchall():
                    weight_map.setdefault(row["tag_number"], []).append(
                        {
                            "date": str(row["recorded_date"]),
                            "val": float(row["weight"]),
                            "worker_name": row["worker_name"],
                        }
                    )

                cur.execute(
                    f"""
                    SELECT hr.health_id, hr.tag_number, hr.record_type, hr.status,
                           hr.description, hr.record_date, hr.next_checkup, u.name AS worker_name
                    FROM HealthRecord hr
                    INNER JOIN `User` u ON u.user_id = hr.worker_id
                    WHERE hr.tag_number IN ({placeholders})
                    ORDER BY hr.record_date DESC, hr.health_id DESC
                    """,
                    tuple(tags),
                )
                for row in cur.fetchall():
                    health_map.setdefault(row["tag_number"], []).append(
                        {
                            "health_id": row["health_id"],
                            "type": row["record_type"],
                            "status": row["status"],
                            "desc": row["description"] or "",
                            "date": str(row["record_date"]),
                            "next": str(row["next_checkup"]) if row["next_checkup"] else "-",
                            "worker_name": row["worker_name"],
                        }
                    )

            cattle = []
            for c in raw_cattle:
                tag = c["tag_number"]
                if tag in sold_tags:
                    avail = "Sold"
                elif tag in reserved_tags:
                    avail = "Reserved"
                else:
                    avail = "Available"

                if clean_status in ("Available", "Reserved", "Sold") and avail != clean_status:
                    continue

                weights = weight_map.get(tag, [])
                health_logs = health_map.get(tag, [])
                init_wt = weights[0]["val"] if weights else 0.0
                live_wt = weights[-1]["val"] if weights else 0.0
                health_st = health_logs[0]["status"] if health_logs else "Healthy"
                rate_val = float(c["price_per_kg"] or 0)
                gain = int(round(live_wt - init_wt))

                c["date_of_birth"] = str(c["date_of_birth"])
                c["age_label"] = format_age(c["age_months"])
                c["purchase_date"] = str(c["purchase_date"]) if c["purchase_date"] else None
                c["initial_weight"] = init_wt
                c["live_weight"] = live_wt
                c["price_per_kg"] = rate_val
                c["estimated_price"] = round(live_wt * rate_val, 2)
                c["selling_price"] = float(c["selling_price"]) if c["selling_price"] is not None else None
                c["purchase_price"] = float(c["purchase_price"]) if c["purchase_price"] is not None else None
                c["health_status"] = health_st
                c["availability_status"] = avail
                c["weight_gain"] = f"+{gain} kg" if gain >= 0 else f"{gain} kg"
                c["weights"] = weights
                c["health_logs"] = health_logs
                cattle.append(c)

            cur.execute(
                """
                SELECT rate_id, price_per_kg, effective_date
                FROM PricingRate
                ORDER BY effective_date DESC, rate_id DESC
                """
            )
            rates = cur.fetchall()

            cur.execute(
                """
                SELECT w.user_id, u.name
                FROM Worker w
                INNER JOIN `User` u ON u.user_id = w.user_id
                ORDER BY u.name ASC
                """
            )
            workers = cur.fetchall()

            cur.execute("SELECT DISTINCT breed FROM Cattle ORDER BY breed ASC")
            breeds = [r["breed"] for r in cur.fetchall()]
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="admin/cattle_sheds.html",
        context={
            "page_title": "Cattle & Sheds",
            "active_nav": "cattle-sheds",
            "user": user,
            "active_rate": active_rate,
            "sheds": sheds,
            "cattle": cattle,
            "rates": rates,
            "workers": workers,
            "breeds": breeds,
            "filters": {
                "q": clean_q,
                "breed": clean_breed,
                "shed_id": str(selected_shed_id) if selected_shed_id else "",
                "status": clean_status,
            },
            "today_str": str(date.today()),
            "toast": toast,
            "error": error,
        },
    )


@router.post("/sheds/add")
def admin_add_shed(
    request: Request,
    shed_name: str = Form(...),
    location: str = Form(...),
    capacity: int = Form(...),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    clean_name = shed_name.strip()
    clean_loc = location.strip() or None
    if capacity < 1:
        return _redirect("/admin/cattle-sheds", error="Shed capacity must be at least 1")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO Shed (shed_name, location, capacity)
                VALUES (%s, %s, %s)
                """,
                (clean_name, clean_loc, capacity),
            )
        conn.commit()
    finally:
        conn.close()

    return _redirect("/admin/cattle-sheds", toast=f"Created {clean_name}")


@router.post("/cattle/add")
def admin_add_cattle(
    request: Request,
    tag_number: str = Form(...),
    breed: str = Form(...),
    gender: str = Form(...),
    date_of_birth: str = Form(...),
    shed_id: int = Form(...),
    rate_id: int = Form(...),
    worker_id: int = Form(...),
    initial_weight: float = Form(...),
    selling_price: Optional[str] = Form(None),
    intake_description: str = Form("Initial intake checkup passed"),
    seller_name: Optional[str] = Form(None),
    purchase_price: Optional[str] = Form(None),
    purchase_date: Optional[str] = Form(None),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    clean_tag = tag_number.strip().upper()
    clean_breed = breed.strip()
    clean_gender = gender.strip()
    parsed_selling = float(selling_price) if (selling_price and selling_price.strip()) else None
    clean_seller = seller_name.strip() if seller_name else ""
    parsed_purchase_price = float(purchase_price) if (purchase_price and purchase_price.strip()) else None
    today_date = date.today()
    next_checkup_date = today_date + timedelta(days=90)
    clean_purchase_date = purchase_date.strip() if (purchase_date and purchase_date.strip()) else str(today_date)

    if initial_weight <= 0:
        return _redirect("/admin/cattle-sheds", error="Initial weight must be greater than 0")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT capacity FROM Shed WHERE shed_id = %s", (shed_id,))
            shed_row = cur.fetchone()
            if not shed_row:
                conn.rollback()
                return _redirect("/admin/cattle-sheds", error="Selected shed not found")
            cur.execute(
                """
                SELECT COUNT(*) AS cnt
                FROM Cattle c
                WHERE c.shed_id = %s
                  AND NOT EXISTS (
                      SELECT *
                      FROM Order_Contains oc
                      INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                      WHERE oc.tag_number = c.tag_number
                        AND co.order_status = 'Confirmed'
                  )
                """,
                (shed_id,),
            )
            if cur.fetchone()["cnt"] >= shed_row["capacity"]:
                conn.rollback()
                return _redirect("/admin/cattle-sheds", error="Selected shed is at full capacity")

            cur.execute(
                """
                INSERT INTO Cattle (tag_number, breed, gender, date_of_birth, selling_price, shed_id, rate_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (clean_tag, clean_breed, clean_gender, date_of_birth, parsed_selling, shed_id, rate_id),
            )
            cur.execute(
                """
                INSERT INTO WeightRecord (recorded_date, weight, tag_number, worker_id)
                VALUES (%s, %s, %s, %s)
                """,
                (str(today_date), initial_weight, clean_tag, worker_id),
            )
            cur.execute(
                """
                INSERT INTO HealthRecord (record_type, status, description, record_date, next_checkup, tag_number, worker_id)
                VALUES ('Intake Check', 'Healthy', %s, %s, %s, %s, %s)
                """,
                (intake_description.strip() or "Initial intake exam passed", str(today_date), str(next_checkup_date), clean_tag, worker_id),
            )
            if clean_seller and parsed_purchase_price is not None:
                cur.execute(
                    """
                    INSERT INTO Purchase (seller_name, purchase_date, purchase_price, tag_number)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (clean_seller, clean_purchase_date, parsed_purchase_price, clean_tag),
                )
        conn.commit()
    except pymysql.err.IntegrityError as exc:
        conn.rollback()
        msg = f"Tag {clean_tag} already exists" if exc.args and exc.args[0] == 1062 else "Invalid shed, rate, or worker"
        return _redirect("/admin/cattle-sheds", error=msg)
    except Exception:
        conn.rollback()
        return _redirect("/admin/cattle-sheds", error="Failed to add cattle record")
    finally:
        conn.close()

    return _redirect("/admin/cattle-sheds", toast=f"Added {clean_breed} ({clean_tag})")


@router.post("/cattle/edit")
def admin_edit_cattle(
    request: Request,
    tag_number: str = Form(...),
    breed: str = Form(...),
    gender: str = Form(...),
    date_of_birth: str = Form(...),
    shed_id: int = Form(...),
    rate_id: int = Form(...),
    selling_price: Optional[str] = Form(None),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    clean_tag = tag_number.strip().upper()
    parsed_selling = float(selling_price) if (selling_price and selling_price.strip()) else None

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT shed_id FROM Cattle WHERE tag_number = %s", (clean_tag,))
            existing = cur.fetchone()
            if not existing:
                conn.rollback()
                return _redirect("/admin/cattle-sheds", error=f"Cattle {clean_tag} not found")
            if existing["shed_id"] != shed_id:
                cur.execute("SELECT capacity FROM Shed WHERE shed_id = %s", (shed_id,))
                shed_row = cur.fetchone()
                if not shed_row:
                    conn.rollback()
                    return _redirect("/admin/cattle-sheds", error="Selected shed not found")
                cur.execute(
                    """
                    SELECT COUNT(*) AS cnt
                    FROM Cattle c
                    WHERE c.shed_id = %s
                      AND NOT EXISTS (
                          SELECT *
                          FROM Order_Contains oc
                          INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                          WHERE oc.tag_number = c.tag_number
                            AND co.order_status = 'Confirmed'
                      )
                    """,
                    (shed_id,),
                )
                if cur.fetchone()["cnt"] >= shed_row["capacity"]:
                    conn.rollback()
                    return _redirect("/admin/cattle-sheds", error="Target shed is at full capacity")

            cur.execute(
                """
                UPDATE Cattle
                SET breed = %s,
                    gender = %s,
                    date_of_birth = %s,
                    selling_price = %s,
                    shed_id = %s,
                    rate_id = %s
                WHERE tag_number = %s
                """,
                (breed.strip(), gender.strip(), date_of_birth, parsed_selling, shed_id, rate_id, clean_tag),
            )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect("/admin/cattle-sheds", error="Invalid shed or pricing rate")
    finally:
        conn.close()

    return _redirect("/admin/cattle-sheds", toast=f"Updated {clean_tag}")


@router.post("/cattle/delete")
def admin_delete_cattle(request: Request, tag_number: str = Form(...)):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    clean_tag = tag_number.strip().upper()
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM Cattle WHERE tag_number = %s", (clean_tag,))
            if cur.rowcount == 0:
                conn.rollback()
                return _redirect("/admin/cattle-sheds", error=f"Cattle {clean_tag} not found")
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect(
            "/admin/cattle-sheds",
            error=f"Cannot delete {clean_tag} because it is linked to an order",
        )
    finally:
        conn.close()

    return _redirect("/admin/cattle-sheds", toast=f"Deleted {clean_tag}")


# ------------------------------------------------------------------
# Group 1: Worker Accounts & Shed Assignment
# ------------------------------------------------------------------

@router.get("/workers")
def admin_workers_page(request: Request, toast: str = "", error: str = ""):
    user, err = _require_user(request, ("Admin",))
    if err:
        return err

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)

            cur.execute(
                """
                SELECT w.user_id, u.name, u.email, u.phone, w.hire_date, w.salary
                FROM Worker w
                INNER JOIN `User` u ON u.user_id = w.user_id
                ORDER BY u.name ASC
                """
            )
            workers = cur.fetchall()

            cur.execute(
                """
                SELECT ws.worker_id, s.shed_id, s.shed_name
                FROM Worker_Shed ws
                INNER JOIN Shed s ON s.shed_id = ws.shed_id
                ORDER BY s.shed_id ASC
                """
            )
            shed_map = {}
            for row in cur.fetchall():
                shed_map.setdefault(row["worker_id"], []).append(
                    {"shed_id": row["shed_id"], "shed_name": row["shed_name"]}
                )

            for w in workers:
                assigned = shed_map.get(w["user_id"], [])
                w["hire_date"] = str(w["hire_date"]) if w["hire_date"] else ""
                w["salary"] = float(w["salary"]) if w["salary"] is not None else 0.0
                w["shed_ids"] = [s["shed_id"] for s in assigned]
                w["shed_names"] = [s["shed_name"] for s in assigned]

            cur.execute("SELECT shed_id, shed_name, location FROM Shed ORDER BY shed_id ASC")
            sheds = cur.fetchall()
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="admin/workers.html",
        context={
            "page_title": "Workers",
            "active_nav": "workers",
            "user": user,
            "active_rate": active_rate,
            "workers": workers,
            "sheds": sheds,
            "today_str": str(date.today()),
            "toast": toast,
            "error": error,
        },
    )


@router.post("/workers/add")
def admin_add_worker(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    password: str = Form(...),
    hire_date: str = Form(...),
    salary: float = Form(...),
    shed_ids: List[int] = Form(default=[]),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    if salary < 0:
        return _redirect("/admin/workers", error="Salary cannot be negative")
    if not shed_ids:
        return _redirect("/admin/workers", error="Assign at least one shed to the worker")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO `User` (name, email, password, phone)
                VALUES (%s, %s, %s, %s)
                """,
                (name.strip(), email.strip().lower(), hash_password(password), phone.strip()),
            )
            new_worker_id = cur.lastrowid

            cur.execute(
                """
                INSERT INTO Worker (user_id, hire_date, salary)
                VALUES (%s, %s, %s)
                """,
                (new_worker_id, hire_date, salary),
            )

            for sid in set(shed_ids):
                cur.execute(
                    """
                    INSERT INTO Worker_Shed (worker_id, shed_id)
                    VALUES (%s, %s)
                    """,
                    (new_worker_id, sid),
                )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect("/admin/workers", error="Email already exists or invalid shed selected")
    finally:
        conn.close()

    return _redirect("/admin/workers", toast=f"Added worker {name.strip()}")


@router.post("/workers/update")
def admin_update_worker(
    request: Request,
    worker_id: int = Form(...),
    name: str = Form(...),
    phone: str = Form(...),
    hire_date: str = Form(...),
    salary: float = Form(...),
    shed_ids: List[int] = Form(default=[]),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    if salary < 0:
        return _redirect("/admin/workers", error="Salary cannot be negative")
    if not shed_ids:
        return _redirect("/admin/workers", error="Assign at least one shed to the worker")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE `User`
                SET name = %s, phone = %s
                WHERE user_id = %s
                """,
                (name.strip(), phone.strip(), worker_id),
            )
            cur.execute(
                """
                UPDATE Worker
                SET hire_date = %s, salary = %s
                WHERE user_id = %s
                """,
                (hire_date, salary, worker_id),
            )
            cur.execute("DELETE FROM Worker_Shed WHERE worker_id = %s", (worker_id,))
            for sid in set(shed_ids):
                cur.execute(
                    """
                    INSERT INTO Worker_Shed (worker_id, shed_id)
                    VALUES (%s, %s)
                    """,
                    (worker_id, sid),
                )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect("/admin/workers", error="Could not update worker assignments")
    finally:
        conn.close()

    return _redirect("/admin/workers", toast=f"Updated worker {name.strip()}")


@router.post("/workers/delete")
def admin_delete_worker(request: Request, worker_id: int = Form(...)):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT user_id FROM Worker WHERE user_id = %s", (worker_id,))
            if not cur.fetchone():
                conn.rollback()
                return _redirect("/admin/workers", error="Worker not found")
            cur.execute("DELETE FROM `User` WHERE user_id = %s", (worker_id,))
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect(
            "/admin/workers",
            error="Cannot delete this worker because they have feeding, weight, or health logs",
        )
    finally:
        conn.close()

    return _redirect("/admin/workers", toast="Worker deleted")


# ------------------------------------------------------------------
# Group 2: Feed Stock
# ------------------------------------------------------------------

@router.get("/feeds")
def admin_feeds_page(request: Request, toast: str = "", error: str = ""):
    user, err = _require_user(request, ("Admin",))
    if err:
        return err

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)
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
                f["is_low"] = f["stock_qty"] < 150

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
                LIMIT 20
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
        name="admin/feeds.html",
        context={
            "page_title": "Feed Stock",
            "active_nav": "feeds",
            "user": user,
            "active_rate": active_rate,
            "feeds": feeds,
            "logs": logs,
            "toast": toast,
            "error": error,
        },
    )


@router.post("/feeds/add")
def admin_add_feed(
    request: Request,
    feed_name: str = Form(...),
    stock_qty: float = Form(...),
    unit: str = Form("kg"),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    if stock_qty < 0:
        return _redirect("/admin/feeds", error="Stock quantity cannot be negative")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO FeedType (feed_name, stock_qty, unit)
                VALUES (%s, %s, %s)
                """,
                (feed_name.strip(), stock_qty, unit.strip()),
            )
        conn.commit()
    finally:
        conn.close()

    return _redirect("/admin/feeds", toast=f"Added {feed_name.strip()}")


@router.post("/feeds/update")
def admin_update_feed(
    request: Request,
    feed_id: int = Form(...),
    stock_qty: float = Form(...),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    if stock_qty < 0:
        return _redirect("/admin/feeds", error="Stock quantity cannot be negative")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE FeedType
                SET stock_qty = %s
                WHERE feed_id = %s
                """,
                (stock_qty, feed_id),
            )
            if cur.rowcount == 0:
                conn.rollback()
                return _redirect("/admin/feeds", error="Feed type not found")
        conn.commit()
    finally:
        conn.close()

    return _redirect("/admin/feeds", toast="Stock updated")


# ------------------------------------------------------------------
# Group 3: Pricing, Purchases & Sales Profit/Loss
# ------------------------------------------------------------------

@router.get("/sales")
def admin_sales_page(request: Request, tab: str = Query("sales"), toast: str = "", error: str = ""):
    user, err = _require_user(request, ("Admin",))
    if err:
        return err

    active_tab = tab if tab in ("sales", "pricing", "purchases") else "sales"

    rates = []
    pricing_cattle = []
    purchases = []
    unpurchased_cattle = []
    sales = []
    pnl = {"sold_count": 0, "total_revenue": 0.0, "total_cost": 0.0, "net_profit": 0.0}

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)

            if active_tab in ("sales", "pricing"):
                live_weight_map = {}
                cur.execute(
                    """
                    SELECT tag_number, weight
                    FROM WeightRecord
                    ORDER BY recorded_date ASC, weight_id ASC
                    """
                )
                for w in cur.fetchall():
                    live_weight_map[w["tag_number"]] = float(w["weight"])

            if active_tab == "pricing":
                cur.execute(
                    """
                    SELECT rate_id, price_per_kg, effective_date
                    FROM PricingRate
                    ORDER BY effective_date DESC, rate_id DESC
                    """
                )
                rates = cur.fetchall()
                for r in rates:
                    r["price_per_kg"] = float(r["price_per_kg"])
                    r["effective_date"] = str(r["effective_date"])

                # Available cattle for accepting or overriding estimated price
                cur.execute(
                    """
                    SELECT c.tag_number, c.breed, s.shed_name, c.selling_price, pr.price_per_kg
                    FROM Cattle c
                    INNER JOIN Shed s ON s.shed_id = c.shed_id
                    INNER JOIN PricingRate pr ON pr.rate_id = c.rate_id
                    WHERE NOT EXISTS (
                        SELECT *
                        FROM Order_Contains oc
                        INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                        WHERE oc.tag_number = c.tag_number
                          AND co.order_status IN ('Pending', 'Reserved', 'Confirmed')
                    )
                    ORDER BY c.tag_number ASC
                    """
                )
                for r in cur.fetchall():
                    wt = live_weight_map.get(r["tag_number"], 0.0)
                    rate_val = float(r["price_per_kg"] or 0)
                    est = round(wt * rate_val, 2)
                    pricing_cattle.append(
                        {
                            "tag_number": r["tag_number"],
                            "breed": r["breed"],
                            "shed_name": r["shed_name"],
                            "live_weight": wt,
                            "price_per_kg": rate_val,
                            "estimated_price": est,
                            "selling_price": float(r["selling_price"]) if r["selling_price"] is not None else None,
                        }
                    )

            elif active_tab == "purchases":
                cur.execute(
                    """
                    SELECT p.purchase_id, p.tag_number, c.breed, p.seller_name, p.purchase_date, p.purchase_price
                    FROM Purchase p
                    INNER JOIN Cattle c ON c.tag_number = p.tag_number
                    ORDER BY p.purchase_date DESC, p.purchase_id DESC
                    """
                )
                purchases = cur.fetchall()
                for p in purchases:
                    p["purchase_date"] = str(p["purchase_date"])
                    p["purchase_price"] = float(p["purchase_price"])

                cur.execute(
                    """
                    SELECT c.tag_number, c.breed
                    FROM Cattle c
                    WHERE NOT EXISTS (
                        SELECT *
                        FROM Purchase p
                        WHERE p.tag_number = c.tag_number
                    )
                    ORDER BY c.tag_number ASC
                    """
                )
                unpurchased_cattle = cur.fetchall()

            else:
                # Confirmed sales history and profit/loss calculation
                cur.execute(
                    """
                    SELECT co.order_id, co.order_date, u.name AS customer_name,
                           c.tag_number, c.breed, c.selling_price, pr.price_per_kg,
                           p.purchase_price, p.seller_name
                    FROM CustomerOrder co
                    INNER JOIN `User` u ON u.user_id = co.customer_id
                    INNER JOIN Order_Contains oc ON oc.order_id = co.order_id
                    INNER JOIN Cattle c ON c.tag_number = oc.tag_number
                    INNER JOIN PricingRate pr ON pr.rate_id = c.rate_id
                    LEFT JOIN Purchase p ON p.tag_number = c.tag_number
                    WHERE co.order_status = 'Confirmed'
                    ORDER BY co.order_date DESC, co.order_id DESC
                    """
                )
                total_revenue = 0.0
                total_cost = 0.0
                for row in cur.fetchall():
                    if row["selling_price"] is not None:
                        sell = float(row["selling_price"])
                    else:
                        sell = round(live_weight_map.get(row["tag_number"], 0.0) * float(row["price_per_kg"] or 0), 2)
                    cost = float(row["purchase_price"]) if row["purchase_price"] is not None else 0.0
                    profit = round(sell - cost, 2)
                    total_revenue += sell
                    total_cost += cost
                    sales.append(
                        {
                            "order_id": row["order_id"],
                            "order_date": str(row["order_date"]),
                            "customer_name": row["customer_name"],
                            "tag_number": row["tag_number"],
                            "breed": row["breed"],
                            "seller_name": row["seller_name"] or "Farm-born",
                            "purchase_price": cost,
                            "selling_price": sell,
                            "profit": profit,
                        }
                    )

                pnl = {
                    "sold_count": len(sales),
                    "total_revenue": round(total_revenue, 2),
                    "total_cost": round(total_cost, 2),
                    "net_profit": round(total_revenue - total_cost, 2),
                }
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="admin/sales.html",
        context={
            "page_title": "Pricing & Sales",
            "active_nav": "sales",
            "active_tab": active_tab,
            "user": user,
            "active_rate": active_rate,
            "rates": rates,
            "pricing_cattle": pricing_cattle,
            "purchases": purchases,
            "unpurchased_cattle": unpurchased_cattle,
            "sales": sales,
            "pnl": pnl,
            "today_str": str(date.today()),
            "toast": toast,
            "error": error,
        },
    )


@router.post("/pricing/add")
def admin_add_pricing_rate(
    request: Request,
    price_per_kg: float = Form(...),
    effective_date: str = Form(...),
    apply_available: Optional[str] = Form(None),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    if price_per_kg <= 0:
        return _redirect("/admin/sales?tab=pricing", error="Price per kg must be greater than 0")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO PricingRate (price_per_kg, effective_date)
                VALUES (%s, %s)
                """,
                (price_per_kg, effective_date),
            )
            new_rate_id = cur.lastrowid
            if apply_available == "1":
                cur.execute(
                    """
                    UPDATE Cattle c
                    SET c.rate_id = %s
                    WHERE NOT EXISTS (
                        SELECT *
                        FROM Order_Contains oc
                        INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                        WHERE oc.tag_number = c.tag_number
                          AND co.order_status IN ('Pending', 'Reserved', 'Confirmed')
                    )
                    """,
                    (new_rate_id,),
                )
        conn.commit()
    finally:
        conn.close()

    return _redirect("/admin/sales?tab=pricing", toast=f"Added rate ৳{price_per_kg:,.0f}/kg")


@router.post("/pricing/set-price")
def admin_set_selling_price(
    request: Request,
    tag_number: str = Form(...),
    selling_price: float = Form(...),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    if selling_price <= 0:
        return _redirect("/admin/sales?tab=pricing", error="Selling price must be greater than 0")

    clean_tag = tag_number.strip().upper()
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE Cattle
                SET selling_price = %s
                WHERE tag_number = %s
                """,
                (selling_price, clean_tag),
            )
            if cur.rowcount == 0:
                conn.rollback()
                return _redirect("/admin/sales?tab=pricing", error=f"Cattle {clean_tag} not found")
        conn.commit()
    finally:
        conn.close()

    return _redirect("/admin/sales?tab=pricing", toast=f"Updated selling price for {clean_tag}")


@router.post("/purchases/add")
def admin_add_purchase(
    request: Request,
    tag_number: str = Form(...),
    seller_name: str = Form(...),
    purchase_date: str = Form(...),
    purchase_price: float = Form(...),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    if purchase_price <= 0:
        return _redirect("/admin/sales?tab=purchases", error="Purchase price must be greater than 0")

    clean_tag = tag_number.strip().upper()
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO Purchase (seller_name, purchase_date, purchase_price, tag_number)
                VALUES (%s, %s, %s, %s)
                """,
                (seller_name.strip(), purchase_date, purchase_price, clean_tag),
            )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect("/admin/sales?tab=purchases", error=f"Purchase already recorded for {clean_tag}")
    finally:
        conn.close()

    return _redirect("/admin/sales?tab=purchases", toast=f"Recorded purchase for {clean_tag}")


# ------------------------------------------------------------------
# Group 3 & 4: Orders & Payments
# ------------------------------------------------------------------

@router.get("/orders")
def admin_orders_page(request: Request, status: str = Query("all"), toast: str = "", error: str = ""):
    user, err = _require_user(request, ("Admin",))
    if err:
        return err

    clean_status = status.strip() or "all"
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)
            where_sql = ""
            params = []
            if clean_status in ("Reserved", "Pending", "Confirmed", "Cancelled"):
                where_sql = "WHERE co.order_status = %s"
                params.append(clean_status)

            cur.execute(
                f"""
                SELECT co.order_id, co.order_date, co.order_status,
                       u.name AS customer_name, u.phone AS customer_phone
                FROM CustomerOrder co
                INNER JOIN `User` u ON u.user_id = co.customer_id
                {where_sql}
                ORDER BY co.order_id DESC
                """,
                tuple(params),
            )
            orders = cur.fetchall()

            items_by_order = {}
            payment_by_order = {}
            if orders:
                order_ids = [o["order_id"] for o in orders]
                placeholders = ",".join(["%s"] * len(order_ids))

                cur.execute(
                    f"""
                    SELECT oc.order_id, c.tag_number, c.breed, c.selling_price, pr.price_per_kg
                    FROM Order_Contains oc
                    INNER JOIN Cattle c ON c.tag_number = oc.tag_number
                    INNER JOIN PricingRate pr ON pr.rate_id = c.rate_id
                    WHERE oc.order_id IN ({placeholders})
                    ORDER BY c.tag_number ASC
                    """,
                    tuple(order_ids),
                )
                order_items = cur.fetchall()
                for row in order_items:
                    if row["selling_price"] is not None:
                        price = float(row["selling_price"])
                    else:
                        cur.execute(
                            """
                            SELECT weight FROM WeightRecord
                            WHERE tag_number = %s
                            ORDER BY recorded_date DESC, weight_id DESC
                            LIMIT 1
                            """,
                            (row["tag_number"],),
                        )
                        w_row = cur.fetchone()
                        price = float(w_row["weight"] if w_row else 0) * float(row["price_per_kg"] or 0)
                    items_by_order.setdefault(row["order_id"], []).append(
                        {"label": f"{row['tag_number']} ({row['breed']})", "price": price}
                    )

                cur.execute(
                    f"""
                    SELECT order_id, payment_method, payment_status
                    FROM Payment
                    WHERE order_id IN ({placeholders})
                    ORDER BY payment_id ASC
                    """,
                    tuple(order_ids),
                )
                for p in cur.fetchall():
                    payment_by_order[p["order_id"]] = p

            for o in orders:
                items = items_by_order.get(o["order_id"], [])
                pay = payment_by_order.get(o["order_id"])
                o["order_date"] = str(o["order_date"])
                o["cattle_summary"] = ", ".join(i["label"] for i in items)
                o["cattle_count"] = len(items)
                o["total_amount"] = round(sum(i["price"] for i in items), 2)
                o["payment_method"] = pay["payment_method"] if pay else "-"
                o["payment_status"] = pay["payment_status"] if pay else "-"
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="admin/orders.html",
        context={
            "page_title": "Orders & Payments",
            "active_nav": "orders",
            "user": user,
            "active_rate": active_rate,
            "orders": orders,
            "selected_status": clean_status,
            "toast": toast,
            "error": error,
        },
    )


@router.post("/orders/resolve")
def admin_resolve_order(
    request: Request,
    order_id: int = Form(...),
    action: str = Form(...),
):
    _, err = _require_user(request, ("Admin",))
    if err:
        return err

    if action == "confirm":
        new_status = "Confirmed"
        new_pay_status = "Verified"
    elif action == "cancel":
        new_status = "Cancelled"
        new_pay_status = "Rejected"
    else:
        return _redirect("/admin/orders", error="Invalid action")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE CustomerOrder
                SET order_status = %s
                WHERE order_id = %s
                  AND order_status IN ('Pending', 'Reserved')
                """,
                (new_status, order_id),
            )
            if cur.rowcount == 0:
                conn.rollback()
                return _redirect("/admin/orders", error=f"Order #{order_id} cannot be updated")

            cur.execute(
                """
                UPDATE Payment
                SET payment_status = %s
                WHERE order_id = %s
                """,
                (new_pay_status, order_id),
            )
        conn.commit()
    finally:
        conn.close()

    return _redirect("/admin/orders", toast=f"Order #{order_id} marked {new_status}")
