from datetime import timezone

from .models import ORDER_STATUSES, PAYMENT_METHODS, Order, Product, User


def iso(dt):
    if not dt:
        return None
    return (dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)).isoformat()


def product_dict(p: Product) -> dict:
    return {
        "id": p.id,
        "category_id": p.category_id,
        "name": p.name,
        "description": p.description,
        "image_url": p.image_url,
        "unit": p.unit,
        "price": p.price,
        "min_qty": p.min_qty,
        "thickness_options": p.thickness_options or [],
        "width_options": p.width_options or [],
        "color_options": p.color_options or [],
        "code_options": p.code_options or [],
        "wholesale_qty": p.wholesale_qty,
        "wholesale_discount": p.wholesale_discount,
        "is_popular": p.is_popular,
        "is_active": p.is_active,
        "sort": p.sort,
    }


def user_dict(u: User) -> dict:
    return {
        "id": u.id,
        "tg_id": u.tg_id,
        "username": u.username,
        "full_name": u.full_name,
        "phone": u.phone,
        "client_type": u.client_type,
        "company_name": u.company_name,
        "inn": u.inn,
        "address": u.address,
        "is_blocked": u.is_blocked,
        "is_approved": u.is_approved,
        "created_at": iso(u.created_at),
    }


def order_dict(o: Order, with_user: bool = False) -> dict:
    d = {
        "id": o.id,
        "status": o.status,
        "status_label": ORDER_STATUSES.get(o.status, o.status),
        "delivery_type": o.delivery_type,
        "address": o.address,
        "lat": o.lat,
        "lon": o.lon,
        "payment_method": o.payment_method,
        "payment_label": PAYMENT_METHODS.get(o.payment_method, o.payment_method),
        "comment": o.comment,
        "subtotal": o.subtotal,
        "discount": o.discount,
        "delivery_fee": o.delivery_fee or 0,
        "total": o.total,
        "created_at": iso(o.created_at),
        "updated_at": iso(o.updated_at),
        "items": [
            {
                "product_id": i.product_id,
                "name": i.product_name,
                "unit": i.unit,
                "options": i.options or {},
                "qty": i.qty,
                "unit_price": i.unit_price,
                "discount": i.discount,
                "total": i.total,
            }
            for i in o.items
        ],
    }
    if with_user:
        d["admin_note"] = o.admin_note
        d["assigned_name"] = o.assigned_name
        d["taken_at"] = iso(o.taken_at)
        if o.user:
            d["user"] = user_dict(o.user)
    return d


def calc_line(p: Product, qty: float) -> tuple[int, int, int]:
    """(oddiy summa, chegirma, jami)."""
    gross = round(p.price * qty)
    discount = 0
    if p.wholesale_qty and p.wholesale_discount and qty >= p.wholesale_qty:
        discount = round(gross * p.wholesale_discount / 100)
    return gross, discount, gross - discount
