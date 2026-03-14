import json
import boto3
import psycopg2
import os

sqs = boto3.client(
    "sqs",
    endpoint_url="http://localstack:4566",
    region_name="us-east-1"
)

QUEUE_URL = os.environ.get("QUEUE_URL")

def get_connection():
    return psycopg2.connect(
        host="postgres",
        database="ordersdb",
        user="postgres",
        password="postgres"
    )

def lambda_handler(event, context):

    body = json.loads(event["body"])

    user_id = body.get("user_id")
    product_id = body.get("product_id")
    quantity = body.get("quantity")

    if not user_id or not product_id or not quantity:
        return {
            "statusCode":400,
            "body":"Invalid input"
        }

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO orders(user_id,product_id,quantity,status)
        VALUES(%s,%s,%s,'PENDING')
        RETURNING id
        """,
        (user_id,product_id,quantity)
    )

    order_id = cur.fetchone()[0]
    conn.commit()

    sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps({"order_id":order_id})
    )

    return {
        "statusCode":202,
        "body":json.dumps({"order_id":order_id})
    }