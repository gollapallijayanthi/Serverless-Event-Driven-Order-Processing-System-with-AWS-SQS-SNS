#!/bin/bash

set -e

LOCALSTACK=http://localhost:4566
ACCOUNT_ID=000000000000

echo "================================="
echo "Cleaning old resources"
echo "================================="

aws --endpoint-url=$LOCALSTACK lambda delete-function --function-name OrderCreator 2>/dev/null || true
aws --endpoint-url=$LOCALSTACK lambda delete-function --function-name OrderProcessor 2>/dev/null || true
aws --endpoint-url=$LOCALSTACK lambda delete-function --function-name NotificationService 2>/dev/null || true

aws --endpoint-url=$LOCALSTACK sqs delete-queue \
--queue-url http://sqs.us-east-1.localhost.localstack.cloud:4566/$ACCOUNT_ID/OrderProcessingQueue 2>/dev/null || true

aws --endpoint-url=$LOCALSTACK sqs delete-queue \
--queue-url http://sqs.us-east-1.localhost.localstack.cloud:4566/$ACCOUNT_ID/OrderProcessingDLQ 2>/dev/null || true


echo "================================="
echo "Creating SQS Queues"
echo "================================="

aws --endpoint-url=$LOCALSTACK sqs create-queue \
--queue-name OrderProcessingQueue

aws --endpoint-url=$LOCALSTACK sqs create-queue \
--queue-name OrderProcessingDLQ


echo "Getting DLQ ARN..."

DLQ_ARN=$(aws --endpoint-url=$LOCALSTACK sqs get-queue-attributes \
--queue-url http://sqs.us-east-1.localhost.localstack.cloud:4566/$ACCOUNT_ID/OrderProcessingDLQ \
--attribute-names QueueArn \
--query 'Attributes.QueueArn' \
--output text)

echo "DLQ ARN: $DLQ_ARN"


echo "================================="
echo "Configuring Dead Letter Queue"
echo "================================="

aws --endpoint-url=$LOCALSTACK sqs set-queue-attributes \
--queue-url http://sqs.us-east-1.localhost.localstack.cloud:4566/$ACCOUNT_ID/OrderProcessingQueue \
--attributes "{\"RedrivePolicy\":\"{\\\"deadLetterTargetArn\\\":\\\"$DLQ_ARN\\\",\\\"maxReceiveCount\\\":\\\"3\\\"}\"}"


echo "================================="
echo "Creating SNS Topic"
echo "================================="

aws --endpoint-url=$LOCALSTACK sns create-topic \
--name OrderStatusNotifications


echo "================================="
echo "Creating Lambda Functions"
echo "================================="

aws --endpoint-url=$LOCALSTACK lambda create-function \
--function-name OrderCreator \
--runtime python3.10 \
--handler handler.lambda_handler \
--zip-file fileb://lambdas/order_creator/function.zip \
--role arn:aws:iam::000000000000:role/lambda-role \
--environment "Variables={QUEUE_URL=http://localhost:4566/000000000000/OrderProcessingQueue}"

aws --endpoint-url=$LOCALSTACK lambda create-function \
--function-name OrderProcessor \
--runtime python3.10 \
--handler handler.lambda_handler \
--zip-file fileb://lambdas/order_processor/function.zip \
--role arn:aws:iam::000000000000:role/lambda-role

aws --endpoint-url=$LOCALSTACK lambda create-function \
--function-name NotificationService \
--runtime python3.10 \
--handler handler.lambda_handler \
--zip-file fileb://lambdas/notification_service/function.zip \
--role arn:aws:iam::000000000000:role/lambda-role


echo "================================="
echo "Creating Event Source Mapping"
echo "================================="

aws --endpoint-url=$LOCALSTACK lambda create-event-source-mapping \
--function-name OrderProcessor \
--batch-size 1 \
--event-source-arn arn:aws:sqs:us-east-1:000000000000:OrderProcessingQueue


echo "================================="
echo "Subscribing Notification Lambda"
echo "================================="

aws --endpoint-url=$LOCALSTACK sns subscribe \
--topic-arn arn:aws:sns:us-east-1:000000000000:OrderStatusNotifications \
--protocol lambda \
--notification-endpoint arn:aws:lambda:us-east-1:000000000000:function:NotificationService


echo "================================="
echo "Creating API Gateway"
echo "================================="

API_ID=$(aws --endpoint-url=$LOCALSTACK apigateway create-rest-api \
--name OrderAPI \
--query 'id' \
--output text)

ROOT_ID=$(aws --endpoint-url=$LOCALSTACK apigateway get-resources \
--rest-api-id $API_ID \
--query 'items[0].id' \
--output text)

RESOURCE_ID=$(aws --endpoint-url=$LOCALSTACK apigateway create-resource \
--rest-api-id $API_ID \
--parent-id $ROOT_ID \
--path-part orders \
--query 'id' \
--output text)

aws --endpoint-url=$LOCALSTACK apigateway put-method \
--rest-api-id $API_ID \
--resource-id $RESOURCE_ID \
--http-method POST \
--authorization-type NONE

aws --endpoint-url=$LOCALSTACK apigateway put-integration \
--rest-api-id $API_ID \
--resource-id $RESOURCE_ID \
--http-method POST \
--type AWS_PROXY \
--integration-http-method POST \
--uri arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/arn:aws:lambda:us-east-1:000000000000:function:OrderCreator/invocations

aws --endpoint-url=$LOCALSTACK apigateway create-deployment \
--rest-api-id $API_ID \
--stage-name dev


echo "================================="
echo "Infrastructure setup complete"
echo "================================="

echo "API Endpoint:"
echo "http://localhost:4566/_aws/execute-api/$API_ID/dev/orders"