import json
import boto3
import psycopg2
import random
import logging
import os

# Structured logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# SNS client
sns = boto3.client(
    "sns",
    endpoint_url="http://localstack:4566",
    region_name="us-east-1"
)

TOPIC_ARN = "arn:aws:sns:us-east-1:000000000000:OrderStatusNotifications"


def get_connection():
    return psycopg2.connect(
        host="postgres-db",
        database="ordersdb",
        user="postgres",
        password="postgres"
    )


def lambda_handler(event, context):

    logger.info("OrderProcessor Lambda triggered")

    conn = None
    cur = None

    try:

        conn = get_connection()
        cur = conn.cursor()

        for record in event["Records"]:

            body = json.loads(record["body"])
            order_id = body["order_id"]

            logger.info({
                "event": "order_received",
                "order_id": order_id
            })

            # -----------------------------
            # IDEMPOTENCY CHECK
            # -----------------------------
            cur.execute(
                "SELECT status FROM orders WHERE id=%s",
                (order_id,)
            )

            row = cur.fetchone()

            if row is None:
                logger.warning({
                    "event": "order_not_found",
                    "order_id": order_id
                })
                continue

            if row[0] != "PENDING":
                logger.info({
                    "event": "duplicate_message_skipped",
                    "order_id": order_id,
                    "status": row[0]
                })
                continue

            logger.info({
                "event": "processing_order",
                "order_id": order_id
            })

            # Simulate order processing
            status = random.choice(["CONFIRMED", "FAILED"])

            cur.execute(
                "UPDATE orders SET status=%s, updated_at=NOW() WHERE id=%s",
                (status, order_id)
            )

            conn.commit()

            logger.info({
                "event": "order_status_updated",
                "order_id": order_id,
                "status": status
            })

            # Publish SNS notification
            sns.publish(
                TopicArn=TOPIC_ARN,
                Message=json.dumps({
                    "order_id": order_id,
                    "status": status
                })
            )

            logger.info({
                "event": "sns_notification_sent",
                "order_id": order_id
            })

    except Exception as e:

        logger.error({
            "event": "processing_error",
            "error": str(e)
        })

        raise e

    finally:

        if cur:
            cur.close()

        if conn:
            conn.close()

    return {
        "statusCode": 200,
        "body": json.dumps("Order processing completed")
    }