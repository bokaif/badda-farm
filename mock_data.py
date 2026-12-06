from datetime import date
from typing import Dict, List, Optional

DEMO_USERS = {
    "Admin": {
        "user_id": 1,
        "name": "Kaif Ahmed",
        "initials": "KA",
        "email": "admin@farm.com",
        "phone": "01711-000001",
        "role": "Admin",
    },
    "Worker": {
        "user_id": 2,
        "name": "Fahim Hasan",
        "initials": "FH",
        "email": "worker@farm.com",
        "phone": "01711-000002",
        "role": "Worker",
    },
    "Customer": {
        "user_id": 3,
        "name": "Rahim Uddin",
        "initials": "RU",
        "email": "customer@farm.com",
        "phone": "01711-000003",
        "role": "Customer",
    },
}

PRICING_RATE = {"rate_id": 1, "price_per_kg": 520.0, "effective_date": str(date.today())}

SHEDS: List[Dict] = [
    {"shed_id": 1, "shed_name": "Shed 01 · North Barn", "capacity": 12, "location": "North Block", "worker_name": "Fahim Hasan", "worker_initials": "FH", "bar_color": "#0071E3"},
    {"shed_id": 2, "shed_name": "Shed 02 · Premium", "capacity": 10, "location": "East Block", "worker_name": "Riaz Uddin", "worker_initials": "RU", "bar_color": "#34C759"},
    {"shed_id": 3, "shed_name": "Shed 03 · West Care", "capacity": 8, "location": "West Block", "worker_name": "Karim Mia", "worker_initials": "KM", "bar_color": "#FF9F0A"},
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
        "health_status": "Healthy", "availability_status": "Reserved",
        "shed_id": 2, "seller_name": "Pabna Agro", "purchase_price": 182000.0, "purchase_date": "2026-02-04",
        "weights": [{"date": "2026-09-01", "val": 473}, {"date": "2026-10-01", "val": 478}, {"date": "2026-11-01", "val": 482}, {"date": "2026-12-01", "val": 485}],
        "health_logs": [{"no": 1, "type": "Vet Checkup", "desc": "Routine pre-reservation exam cleared", "date": "2026-11-22", "next": "2027-02-22"}],
    },
    {
        "cattle_id": 3, "tag_number": "M-009", "breed": "Friesian Cross", "gender": "Bull",
        "date_of_birth": "2024-03-15", "age_label": "2y 9m",
        "initial_weight": 541.0, "live_weight": 560.0, "selling_price": 291200.0,
        "health_status": "Needs Checkup", "availability_status": "Available",
        "shed_id": 3, "seller_name": "Kushtia Trader", "purchase_price": 210000.0, "purchase_date": "2026-02-20",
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
]

PENDING_ACTIONS: List[Dict] = [
    {"id": "pa_1", "label": "Verify 2 pending customer payments", "sub": "Orders & Payments", "done": False},
    {"id": "pa_2", "label": "Vet follow-up required for M-009", "sub": "Shed 03 · West Care", "done": False},
    {"id": "pa_3", "label": "Morning feed logged for Shed 01", "sub": "Fahim Hasan · 08:15 AM", "done": True},
]


def _shed_map() -> Dict[int, Dict]:
    return {s["shed_id"]: s for s in SHEDS}


def get_cattle_inventory(shed_id: Optional[int] = None, status: str = "") -> List[Dict]:
    smap = _shed_map()
    rate = PRICING_RATE["price_per_kg"]
    enriched = []
    for c in CATTLE_INVENTORY:
        if shed_id is not None and c["shed_id"] != shed_id:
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


def get_shed_summaries() -> List[Dict]:
    res = []
    for s in SHEDS:
        occ = sum(1 for c in CATTLE_INVENTORY if c["shed_id"] == s["shed_id"] and c["availability_status"] != "Sold")
        total_in_shed = sum(1 for c in CATTLE_INVENTORY if c["shed_id"] == s["shed_id"])
        pct = min(100, int(round((occ / max(1, s["capacity"])) * 100)))
        res.append({**s, "occupied": occ, "total_records": total_in_shed, "occupancy_pct": pct})
    return res


def get_overview_metrics() -> Dict:
    avail = sum(1 for c in CATTLE_INVENTORY if c["availability_status"] == "Available")
    active = sum(1 for c in CATTLE_INVENTORY if c["availability_status"] != "Sold")
    sold = [c for c in CATTLE_INVENTORY if c["availability_status"] == "Sold"]
    revenue = sum(c["selling_price"] for c in sold)
    profit = sum(c["selling_price"] - c["purchase_price"] for c in sold)
    sheds = get_shed_summaries()
    total_occ = sum(s["occupied"] for s in sheds)
    total_cap = sum(s["capacity"] for s in sheds)
    return {
        "available_count": avail,
        "active_count": active,
        "confirmed_revenue": revenue,
        "net_profit": profit,
        "total_occupied": total_occ,
        "total_capacity": total_cap,
        "price_per_kg": PRICING_RATE["price_per_kg"],
    }


def add_cattle_record(
    tag_number: str, breed: str, gender: str, date_of_birth: str,
    initial_weight: float, shed_id: int, seller_name: str,
    purchase_price: float, selling_price: Optional[float] = None,
) -> Dict:
    next_id = max((c["cattle_id"] for c in CATTLE_INVENTORY), default=0) + 1
    est = round(initial_weight * PRICING_RATE["price_per_kg"], 2)
    today_s = str(date.today())
    rec = {
        "cattle_id": next_id,
        "tag_number": tag_number.strip().upper(),
        "breed": breed.strip(),
        "gender": gender,
        "date_of_birth": date_of_birth,
        "age_label": "2y 6m",
        "initial_weight": initial_weight,
        "live_weight": initial_weight,
        "selling_price": selling_price if selling_price else est,
        "health_status": "Healthy",
        "availability_status": "Available",
        "shed_id": shed_id,
        "seller_name": seller_name.strip(),
        "purchase_price": purchase_price,
        "purchase_date": today_s,
        "weights": [{"date": today_s, "val": initial_weight}],
        "health_logs": [{"no": 1, "type": "Intake Check", "desc": "Initial farm admission exam passed", "date": today_s, "next": "—"}],
    }
    CATTLE_INVENTORY.insert(0, rec)
    return rec


def update_cattle_record(
    cattle_id: int, tag_number: str, breed: str, shed_id: int,
    availability_status: str, health_status: str, selling_price: float,
) -> Optional[Dict]:
    for c in CATTLE_INVENTORY:
        if c["cattle_id"] == cattle_id:
            c["tag_number"] = tag_number.strip().upper()
            c["breed"] = breed.strip()
            c["shed_id"] = shed_id
            c["availability_status"] = availability_status
            c["health_status"] = health_status
            c["selling_price"] = selling_price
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
    rec = {
        "shed_id": next_id,
        "shed_name": shed_name.strip(),
        "capacity": capacity,
        "location": location.strip(),
        "worker_name": worker_name.strip(),
        "worker_initials": initials,
        "bar_color": colors[len(SHEDS) % len(colors)],
    }
    SHEDS.append(rec)
    return rec


def get_pending_actions() -> List[Dict]:
    return PENDING_ACTIONS
