

import requests
token = "^%rab6SV3$iIhriq2kaK#yQC3hy2^OW7"
url = "http://127.0.0.1:8000/api/shipping_orders"
def create_shipping_order(order, token):
    url = "https://apiv2.shiprocket.in/v1/external/orders/create/adhoc"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "order_id": str(order.id),
        "order_date": "2026-03-21 14:00", # Use current date
        "pickup_location": "Primary",
        "billing_customer_name": "Test",
        "billing_last_name": "User",
        "billing_address": "Flat 101, Tech Park",
        "billing_city": "Kozhikode",
        "billing_pincode": "673001",
        "billing_state": "Kerala",
        "billing_country": "India",
        "billing_email": "test@example.com",
        "billing_phone": "9999999999",
        "shipping_is_billing": True,
        "order_items": [{"name": "Item 1", "sku": "SKU01", "units": 1, "selling_price": 500}],
        "payment_method": "Prepaid",
        "sub_total": 500,
        "length": 10, "breadth": 10, "height": 10, "weight": 0.5
    }
    return requests.post(url, headers=headers, json=payload).json()