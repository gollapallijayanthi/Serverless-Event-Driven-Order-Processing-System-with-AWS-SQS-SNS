import json

def lambda_handler(event, context):

    for record in event["Records"]:

        message=json.loads(record["Sns"]["Message"])

        print(
            f"Notification: Order {message['order_id']} status {message['status']}"
        )