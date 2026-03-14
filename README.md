# Serverless Event-Driven Order Processing System

### AWS Lambda • SQS • SNS • API Gateway • PostgreSQL • LocalStack

## Overview

This project demonstrates a **scalable event-driven backend
architecture** for processing e-commerce orders using AWS serverless
technologies.\
The system decouples order creation from order processing using **Amazon
SQS**, and distributes notifications using **Amazon SNS**.

All AWS services are emulated locally using **LocalStack**, making it
easy to run and test the system without needing an AWS account.

------------------------------------------------------------------------

## Architecture

Client → API Gateway → OrderCreator Lambda → PostgreSQL (PENDING) → SQS
Queue\
→ OrderProcessor Lambda → PostgreSQL (CONFIRMED / FAILED) → SNS Topic\
→ NotificationService Lambda

------------------------------------------------------------------------

## Tech Stack

-   AWS Lambda
-   AWS API Gateway
-   AWS SQS
-   AWS SNS
-   PostgreSQL
-   LocalStack
-   Docker
-   Python
-   Pytest

------------------------------------------------------------------------

## Project Structure

    Serverless-Event-Driven-Order-Processing-System
    │
    ├── docker-compose.yml
    ├── setup.sh
    ├── README.md
    │
    ├── lambdas
    │   ├── order_creator
    │   │   └── handler.py
    │   │
    │   ├── order_processor
    │   │   └── handler.py
    │   │
    │   └── notification_service
    │       └── handler.py
    │
    ├── tests
    │   └── test_order_flow.py
    │
    └── infra

------------------------------------------------------------------------

# Setup Instructions

## 1 Start Docker Containers

    docker compose up

This starts:

• LocalStack (AWS services emulator)\
• PostgreSQL database

Verify containers:

    docker ps

------------------------------------------------------------------------

## 2 Create Infrastructure

Run the automated setup script:

    ./setup.sh

This script automatically creates:

• SQS Queue\
• Dead Letter Queue (DLQ)\
• SNS Topic\
• Lambda Functions\
• Event Source Mapping\
• API Gateway Endpoint

Example output:

    Infrastructure setup complete
    API Endpoint:
    http://localhost:4566/_aws/execute-api/<API_ID>/dev/orders

------------------------------------------------------------------------

# Testing the System

Replace `<API_ID>` with the endpoint printed by setup.sh.

Example:

    http://localhost:4566/_aws/execute-api/0afgjzpmtg/dev/orders

------------------------------------------------------------------------

## Test Case 1 --- Create an Order

    curl -X POST http://localhost:4566/_aws/execute-api/<API_ID>/dev/orders -H "Content-Type: application/json" -d '{"user_id":"demo_user1","product_id":"p1","quantity":2}'

Expected response:

    {"order_id": 1, "message": "Order accepted for processing"}

------------------------------------------------------------------------

## Test Case 2 --- Create Multiple Orders

    curl -X POST http://localhost:4566/_aws/execute-api/<API_ID>/dev/orders -H "Content-Type: application/json" -d '{"user_id":"demo_user2","product_id":"p2","quantity":1}'

    curl -X POST http://localhost:4566/_aws/execute-api/<API_ID>/dev/orders -H "Content-Type: application/json" -d '{"user_id":"demo_user3","product_id":"p3","quantity":5}'

------------------------------------------------------------------------

## Test Case 3 --- Verify Database Updates

Open PostgreSQL:

    docker exec -it postgres-db psql -U postgres -d ordersdb

Run:

    SELECT * FROM orders ORDER BY id DESC;

Example output:

     id | user_id | product_id | quantity | status
    ----------------------------------------------
     3  | demo_user3 | p3 | 5 | CONFIRMED
     2  | demo_user2 | p2 | 1 | FAILED
     1  | demo_user1 | p1 | 2 | CONFIRMED

This confirms asynchronous order processing.

Exit database:

    \q

------------------------------------------------------------------------

## Test Case 4 --- Verify SQS Queue

    aws --endpoint-url=http://localhost:4566 sqs receive-message --queue-url http://sqs.us-east-1.localhost.localstack.cloud:4566/000000000000/OrderProcessingQueue

Expected:

    (no messages)

Meaning messages were processed by OrderProcessor Lambda.

------------------------------------------------------------------------

## Test Case 5 --- View Lambda Execution Logs

    docker logs localstack

Look for logs such as:

    OrderCreator Lambda triggered
    OrderProcessor Lambda triggered
    order_status_updated
    sns_notification_sent
    Notification: Order X status CONFIRMED

This confirms the full event-driven workflow.

------------------------------------------------------------------------

## Test Case 6 --- Run Automated Integration Test

    pytest tests/test_order_flow.py

Expected output:

    1 passed

This validates the entire asynchronous pipeline from API request to
notification.

------------------------------------------------------------------------

# Key Features

-   Event-driven architecture
-   Asynchronous order processing
-   Message queuing with SQS
-   Dead Letter Queue for failure handling
-   SNS-based notification system
-   Serverless compute with AWS Lambda
-   Local AWS environment using LocalStack
-   Automated integration testing

------------------------------------------------------------------------

# Learning Outcomes

This project demonstrates:

• Designing scalable serverless systems\
• Building asynchronous microservices architectures\
• Implementing message-driven workflows\
• Managing distributed state transitions\
• Testing cloud-native applications locally

------------------------------------------------------------------------

# Author

Jayanthi Gollapalli
