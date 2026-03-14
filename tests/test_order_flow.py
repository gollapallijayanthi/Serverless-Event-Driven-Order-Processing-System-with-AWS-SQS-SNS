import requests
import time
import psycopg2

API_URL = "http://localhost:4566/_aws/execute-api/0afgjzpmtg/dev/orders"


def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="ordersdb",
        user="postgres",
        password="postgres"
    )


def wait_for_status(order_id, timeout=15):

    start = time.time()

    while time.time() - start < timeout:

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT status FROM orders WHERE id=%s",
            (order_id,)
        )

        status = cur.fetchone()[0]

        cur.close()
        conn.close()

        if status != "PENDING":
            return status

        time.sleep(1)

    return "PENDING"


def test_order_flow():

    payload = {
        "user_id": "test_user",
        "product_id": "test_product",
        "quantity": 1
    }

    response = requests.post(API_URL, json=payload)

    assert response.status_code == 202

    data = response.json()

    order_id = data["order_id"]

    print("Order created:", order_id)

    status = wait_for_status(order_id)

    print("Order status:", status)

    assert status in ["CONFIRMED", "FAILED"]

    print("Integration test passed!")