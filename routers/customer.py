from typing import List, Optional
from urllib.parse import quote_plus

import pymysql
from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from db import format_age, get_active_rate, get_conn, get_current_user

router = APIRouter(tags=["Customer"])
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


def _require_customer(request: Request):
    user = get_current_user(request)
    if not user:
        return None, _redirect("/login", error="Please sign in first")
    if user["role"] != "Customer":
        return None, _redirect("/login", error="Customer account required")
    return user, None


@router.get("/catalog")
def customer_catalog(
    request: Request,
    q: str = Query(""),
    breed: str = Query(""),
    min_weight: Optional[str] = Query(None),
    max_weight: Optional[str] = Query(None),
    min_price: Optional[str] = Query(None),
    max_price: Optional[str] = Query(None),
    sort: str = Query("weight_desc"),
    toast: str = "",
    error: str = "",
):
    user, err = _require_customer(request)
    if err:
        return err

    min_w = float(min_weight) if (min_weight and min_weight.strip()) else None
    max_w = float(max_weight) if (max_weight and max_weight.strip()) else None
    min_p = float(min_price) if (min_price and min_price.strip()) else None
    max_p = float(max_price) if (max_price and max_price.strip()) else None
    clean_q = q.strip()
    clean_breed = breed.strip()

    extra_clauses = []
    params = []
    if clean_breed:
        extra_clauses.append("c.breed = %s")
        params.append(clean_breed)
    if clean_q:
        like_term = f"%{clean_q}%"
        extra_clauses.append("(c.tag_number LIKE %s OR c.breed LIKE %s)")
        params.extend([like_term, like_term])

    extra_sql = ("AND " + " AND ".join(extra_clauses)) if extra_clauses else ""

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)
            cur.execute(
                f"""
                SELECT c.tag_number, c.breed, c.gender,
                       TIMESTAMPDIFF(MONTH, c.date_of_birth, CURDATE()) AS age_months,
                       c.selling_price, pr.price_per_kg
                FROM Cattle c
                INNER JOIN PricingRate pr ON pr.rate_id = c.rate_id
                WHERE NOT EXISTS (
                    SELECT *
                    FROM Order_Contains oc
                    INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                    WHERE oc.tag_number = c.tag_number
                      AND co.order_status IN ('Pending', 'Reserved', 'Confirmed')
                )
                {extra_sql}
                ORDER BY c.tag_number ASC
                """,
                tuple(params),
            )
            rows = cur.fetchall()

            live_weight_map = {}
            health_status_map = {}
            if rows:
                tags = [r["tag_number"] for r in rows]
                placeholders = ",".join(["%s"] * len(tags))

                cur.execute(
                    f"""
                    SELECT tag_number, weight
                    FROM WeightRecord
                    WHERE tag_number IN ({placeholders})
                    ORDER BY recorded_date ASC, weight_id ASC
                    """,
                    tuple(tags),
                )
                for w in cur.fetchall():
                    live_weight_map[w["tag_number"]] = float(w["weight"])

                cur.execute(
                    f"""
                    SELECT tag_number, status
                    FROM HealthRecord
                    WHERE tag_number IN ({placeholders})
                    ORDER BY record_date ASC, health_id ASC
                    """,
                    tuple(tags),
                )
                for h in cur.fetchall():
                    health_status_map[h["tag_number"]] = h["status"]

            cattle = []
            for r in rows:
                tag = r["tag_number"]
                # Only show healthy cattle on the customer catalog
                if health_status_map.get(tag, "Healthy") != "Healthy":
                    continue
                wt = live_weight_map.get(tag, 0.0)
                price = (
                    float(r["selling_price"])
                    if r["selling_price"] is not None
                    else round(wt * float(r["price_per_kg"] or 0), 2)
                )
                if min_w is not None and wt < min_w:
                    continue
                if max_w is not None and wt > max_w:
                    continue
                if min_p is not None and price < min_p:
                    continue
                if max_p is not None and price > max_p:
                    continue
                cattle.append(
                    {
                        "tag_number": tag,
                        "breed": r["breed"],
                        "gender": r["gender"],
                        "age_label": format_age(r["age_months"]),
                        "live_weight": wt,
                        "selling_price": price,
                    }
                )

            if sort == "price_asc":
                cattle.sort(key=lambda x: x["selling_price"])
            elif sort == "price_desc":
                cattle.sort(key=lambda x: x["selling_price"], reverse=True)
            else:
                cattle.sort(key=lambda x: x["live_weight"], reverse=True)

            cur.execute("SELECT DISTINCT breed FROM Cattle ORDER BY breed ASC")
            breeds = [r["breed"] for r in cur.fetchall()]

            cur.execute(
                "SELECT COUNT(*) AS cnt FROM CustomerOrder WHERE customer_id = %s",
                (user["user_id"],),
            )
            orders_count = cur.fetchone()["cnt"]
    finally:
        conn.close()

    return templates.TemplateResponse(
        request=request,
        name="customer/catalog.html",
        context={
            "page_title": "Browse Cattle",
            "active_nav": "customer-catalog",
            "user": user,
            "active_rate": active_rate,
            "cattle": cattle,
            "breeds": breeds,
            "filters": {
                "q": clean_q,
                "breed": clean_breed,
                "min_weight": min_weight or "",
                "max_weight": max_weight or "",
                "min_price": min_price or "",
                "max_price": max_price or "",
                "sort": sort,
            },
            "orders_count": orders_count,
            "toast": toast,
            "error": error,
        },
    )


@router.post("/orders/reserve")
def customer_reserve(
    request: Request,
    tag_numbers: List[str] = Form(...),
):
    user, err = _require_customer(request)
    if err:
        return err

    clean_tags = list(dict.fromkeys(t.strip().upper() for t in tag_numbers if t and t.strip()))
    if not clean_tags:
        return _redirect("/catalog", error="Please select at least one cow")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            placeholders = ",".join(["%s"] * len(clean_tags))
            cur.execute(
                f"""
                SELECT c.tag_number, c.selling_price, pr.price_per_kg
                FROM Cattle c
                INNER JOIN PricingRate pr ON pr.rate_id = c.rate_id
                WHERE c.tag_number IN ({placeholders})
                  AND NOT EXISTS (
                      SELECT *
                      FROM Order_Contains oc
                      INNER JOIN CustomerOrder co ON co.order_id = oc.order_id
                      WHERE oc.tag_number = c.tag_number
                        AND co.order_status IN ('Pending', 'Reserved', 'Confirmed')
                  )
                """,
                tuple(clean_tags),
            )
            available_rows = cur.fetchall()
            if len(available_rows) != len(clean_tags):
                conn.rollback()
                return _redirect(
                    "/catalog",
                    error="One or more selected cattle are no longer available.",
                )

            # Verify every selected cow is currently Healthy
            cur.execute(
                f"""
                SELECT tag_number, status
                FROM HealthRecord
                WHERE tag_number IN ({placeholders})
                ORDER BY record_date ASC, health_id ASC
                """,
                tuple(clean_tags),
            )
            latest_health = {}
            for h in cur.fetchall():
                latest_health[h["tag_number"]] = h["status"]
            for tag in clean_tags:
                if latest_health.get(tag, "Healthy") != "Healthy":
                    conn.rollback()
                    return _redirect("/catalog", error=f"{tag} is currently under veterinary care and cannot be reserved.")

            total_amount = 0.0
            for row in available_rows:
                if row["selling_price"] is not None:
                    total_amount += float(row["selling_price"])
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
                    total_amount += float(w_row["weight"] if w_row else 0) * float(row["price_per_kg"] or 0)

            cur.execute(
                """
                INSERT INTO CustomerOrder (order_date, order_status, customer_id)
                VALUES (CURDATE(), 'Reserved', %s)
                """,
                (user["user_id"],),
            )
            order_id = cur.lastrowid

            for tag in clean_tags:
                cur.execute(
                    """
                    INSERT INTO Order_Contains (order_id, tag_number)
                    VALUES (%s, %s)
                    """,
                    (order_id, tag),
                )

            cur.execute(
                """
                INSERT INTO Payment (amount, payment_method, payment_date, payment_status, order_id)
                VALUES (%s, 'bKash', CURDATE(), 'Pending', %s)
                """,
                (round(total_amount, 2), order_id),
            )
        conn.commit()
    except pymysql.err.IntegrityError:
        conn.rollback()
        return _redirect("/catalog", error="Could not place reservation")
    except Exception:
        conn.rollback()
        return _redirect("/catalog", error="Reservation failed. Please try again.")
    finally:
        conn.close()

    return _redirect("/orders", toast=f"Order #{order_id} reserved ({', '.join(clean_tags)})")


@router.get("/orders")
def customer_orders(request: Request, toast: str = "", error: str = ""):
    user, err = _require_customer(request)
    if err:
        return err

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            active_rate = get_active_rate(cur)
            cur.execute(
                """
                SELECT order_id, order_date, order_status
                FROM CustomerOrder
                WHERE customer_id = %s
                ORDER BY order_id DESC
                """,
                (user["user_id"],),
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
        name="customer/my_orders.html",
        context={
            "page_title": "My Orders",
            "active_nav": "customer-orders",
            "user": user,
            "active_rate": active_rate,
            "orders": orders,
            "orders_count": len(orders),
            "toast": toast,
            "error": error,
        },
    )
