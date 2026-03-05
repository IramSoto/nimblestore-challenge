import pytest
from rest_framework.test import APIClient

from checkout.models import Product, Order


@pytest.mark.django_db
def test_place_order_success_locks_price_and_deducts_stock():
    client = APIClient()
    p = Product.objects.create(name="A", price="10.00", stock=5)

    res = client.post("/api/orders/", {"items": [{"product_id": p.id, "quantity": 2}]}, format="json")
    assert res.status_code == 201

    p.refresh_from_db()
    assert p.stock == 3

    data = res.json()
    assert data["items"][0]["unit_price"] == "10.00"


@pytest.mark.django_db
def test_place_order_rejects_insufficient_stock():
    client = APIClient()
    p = Product.objects.create(name="A", price="10.00", stock=1)

    res = client.post("/api/orders/", {"items": [{"product_id": p.id, "quantity": 2}]}, format="json")
    assert res.status_code == 400
    body = res.json()
    assert body["error"] == "INSUFFICIENT_STOCK"


@pytest.mark.django_db
def test_cancel_pending_restores_stock():
    client = APIClient()
    p = Product.objects.create(name="A", price="10.00", stock=3)

    res = client.post("/api/orders/", {"items": [{"product_id": p.id, "quantity": 2}]}, format="json")
    order_id = res.json()["id"]

    p.refresh_from_db()
    assert p.stock == 1

    res2 = client.post(f"/api/orders/{order_id}/cancel/", format="json")
    assert res2.status_code == 200

    p.refresh_from_db()
    assert p.stock == 3

    assert res2.json()["status"] == "CANCELLED"


@pytest.mark.django_db
def test_cannot_cancel_fulfilled():
    client = APIClient()
    p = Product.objects.create(name="A", price="10.00", stock=3)

    res = client.post("/api/orders/", {"items": [{"product_id": p.id, "quantity": 1}]}, format="json")
    order_id = res.json()["id"]

    order = Order.objects.get(id=order_id)
    order.status = Order.Status.FULFILLED
    order.save()

    res2 = client.post(f"/api/orders/{order_id}/cancel/", format="json")
    assert res2.status_code == 400
    assert res2.json()["error"] == "CANNOT_CANCEL"
    
@pytest.mark.django_db
def test_fulfill_pending_order_changes_status(client):
    p = Product.objects.create(name="Keyboard", price="100.00", stock=10)

    # create order
    res = client.post(
        "/api/orders/",
        data={"items": [{"product_id": p.id, "quantity": 2}]},
        content_type="application/json",
    )
    assert res.status_code == 201
    order_id = res.json()["id"]

    # fulfill
    res2 = client.post(f"/api/orders/{order_id}/fulfill/", data={}, content_type="application/json")
    assert res2.status_code == 200
    assert res2.json()["status"] == "FULFILLED"

    # cannot cancel now
    res3 = client.post(f"/api/orders/{order_id}/cancel/", data={}, content_type="application/json")
    assert res3.status_code == 400


@pytest.mark.django_db
def test_cannot_fulfill_cancelled_order(client):
    p = Product.objects.create(name="Mouse", price="25.00", stock=10)

    res = client.post(
        "/api/orders/",
        data={"items": [{"product_id": p.id, "quantity": 1}]},
        content_type="application/json",
    )
    order_id = res.json()["id"]

    client.post(f"/api/orders/{order_id}/cancel/", data={}, content_type="application/json")

    res2 = client.post(f"/api/orders/{order_id}/fulfill/", data={}, content_type="application/json")
    assert res2.status_code == 400