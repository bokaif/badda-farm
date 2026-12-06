from typing import Optional
from urllib.parse import quote_plus

from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from mock_data import (
    DEMO_USERS,
    get_customer_catalog,
    get_customer_orders,
    get_overview_metrics,
    reserve_cattle_for_customer,
)

router = APIRouter(tags=["Customer"])
templates = Jinja2Templates(directory="templates")


def _customer_user() -> dict:
    return DEMO_USERS["Customer"]


def _redirect(url: str, toast: str = "") -> RedirectResponse:
    if toast:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}toast={quote_plus(toast)}"
    return RedirectResponse(url=url, status_code=303)


@router.get("/catalog")
def customer_catalog(
    request: Request,
    breed: str = Query(""),
    min_weight: Optional[str] = Query(None),
    max_weight: Optional[str] = Query(None),
    max_price: Optional[str] = Query(None),
    sort: str = Query("weight_desc"),
    toast: str = "",
):
    min_w = float(min_weight) if (min_weight and min_weight.strip()) else None
    max_w = float(max_weight) if (max_weight and max_weight.strip()) else None
    max_p = float(max_price) if (max_price and max_price.strip()) else None

    cattle = get_customer_catalog(breed=breed, min_weight=min_w, max_weight=max_w, max_price=max_p, sort=sort)
    user = _customer_user()
    return templates.TemplateResponse(
        request=request,
        name="customer/catalog.html",
        context={
            "page_title": "Browse Cattle",
            "active_nav": "customer-catalog",
            "user": user,
            "metrics": get_overview_metrics(),
            "cattle": cattle,
            "filters": {
                "breed": breed,
                "min_weight": min_weight or "",
                "max_weight": max_weight or "",
                "max_price": max_price or "",
                "sort": sort,
            },
            "orders_count": len(get_customer_orders(user["user_id"])),
            "toast": toast,
        },
    )


@router.post("/orders/reserve")
def customer_reserve(cattle_id: int = Form(...), payment_method: str = Form("bKash")):
    user = _customer_user()
    ok, msg = reserve_cattle_for_customer(user, cattle_id, payment_method)
    return _redirect("/orders" if ok else "/catalog", msg)


@router.get("/orders")
def customer_orders(request: Request, toast: str = ""):
    user = _customer_user()
    orders = get_customer_orders(user["user_id"])
    return templates.TemplateResponse(
        request=request,
        name="customer/my_orders.html",
        context={
            "page_title": "My Orders",
            "active_nav": "customer-orders",
            "user": user,
            "metrics": get_overview_metrics(),
            "orders": orders,
            "orders_count": len(orders),
            "toast": toast,
        },
    )
