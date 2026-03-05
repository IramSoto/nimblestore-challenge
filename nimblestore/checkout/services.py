# nimblestore/checkout/services.py

from dataclasses import dataclass
from typing import Iterable

from django.db import transaction
from django.db.models import F
from rest_framework.exceptions import ValidationError

from .models import Order, OrderItem, Product


@dataclass(frozen=True)
class OrderRequestItem:
    product_id: int
    quantity: int


def place_order(items: Iterable[OrderRequestItem]) -> Order:

    items = list(items)

    if not items:
        raise ValidationError(
            {"error": "EMPTY_ORDER", "detail": "Order must contain at least one item."}
        )

    if any(i.quantity <= 0 for i in items):
        raise ValidationError(
            {"error": "INVALID_QUANTITY", "detail": "All quantities must be > 0."}
        )

    product_ids = [i.product_id for i in items]

    with transaction.atomic():

        products = (
            Product.objects.select_for_update()
            .filter(id__in=product_ids)
            .order_by("id")
        )
        products_by_id = {p.id: p for p in products}

        missing = [pid for pid in product_ids if pid not in products_by_id]
        if missing:
            raise ValidationError(
                {"error": "PRODUCT_NOT_FOUND", "missing_product_ids": missing}
            )

        errors = []
        for req in items:
            p = products_by_id[req.product_id]
            if req.quantity > p.stock:
                errors.append(
                    {"product_id": p.id, "requested": req.quantity, "available": p.stock}
                )

        if errors:
            raise ValidationError({"error": "INSUFFICIENT_STOCK", "details": errors})

        order = Order.objects.create(status=Order.Status.PENDING)

        order_items = []
        for req in items:
            p = products_by_id[req.product_id]
            order_items.append(
                OrderItem(
                    order=order,
                    product=p,
                    quantity=req.quantity,
                    unit_price=p.price,  
                )
            )
        OrderItem.objects.bulk_create(order_items)

        for req in items:
            Product.objects.filter(id=req.product_id).update(
                stock=F("stock") - req.quantity
            )

        return order


def cancel_order(order_id: int) -> Order:

    with transaction.atomic():
        order = Order.objects.select_for_update().get(id=order_id)

        if order.status == Order.Status.CANCELLED:
            return order

        if order.status != Order.Status.PENDING:
            raise ValidationError(
                {"error": "CANNOT_CANCEL", "detail": f"Order in status {order.status} cannot be cancelled."}
            )

        items = list(order.items.select_related("product").all())
        product_ids = [it.product_id for it in items]

        list(Product.objects.select_for_update().filter(id__in=product_ids).order_by("id"))

        for it in items:
            Product.objects.filter(id=it.product_id).update(
                stock=F("stock") + it.quantity
            )

        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status"])

        return order