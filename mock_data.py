from datetime import date, datetime
from typing import Dict, List, Optional, Tuple

DEMO_USERS = {
    "Admin": {
        "user_id": 1, "name": "Kaif Ahmed", "initials": "KA",
        "email": "admin@farm.com", "phone": "01711-000001", "role": "Admin",
    },
    "Worker": {
        "user_id": 2, "name": "Fahim Hasan", "initials": "FH",
        "email": "worker@farm.com", "phone": "01711-000002", "role": "Worker",
    },
    "Customer": {
        "user_id": 3, "name": "Rahim Uddin", "initials": "RU",
        "email": "customer@farm.com", "phone": "01711-000003", "role": "Customer",
    },
}

PRICING_RATES: List[Dict] = [
    {"rate_id": 3, "price_per_kg": 520.0, "effective_date": "2026-12-01"},
    {"rate_id": 2, "price_per_kg": 500.0, "effective_date": "2026-10-15"},
    {"rate_id": 1, "price_per_kg": 480.0, "effective_date": "2026-08-01"},
]

SHEDS: List[Dict] = [
    {"shed_id": 1, "shed_name": "Shed 01 · North Barn", "capacity": 12, "location": "North Block", "worker_name": "Fahim Hasan", "worker_initials": "FH", "bar_color": "#0071E3"},
    {"shed_id": 2, "shed_name": "Shed 02 · Premium", "capacity": 10, "location": "East Block", "worker_name": "Riaz Uddin", "worker_initials": "RU", "bar_color": "#34C759"},
    {"shed_id": 3, "shed_name": "Shed 03 · West Care", "capacity": 8, "location": "West Block", "worker_name": "Karim Mia", "worker_initials": "KM", "bar_color": "#FF9F0A"},
]

FEED_TYPES: List[Dict] = [
    {"feed_id": 1, "feed_name": "Napier Grass", "stock_qty": 1200.0, "max_capacity": 1500.0, "unit": "kg", "updated": "2026-12-05"},
    {"feed_id": 2, "feed_name": "Wheat Bran Mix", "stock_qty": 540.0, "max_capacity": 1000.0, "unit": "kg", "updated": "2026-12-04"},
    {"feed_id": 3, "feed_name": "Corn Silage", "stock_qty": 820.0, "max_capacity": 1200.0, "unit": "kg", "updated": "2026-12-03"},
    {"feed_id": 4, "feed_name": "Mustard Oil Cake", "stock_qty": 115.0, "max_capacity": 600.0, "unit": "kg", "updated": "2026-12-01"},
]

WORKERS: List[Dict] = [
    {"user_id": 2, "name": "Fahim Hasan", "initials": "FH", "email": "worker@farm.com", "phone": "01711-000002", "shed_ids": [1, 2]},
    {"user_id": 4, "name": "Riaz Uddin", "initials": "RU", "email": "riaz@farm.com", "phone": "01711-000004", "shed_ids": [2]},
    {"user_id": 5, "name": "Karim Mia", "initials": "KM", "email": "karim@farm.com", "phone": "01711-000005", "shed_ids": [3]},
]

CUSTOMERS: List[Dict] = [
    {"user_id": 3, "name": "Rahim Uddin", "initials": "RU", "email": "customer@farm.com", "phone": "01711-000003", "orders": 2, "spend": 290000.0, "status": "Active"},
    {"user_id": 6, "name": "Tariqul Islam", "initials": "TI", "email": "tariq@mail.com", "phone": "01712-448811", "orders": 1, "spend": 255000.0, "status": "Active"},
    {"user_id": 7, "name": "Nusrat Jahan", "initials": "NJ", "email": "nusrat@mail.com", "phone": "01819-221190", "orders": 1, "spend": 270400.0, "status": "Active"},
    {"user_id": 8, "name": "Sajjad Hossain", "initials": "SH", "email": "sajjad@mail.com", "phone": "01911-334455", "orders": 1, "spend": 205000.0, "status": "Active"},
]

CATTLE_INVENTORY: List[Dict] = [
    {
        "cattle_id": 1, "tag_number": "T-004", "breed": "Sahiwal", "gender": "Bull",
        "date_of_birth": "2024-06-10", "age_label": "2y 6m",
        "initial_weight": 504.0, "live_weight": 520.0, "selling_price": 270400.0,
        "health_status": "Healthy", "availability_status": "Available",
        "shed_id": 1, "seller_name": "Sirajganj Haat", "purchase_price": 195000.0, "purchase_date": "2026-01-18",
        "weights": [{"date": "2026-09-01", "val": 504}, {"date": "2026-10-01", "val": 511}, {"date": "2026-11-01", "val": 516}, {"date": "2026-12-01", "val": 520}],
        "health_logs": [{"no": 1, "type": "Vaccination", "desc": "FMD & Anthrax seasonal booster", "date": "2026-10-12", "next": "2027-01-12"}],
    },
    {
        "cattle_id": 2, "tag_number": "R-012", "breed": "Brahman", "gender": "Bull",
        "date_of_birth": "2024-08-02", "age_label": "2y 4m",
        "initial_weight": 473.0, "live_weight": 485.0, "selling_price": 255000.0,
        "health_status": "Healthy", "availability_status": "Available",
        "shed_id": 2, "seller_name": "Pabna Agro", "purchase_price": 182000.0, "purchase_date": "2026-02-04",
        "weights": [{"date": "2026-09-01", "val": 473}, {"date": "2026-10-01", "val": 478}, {"date": "2026-11-01", "val": 482}, {"date": "2026-12-01", "val": 485}],
        "health_logs": [{"no": 1, "type": "Vet Checkup", "desc": "Routine pre-season physical cleared", "date": "2026-11-22", "next": "2027-02-22"}],
    },
    {
        "cattle_id": 3, "tag_number": "M-009", "breed": "Friesian Cross", "gender": "Bull",
        "date_of_birth": "2024-03-15", "age_label": "2y 9m",
        "initial_weight": 541.0, "live_weight": 560.0, "selling_price": 291200.0,
        "health_status": "Needs Checkup", "availability_status": "Available",
        "shed_id": 2, "seller_name": "Kushtia Trader", "purchase_price": 210000.0, "purchase_date": "2026-02-20",
        "weights": [{"date": "2026-09-01", "val": 541}, {"date": "2026-10-01", "val": 548}, {"date": "2026-11-01", "val": 555}, {"date": "2026-12-01", "val": 560}],
        "health_logs": [{"no": 1, "type": "Treatment", "desc": "Mild hoof tenderness — follow-up scheduled", "date": "2026-12-02", "next": "2026-12-09"}],
    },
    {
        "cattle_id": 4, "tag_number": "D-015", "breed": "Deshi Golden", "gender": "Bull",
        "date_of_birth": "2024-11-01", "age_label": "2y 1m",
        "initial_weight": 381.0, "live_weight": 390.0, "selling_price": 205000.0,
        "health_status": "Healthy", "availability_status": "Sold",
        "shed_id": 1, "seller_name": "Bogura Farm", "purchase_price": 148000.0, "purchase_date": "2026-01-25",
        "weights": [{"date": "2026-09-01", "val": 381}, {"date": "2026-10-01", "val": 384}, {"date": "2026-11-01", "val": 388}, {"date": "2026-12-01", "val": 390}],
        "health_logs": [{"no": 1, "type": "Vaccination", "desc": "Cleared for delivery", "date": "2026-11-10", "next": "—"}],
    },
    {
        "cattle_id": 5, "tag_number": "B-021", "breed": "Black Angus", "gender": "Bull",
        "date_of_birth": "2024-02-14", "age_label": "2y 10m",
        "initial_weight": 518.0, "live_weight": 540.0, "selling_price": 290000.0,
        "health_status": "Healthy", "availability_status": "Sold",
        "shed_id": 2, "seller_name": "Rajshahi Livestock", "purchase_price": 209000.0, "purchase_date": "2026-01-12",
        "weights": [{"date": "2026-09-01", "val": 518}, {"date": "2026-10-01", "val": 526}, {"date": "2026-11-01", "val": 534}, {"date": "2026-12-01", "val": 540}],
        "health_logs": [{"no": 1, "type": "Vet Checkup", "desc": "Excellent coat and weight gain", "date": "2026-11-18", "next": "—"}],
    },
    {
        "cattle_id": 6, "tag_number": "S-018", "breed": "Sahiwal", "gender": "Bull",
        "date_of_birth": "2024-09-05", "age_label": "2y 3m",
        "initial_weight": 432.0, "live_weight": 446.0, "selling_price": 231920.0,
        "health_status": "Healthy", "availability_status": "Available",
        "shed_id": 1, "seller_name": "Tangail Farm", "purchase_price": 164000.0, "purchase_date": "2026-03-02",
        "weights": [{"date": "2026-09-01", "val": 432}, {"date": "2026-10-01", "val": 437}, {"date": "2026-11-01", "val": 442}, {"date": "2026-12-01", "val": 446}],
        "health_logs": [{"no": 1, "type": "Vaccination", "desc": "BQ & HS vaccine administered", "date": "2026-10-28", "next": "2027-01-28"}],
    },
    {
        "cattle_id": 7, "tag_number": "G-024", "breed": "Deshi Golden", "gender": "Bull",
        "date_of_birth": "2024-10-12", "age_label": "2y 2m",
        "initial_weight": 378.0, "live_weight": 396.0, "selling_price": 205920.0,
        "health_status": "Healthy", "availability_status": "Available",
        "shed_id": 1, "seller_name": "Natore Farm", "purchase_price": 152000.0, "purchase_date": "2026-02-14",
        "weights": [{"date": "2026-10-01", "val": 384}, {"date": "2026-11-01", "val": 391}, {"date": "2026-12-01", "val": 396}],
        "health_logs": [{"no": 1, "type": "Vaccination", "desc": "Routine FMD booster cleared", "date": "2026-11-05", "next": "2027-02-05"}],
    },
    {
        "cattle_id": 8, "tag_number": "A-031", "breed": "Black Angus", "gender": "Bull",
        "date_of_birth": "2024-04-10", "age_label": "2y 8m",
        "initial_weight": 515.0, "live_weight": 538.0, "selling_price": 285000.0,
        "health_status": "Healthy", "availability_status": "Available",
        "shed_id": 2, "seller_name": "Rajshahi Livestock", "purchase_price": 212000.0, "purchase_date": "2026-02-28",
        "weights": [{"date": "2026-10-01", "val": 524}, {"date": "2026-11-01", "val": 531}, {"date": "2026-12-01", "val": 538}],
        "health_logs": [{"no": 1, "type": "Vet Checkup", "desc": "Prime health, ready for sale", "date": "2026-11-26", "next": "2027-02-26"}],
    },
]

DAILY_LOGS: List[Dict] = [
    {"id": 3, "worker_id": 2, "cattle_id": 1, "tag_number": "T-004", "breed": "Sahiwal", "feed_name": "Napier Grass", "quantity": 14.0, "live_weight": 520.0, "date": "2026-12-06", "time": "08:15 AM"},
    {"id": 2, "worker_id": 2, "cattle_id": 2, "tag_number": "R-012", "breed": "Brahman", "feed_name": "Wheat Bran Mix", "quantity": 10.5, "live_weight": 485.0, "date": "2026-12-06", "time": "08:40 AM"},
    {"id": 1, "worker_id": 2, "cattle_id": 3, "tag_number": "M-009", "breed": "Friesian Cross", "feed_name": "Corn Silage", "quantity": 15.0, "live_weight": 560.0, "date": "2026-12-06", "time": "09:05 AM"},
]

ORDERS: List[Dict] = [
    {"order_id": 104, "order_date": "2026-12-05", "customer_id": 3, "customer_name": "Rahim Uddin", "customer_phone": "01711-000003", "cattle_id": 4, "tag_number": "D-015", "breed": "Deshi Golden", "live_weight": 390.0, "agreed_price": 205000.0, "purchase_price": 148000.0, "payment_id": 204, "payment_method": "bKash", "payment_date": "2026-12-05", "payment_status": "Pending", "order_status": "Pending"},
    {"order_id": 103, "order_date": "2026-12-04", "customer_id": 7, "customer_name": "Nusrat Jahan", "customer_phone": "01819-221190", "cattle_id": 1, "tag_number": "T-004", "breed": "Sahiwal", "live_weight": 520.0, "agreed_price": 270400.0, "purchase_price": 195000.0, "payment_id": 203, "payment_method": "Bank Transfer", "payment_date": "2026-12-04", "payment_status": "Pending", "order_status": "Pending"},
    {"order_id": 102, "order_date": "2026-11-29", "customer_id": 3, "customer_name": "Rahim Uddin", "customer_phone": "01711-000003", "cattle_id": 5, "tag_number": "B-021", "breed": "Black Angus", "live_weight": 540.0, "agreed_price": 290000.0, "purchase_price": 209000.0, "payment_id": 202, "payment_method": "Bank Transfer", "payment_date": "2026-11-29", "payment_status": "Verified", "order_status": "Confirmed"},
    {"order_id": 101, "order_date": "2026-11-24", "customer_id": 8, "customer_name": "Sajjad Hossain", "customer_phone": "01911-334455", "cattle_id": 4, "tag_number": "D-015", "breed": "Deshi Golden", "live_weight": 390.0, "agreed_price": 205000.0, "purchase_price": 148000.0, "payment_id": 201, "payment_method": "Nagad", "payment_date": "2026-11-24", "payment_status": "Verified", "order_status": "Confirmed"},
    {"order_id": 100, "order_date": "2026-11-18", "customer_id": 3, "customer_name": "Rahim Uddin", "customer_phone": "01711-000003", "cattle_id": 6, "tag_number": "S-018", "breed": "Sahiwal", "live_weight": 446.0, "agreed_price": 231920.0, "purchase_price": 164000.0, "payment_id": 200, "payment_method": "bKash", "payment_date": "2026-11-18", "payment_status": "Rejected", "order_status": "Cancelled"},
]

PENDING_ACTIONS: List[Dict] = [
    {"id": "pa_1", "label": "Verify 2 pending customer payments", "sub": "Orders & Payments", "done": False},
    {"id": "pa_2", "label": "Vet follow-up required for M-009", "sub": "Shed 02 · Premium", "done": False},
    {"id": "pa_3", "label": "Morning feed logged for Shed 01", "sub": "Fahim Hasan · 08:15 AM", "done": True},
]


def get_active_rate() -> Dict:
    return PRICING_RATES[0]


def _shed_map() -> Dict[int, Dict]:
    return {s["shed_id"]: s for s in SHEDS}


def get_cattle_inventory(shed_id: Optional[int] = None, status: str = "", shed_ids: Optional[List[int]] = None) -> List[Dict]:
    smap = _shed_map()
    rate = get_active_rate()["price_per_kg"]
    enriched = []
    for c in CATTLE_INVENTORY:
        if shed_id is not None and c["shed_id"] != shed_id:
            continue
        if shed_ids is not None and c["shed_id"] not in shed_ids:
            continue
        if status and status != "all":
            if status == "Needs Checkup" and c["health_status"] != "Needs Checkup":
                continue
            elif status != "Needs Checkup" and c["availability_status"] != status:
                continue
        gain = int(round(c["live_weight"] - c["initial_weight"]))
        item = dict(c)
        item["shed_name"] = smap.get(c["shed_id"], {}).get("shed_name", "Unassigned")
        item["estimated_price"] = round(c["live_weight"] * rate, 2)
        item["weight_gain"] = f"+{gain} kg" if gain >= 0 else f"{gain} kg"
        enriched.append(item)
    return enriched


def get_shed_summaries(only_ids: Optional[List[int]] = None) -> List[Dict]:
    res = []
    for s in SHEDS:
        if only_ids is not None and s["shed_id"] not in only_ids:
            continue
        occ = sum(1 for c in CATTLE_INVENTORY if c["shed_id"] == s["shed_id"] and c["availability_status"] != "Sold")
        total_in_shed = sum(1 for c in CATTLE_INVENTORY if c["shed_id"] == s["shed_id"])
        pct = min(100, int(round((occ / max(1, s["capacity"])) * 100)))
        res.append({**s, "occupied": occ, "total_records": total_in_shed, "occupancy_pct": pct})
    return res


def get_worker_shed_ids(worker_id: int) -> List[int]:
    for w in WORKERS:
        if w["user_id"] == worker_id:
            return w["shed_ids"]
    return [1, 2]


def get_worker_health_records(worker_id: int) -> List[Dict]:
    shed_ids = get_worker_shed_ids(worker_id)
    records = []
    for c in CATTLE_INVENTORY:
        if c["shed_id"] not in shed_ids:
            continue
        for h in c.get("health_logs", []):
            records.append({
                "cattle_id": c["cattle_id"],
                "tag_number": c["tag_number"],
                "breed": c["breed"],
                "health_status": c["health_status"],
                "record_no": h["no"],
                "record_type": h["type"],
                "description": h["desc"],
                "record_date": h["date"],
                "next_checkup": h["next"],
            })
    records.sort(key=lambda r: (r["record_date"], r["record_no"]), reverse=True)
    return records


def record_worker_daily_log(worker_id: int, cattle_id: int, feed_id: int, quantity: float, live_weight: float) -> Tuple[bool, str]:
    cattle = next((c for c in CATTLE_INVENTORY if c["cattle_id"] == cattle_id), None)
    feed = next((f for f in FEED_TYPES if f["feed_id"] == feed_id), None)
    if not cattle or not feed:
        return False, "Invalid cattle or feed selection"
    if quantity <= 0 or quantity > feed["stock_qty"]:
        return False, f"Insufficient stock — only {feed['stock_qty']:g} {feed['unit']} left"

    feed["stock_qty"] = round(feed["stock_qty"] - quantity, 2)
    feed["updated"] = str(date.today())
    cattle["live_weight"] = live_weight
    cattle["weights"].append({"date": str(date.today()), "val": live_weight})

    DAILY_LOGS.insert(0, {
        "id": max((d["id"] for d in DAILY_LOGS), default=0) + 1,
        "worker_id": worker_id,
        "cattle_id": cattle_id,
        "tag_number": cattle["tag_number"],
        "breed": cattle["breed"],
        "feed_name": feed["feed_name"],
        "quantity": quantity,
        "live_weight": live_weight,
        "date": str(date.today()),
        "time": datetime.now().strftime("%I:%M %p"),
    })
    return True, f"Logged {quantity:g} {feed['unit']} {feed['feed_name']} & {live_weight:g} kg for {cattle['tag_number']}"


def record_worker_health(cattle_id: int, record_type: str, health_status: str, description: str, next_checkup: str = "") -> Optional[Dict]:
    cattle = next((c for c in CATTLE_INVENTORY if c["cattle_id"] == cattle_id), None)
    if not cattle:
        return None
    next_no = max((h["no"] for h in cattle["health_logs"]), default=0) + 1
    entry = {
        "no": next_no,
        "type": record_type,
        "desc": description.strip(),
        "date": str(date.today()),
        "next": next_checkup.strip() or "—",
    }
    cattle["health_logs"].insert(0, entry)
    cattle["health_status"] = health_status
    return {"tag_number": cattle["tag_number"], "record_no": next_no}


def get_customer_catalog(breed: str = "", min_weight: Optional[float] = None, max_weight: Optional[float] = None, max_price: Optional[float] = None, sort: str = "weight_desc") -> List[Dict]:
    items = get_cattle_inventory(status="Available")
    if breed:
        items = [c for c in items if c["breed"].lower() == breed.lower()]
    if min_weight is not None:
        items = [c for c in items if c["live_weight"] >= min_weight]
    if max_weight is not None:
        items = [c for c in items if c["live_weight"] <= max_weight]
    if max_price is not None:
        items = [c for c in items if c["selling_price"] <= max_price]

    if sort == "price_asc":
        items.sort(key=lambda c: c["selling_price"])
    elif sort == "price_desc":
        items.sort(key=lambda c: c["selling_price"], reverse=True)
    else:
        items.sort(key=lambda c: c["live_weight"], reverse=True)
    return items


def reserve_cattle_for_customer(customer: Dict, cattle_id: int, payment_method: str) -> Tuple[bool, str]:
    c = next((x for x in CATTLE_INVENTORY if x["cattle_id"] == cattle_id), None)
    if not c or c["availability_status"] != "Available":
        return False, "This animal is no longer available"
    c["availability_status"] = "Reserved"
    next_oid = max((o["order_id"] for o in ORDERS), default=100) + 1
    next_pid = max((o["payment_id"] for o in ORDERS), default=200) + 1
    ORDERS.insert(0, {
        "order_id": next_oid,
        "order_date": str(date.today()),
        "customer_id": customer["user_id"],
        "customer_name": customer["name"],
        "customer_phone": customer["phone"],
        "cattle_id": c["cattle_id"],
        "tag_number": c["tag_number"],
        "breed": c["breed"],
        "live_weight": c["live_weight"],
        "agreed_price": c["selling_price"],
        "purchase_price": c["purchase_price"],
        "payment_id": next_pid,
        "payment_method": payment_method,
        "payment_date": str(date.today()),
        "payment_status": "Pending",
        "order_status": "Pending",
    })
    return True, f"Reserved {c['breed']} ({c['tag_number']}) — awaiting payment verification"


def get_customer_orders(customer_id: int) -> List[Dict]:
    return [o for o in ORDERS if o["customer_id"] == customer_id]


def get_pnl_metrics() -> Dict:
    pending_cnt = sum(1 for o in ORDERS if o["order_status"] == "Pending")
    confirmed = [o for o in ORDERS if o["order_status"] == "Confirmed"]
    revenue = sum(o["agreed_price"] for o in confirmed)
    cost = sum(o["purchase_price"] for o in confirmed)
    return {"pending_count": pending_cnt, "confirmed_count": len(confirmed), "revenue": revenue, "cost": cost, "net_profit": revenue - cost}


def get_overview_metrics() -> Dict:
    avail = sum(1 for c in CATTLE_INVENTORY if c["availability_status"] == "Available")
    active = sum(1 for c in CATTLE_INVENTORY if c["availability_status"] != "Sold")
    pnl = get_pnl_metrics()
    sheds = get_shed_summaries()
    return {
        "available_count": avail, "active_count": active,
        "confirmed_revenue": pnl["revenue"], "net_profit": pnl["net_profit"],
        "total_occupied": sum(s["occupied"] for s in sheds),
        "total_capacity": sum(s["capacity"] for s in sheds),
        "price_per_kg": get_active_rate()["price_per_kg"],
    }


def get_orders(status: str = "all") -> List[Dict]:
    return [o for o in ORDERS if o["order_status"] == status] if (status and status != "all") else ORDERS


def resolve_order(order_id: int, action: str) -> Optional[Dict]:
    for o in ORDERS:
        if o["order_id"] == order_id:
            if action == "confirm":
                o["payment_status"], o["order_status"] = "Verified", "Confirmed"
                for c in CATTLE_INVENTORY:
                    if c["cattle_id"] == o["cattle_id"]:
                        c["availability_status"] = "Sold"
            else:
                o["payment_status"], o["order_status"] = "Rejected", "Cancelled"
                for c in CATTLE_INVENTORY:
                    if c["cattle_id"] == o["cattle_id"]:
                        c["availability_status"] = "Available"
            return o
    return None


def get_feeds() -> List[Dict]:
    out = []
    for f in FEED_TYPES:
        pct = min(100, int(round((f["stock_qty"] / max(1.0, f["max_capacity"])) * 100)))
        out.append({**f, "pct": pct, "is_low": pct < 25})
    return out


def add_feed_type(feed_name: str, stock_qty: float, unit: str) -> Dict:
    next_id = max((f["feed_id"] for f in FEED_TYPES), default=0) + 1
    rec = {"feed_id": next_id, "feed_name": feed_name.strip(), "stock_qty": stock_qty, "max_capacity": max(500.0, stock_qty * 2), "unit": unit.strip(), "updated": str(date.today())}
    FEED_TYPES.append(rec)
    return rec


def restock_feed(feed_id: int, add_qty: float) -> Optional[Dict]:
    for f in FEED_TYPES:
        if f["feed_id"] == feed_id:
            f["stock_qty"] = round(f["stock_qty"] + add_qty, 2)
            f["updated"] = str(date.today())
            return f
    return None


def update_pricing_rate(price_per_kg: float) -> Dict:
    next_id = max((r["rate_id"] for r in PRICING_RATES), default=0) + 1
    rec = {"rate_id": next_id, "price_per_kg": price_per_kg, "effective_date": str(date.today())}
    PRICING_RATES.insert(0, rec)
    return rec


def get_workers_with_sheds() -> List[Dict]:
    smap = _shed_map()
    return [{**w, "shed_names": [smap[sid]["shed_name"] for sid in w["shed_ids"] if sid in smap]} for w in WORKERS]


def add_worker_account(name: str, email: str, phone: str, shed_ids: List[int]) -> Dict:
    next_id = max([w["user_id"] for w in WORKERS] + [c["user_id"] for c in CUSTOMERS], default=10) + 1
    initials = "".join(p[0] for p in name.split()[:2]).upper() or "WK"
    rec = {"user_id": next_id, "name": name.strip(), "initials": initials, "email": email.strip().lower(), "phone": phone.strip(), "shed_ids": shed_ids}
    WORKERS.append(rec)
    return rec


def update_worker_sheds(worker_id: int, shed_ids: List[int]) -> Optional[Dict]:
    for w in WORKERS:
        if w["user_id"] == worker_id:
            w["shed_ids"] = shed_ids
            return w
    return None


def register_customer_account(name: str, email: str, phone: str) -> Dict:
    next_id = max([w["user_id"] for w in WORKERS] + [c["user_id"] for c in CUSTOMERS], default=10) + 1
    initials = "".join(p[0] for p in name.split()[:2]).upper() or "CU"
    rec = {"user_id": next_id, "name": name.strip(), "initials": initials, "email": email.strip().lower(), "phone": phone.strip(), "orders": 0, "spend": 0.0, "status": "Active"}
    CUSTOMERS.insert(0, rec)
    return rec


def update_customer_account(customer_id: int, name: str, phone: str, status: str) -> Optional[Dict]:
    for c in CUSTOMERS:
        if c["user_id"] == customer_id:
            c["name"], c["phone"], c["status"] = name.strip(), phone.strip(), status
            return c
    return None


def add_cattle_record(tag_number: str, breed: str, gender: str, date_of_birth: str, initial_weight: float, shed_id: int, seller_name: str, purchase_price: float, selling_price: Optional[float] = None) -> Dict:
    next_id = max((c["cattle_id"] for c in CATTLE_INVENTORY), default=0) + 1
    est = round(initial_weight * get_active_rate()["price_per_kg"], 2)
    today_s = str(date.today())
    rec = {
        "cattle_id": next_id, "tag_number": tag_number.strip().upper(), "breed": breed.strip(), "gender": gender,
        "date_of_birth": date_of_birth, "age_label": "2y 6m", "initial_weight": initial_weight, "live_weight": initial_weight,
        "selling_price": selling_price if selling_price else est, "health_status": "Healthy", "availability_status": "Available",
        "shed_id": shed_id, "seller_name": seller_name.strip(), "purchase_price": purchase_price, "purchase_date": today_s,
        "weights": [{"date": today_s, "val": initial_weight}],
        "health_logs": [{"no": 1, "type": "Intake Check", "desc": "Initial farm admission exam passed", "date": today_s, "next": "—"}],
    }
    CATTLE_INVENTORY.insert(0, rec)
    return rec


def update_cattle_record(cattle_id: int, tag_number: str, breed: str, shed_id: int, availability_status: str, health_status: str, selling_price: float) -> Optional[Dict]:
    for c in CATTLE_INVENTORY:
        if c["cattle_id"] == cattle_id:
            c["tag_number"], c["breed"], c["shed_id"] = tag_number.strip().upper(), breed.strip(), shed_id
            c["availability_status"], c["health_status"], c["selling_price"] = availability_status, health_status, selling_price
            return c
    return None


def delete_cattle_record(cattle_id: int) -> bool:
    for idx, c in enumerate(CATTLE_INVENTORY):
        if c["cattle_id"] == cattle_id:
            CATTLE_INVENTORY.pop(idx)
            return True
    return False


def log_cattle_weight(cattle_id: int, live_weight: float) -> Optional[Dict]:
    for c in CATTLE_INVENTORY:
        if c["cattle_id"] == cattle_id:
            c["live_weight"] = live_weight
            c["weights"].append({"date": str(date.today()), "val": live_weight})
            return c
    return None


def add_shed_record(shed_name: str, capacity: int, location: str, worker_name: str) -> Dict:
    next_id = max((s["shed_id"] for s in SHEDS), default=0) + 1
    initials = "".join(w[0] for w in worker_name.split()[:2]).upper() or "WK"
    colors = ["#0071E3", "#34C759", "#FF9F0A", "#AF52DE", "#5AC8FA"]
    rec = {"shed_id": next_id, "shed_name": shed_name.strip(), "capacity": capacity, "location": location.strip(), "worker_name": worker_name.strip(), "worker_initials": initials, "bar_color": colors[len(SHEDS) % len(colors)]}
    SHEDS.append(rec)
    return rec


def get_pending_actions() -> List[Dict]:
    return PENDING_ACTIONS
