from datetime import date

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

SHEDS = [
    {"shed_id": 1, "shed_name": "Shed 01 · North Barn", "capacity": 12, "occupied": 8, "location": "North Block", "worker_name": "Fahim Hasan", "worker_initials": "FH"},
    {"shed_id": 2, "shed_name": "Shed 02 · Premium", "capacity": 10, "occupied": 6, "location": "East Block", "worker_name": "Riaz Uddin", "worker_initials": "RU"},
]

FEED_TYPES = [
    {"feed_id": 1, "feed_name": "Napier Grass", "stock_qty": 1200.0, "unit": "kg"},
    {"feed_id": 2, "feed_name": "Wheat Bran Mix", "stock_qty": 540.5, "unit": "kg"},
    {"feed_id": 3, "feed_name": "Corn Silage", "stock_qty": 820.0, "unit": "kg"},
]

PRICING_RATE = {"rate_id": 1, "price_per_kg": 520.0, "effective_date": str(date.today())}

CATTLE_INVENTORY = [
    {
        "cattle_id": 1,
        "tag_number": "T-004",
        "breed": "Sahiwal",
        "gender": "Bull",
        "date_of_birth": "2024-06-10",
        "age_label": "2y 6m",
        "initial_weight": 504.0,
        "live_weight": 520.0,
        "weight_gain": "+16 kg",
        "health_status": "Healthy",
        "availability_status": "Available",
        "estimated_price": 270400,
        "selling_price": 270400,
        "shed_id": 1,
        "shed_name": "Shed 01 · North Barn",
        "seller_name": "Sirajganj Haat",
        "purchase_price": 195000,
        "purchase_date": "2026-01-18",
    },
    {
        "cattle_id": 2,
        "tag_number": "R-012",
        "breed": "Brahman",
        "gender": "Bull",
        "date_of_birth": "2024-08-02",
        "age_label": "2y 4m",
        "initial_weight": 473.0,
        "live_weight": 485.0,
        "weight_gain": "+12 kg",
        "health_status": "Healthy",
        "availability_status": "Reserved",
        "estimated_price": 252200,
        "selling_price": 255000,
        "shed_id": 2,
        "shed_name": "Shed 02 · Premium",
        "seller_name": "Pabna Agro",
        "purchase_price": 182000,
        "purchase_date": "2026-02-04",
    },
    {
        "cattle_id": 3,
        "tag_number": "M-009",
        "breed": "Friesian Cross",
        "gender": "Bull",
        "date_of_birth": "2024-03-15",
        "age_label": "2y 9m",
        "initial_weight": 541.0,
        "live_weight": 560.0,
        "weight_gain": "+19 kg",
        "health_status": "Needs Checkup",
        "availability_status": "Available",
        "estimated_price": 291200,
        "selling_price": 291200,
        "shed_id": 2,
        "shed_name": "Shed 02 · Premium",
        "seller_name": "Kushtia Trader",
        "purchase_price": 210000,
        "purchase_date": "2026-02-20",
    },
    {
        "cattle_id": 4,
        "tag_number": "D-015",
        "breed": "Deshi Golden",
        "gender": "Bull",
        "date_of_birth": "2024-11-01",
        "age_label": "2y 1m",
        "initial_weight": 381.0,
        "live_weight": 390.0,
        "weight_gain": "+9 kg",
        "health_status": "Healthy",
        "availability_status": "Sold",
        "estimated_price": 202800,
        "selling_price": 205000,
        "shed_id": 1,
        "shed_name": "Shed 01 · North Barn",
        "seller_name": "Bogura Farm",
        "purchase_price": 148000,
        "purchase_date": "2026-01-25",
    },
]

PENDING_ACTIONS = [
    {"id": "pa_1", "label": "2 payments awaiting verification", "meta": "Orders & Payments", "done": False},
    {"id": "pa_2", "label": "1 cattle requires vet checkup (M-009)", "meta": "Health Records", "done": False},
    {"id": "pa_3", "label": "Morning feeding logged for Shed 01", "meta": "Completed", "done": True},
]


def get_cattle_inventory():
    return CATTLE_INVENTORY


def get_shed_summaries():
    return SHEDS


def get_pending_actions():
    return PENDING_ACTIONS
