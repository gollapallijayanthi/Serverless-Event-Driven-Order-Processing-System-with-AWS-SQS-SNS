import json
import boto3
import psycopg2
import os
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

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

    logger.info("OrderCreator Lambda triggered")

    try:

        body = json.loads(event["body"])

        user_id = body.get("user_id")
        product_id = body.get("product_id")
        quantity = body.get("quantity")

        # -------------------------
        # INPUT VALIDATION
        # -------------------------

        if not user_id or not product_id or quantity is None:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "user_id, product_id and quantity are required"})
            }

        if not isinstance(quantity, int) or quantity <= 0:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "quantity must be a positive integer"})
            }

        conn = get_connection()
        cur = conn.cursor()

        # -------------------------
        # INSERT ORDER
        # -------------------------

        cur.execute(
            """
            INSERT INTO orders(user_id,product_id,quantity,status)
            VALUES(%s,%s,%s,'PENDING')
            RETURNING id
            """,
            (user_id, product_id, quantity)
        )

        order_id = cur.fetchone()[0]
        conn.commit()

        logger.info({
            "event": "order_created",
            "order_id": order_id
        })

        # -------------------------
        # SEND MESSAGE TO SQS
        # -------------------------

        sqs.send_message(
            QueueUrl=QUEUE_URL,
            MessageBody=json.dumps({"order_id": order_id})
        )

        logger.info({
            "event": "message_sent_to_queue",
            "order_id": order_id
        })

        cur.close()
        conn.close()

        # -------------------------
        # ASYNC RESPONSE
        # -------------------------

        return {
            "statusCode": 202,
            "body": json.dumps({
                "order_id": order_id,
                "message": "Order accepted for processing"
            })
        }

    except Exception as e:

        logger.error({
            "event": "order_creation_error",
            "error": str(e)
        })

        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Internal server error"})
        }