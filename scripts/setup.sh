#!/bin/bash

LOCAL=http://localhost:4566

echo "Creating SQS queue..."

aws --endpoint-url=$LOCAL sqs create-queue \
--queue-name OrderProcessingQueue

echo "Creating SNS topic..."

aws --endpoint-url=$LOCAL sns create-topic \
--name OrderStatusNotifications