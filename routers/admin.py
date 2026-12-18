from datetime import date, timedelta
from typing import Optional
from urllib.parse import quote_plus

import pymysql
from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from db import format_age, get_active_rate, get_conn, get_current_user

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


@router.get("/cattle-sheds")
def cattle_sheds_page(
    request: Request,
    q: str = Query(""),
    breed: str = Query(""),
    shed_id: str = Query(""),
    status: str = Query("all"),
    view: str = Query("cards"),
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
                SELECT s.shed_id, s.shed_name, s.location, s.capacity,
                       COUNT(c.tag_number) AS total_records
                FROM Shed s
                LEFT JOIN Cattle c ON c.shed_id = s.shed_id
                GROUP BY s.shed_id, s.shed_name, s.location, s.capacity
                ORDER BY s.shed_id ASC
                """
            )
            sheds = cur.fetchall()

            cur.execute(
                """
                SELECT DISTINCT oc.tag_number
                FROM Order_Contains oc
                INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                WHERE co.order_status = 'Confirmed'
                """
            )
            sold_tags = {row["tag_number"] for row in cur.fetchall()}

            cur.execute(
                """
                SELECT DISTINCT oc.tag_number
                FROM Order_Contains oc
                INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                WHERE co.order_status IN ('Pending', 'Reserved')
                """
            )
            reserved_tags = {row["tag_number"] for row in cur.fetchall()}

            # Count active (not sold) cattle per shed
            cur.execute("SELECT tag_number, shed_id FROM Cattle")
            occ_map = {}
            for row in cur.fetchall():
                if row["tag_number"] not in sold_tags:
                    occ_map[row["shed_id"]] = occ_map.get(row["shed_id"], 0) + 1
            for s in sheds:
                s["occupied"] = occ_map.get(s["shed_id"], 0)
                s["occupancy_pct"] = min(100, int(round((s["occupied"] / max(1, s["capacity"])) * 100)))

            # Simple flat join for cattle with optional WHERE filters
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
            "display_mode": view if view in ("cards", "table") else "cards",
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
            if cur.rowcount == 0:
                conn.rollback()
                return _redirect("/admin/cattle-sheds", error=f"Cattle {clean_tag} not found")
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
                INNER JOIN Customer cu ON cu.user_id = co.customer_id
                INNER JOIN `User` u ON u.user_id = cu.user_id
                {where_sql}
                ORDER BY co.order_id DESC
                """,
                tuple(params),
            )
            orders = cur.fetchall()

            items_by_order = {}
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

            for o in orders:
                items = items_by_order.get(o["order_id"], [])
                o["order_date"] = str(o["order_date"])
                o["cattle_summary"] = ", ".join(i["label"] for i in items)
                o["cattle_count"] = len(items)
                o["total_amount"] = round(sum(i["price"] for i in items), 2)
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="admin/orders.html",
        context={
            "page_title": "Customer Orders",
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
    elif action == "cancel":
        new_status = "Cancelled"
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
        conn.commit()
    finally:
        conn.close()

    return _redirect("/admin/orders", toast=f"Order #{order_id} marked {new_status}")
