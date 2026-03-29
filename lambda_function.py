"""
lambda_function.py
------------------
AWS Lambda function that checks AWS costs and sends an alert
if spending exceeds the defined threshold.

Triggered by: CloudWatch Events (runs on a schedule)
"""

import json
import logging
import os
import boto3
from datetime import datetime, timedelta

# ── Logging ───────────────────────────────────────────────────────────────────
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# ── Environment variables ─────────────────────────────────────────────────────
COST_THRESHOLD  = float(os.environ.get("COST_THRESHOLD", "10.0"))  # dollars
SNS_TOPIC_ARN   = os.environ.get("SNS_TOPIC_ARN", "")
AWS_REGION = os.environ.get("APP_REGION", "us-east-1")

# ── AWS clients ───────────────────────────────────────────────────────────────
sns_client  = boto3.client("sns",           region_name=AWS_REGION)
ce_client   = boto3.client("ce",            region_name="us-east-1")  # Cost Explorer is always us-east-1


# ─────────────────────────────────────────────────────────────────────────────
def get_current_month_cost() -> float:
    """
    Fetch the total AWS cost for the current month so far
    using the Cost Explorer API.
    """
    today      = datetime.utcnow().date()
    first_day  = today.replace(day=1)

    # Cost Explorer end date must be today or later
    end_date = today + timedelta(days=1)

    response = ce_client.get_cost_and_usage(
        TimePeriod={
            "Start": str(first_day),
            "End":   str(end_date),
        },
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
    )

    total_cost = float(
        response["ResultsByTime"][0]["Total"]["UnblendedCost"]["Amount"]
    )

    return round(total_cost, 2)


def get_cost_by_service() -> list:
    """
    Break down costs by AWS service for the current month.
    Returns a list of (service, cost) tuples sorted by cost descending.
    """
    today     = datetime.utcnow().date()
    first_day = today.replace(day=1)
    end_date  = today + timedelta(days=1)

    response = ce_client.get_cost_and_usage(
        TimePeriod={
            "Start": str(first_day),
            "End":   str(end_date),
        },
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
    )

    services = []
    for group in response["ResultsByTime"][0]["Groups"]:
        service = group["Keys"][0]
        cost    = float(group["Metrics"]["UnblendedCost"]["Amount"])
        if cost > 0:
            services.append((service, round(cost, 4)))

    return sorted(services, key=lambda x: x[1], reverse=True)


def send_alert(total_cost: float, services: list) -> None:
    """Send an SNS notification with cost breakdown."""

    # Build service breakdown text
    breakdown = "\n".join(
        f"  - {service}: ${cost}" for service, cost in services[:10]
    )

    message = (
        f"⚠️  AWS Cost Alert\n"
        f"{'─' * 40}\n"
        f"Current month spend : ${total_cost}\n"
        f"Your threshold      : ${COST_THRESHOLD}\n\n"
        f"Top services this month:\n{breakdown}\n\n"
        f"Log in to AWS Cost Explorer to review:\n"
        f"https://console.aws.amazon.com/cost-management/home\n"
    )

    sns_client.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=f"[AWS COST ALERT] ${total_cost} spent this month",
        Message=message,
    )

    logger.info("Cost alert sent. Total: $%s, Threshold: $%s", total_cost, COST_THRESHOLD)


def send_all_clear(total_cost: float) -> None:
    """Send an SNS notification confirming costs are within threshold."""
    sns_client.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=f"[AWS COST OK] ${total_cost} spent this month",
        Message=(
            f"✅ AWS Cost Check — All Clear\n"
            f"{'─' * 40}\n"
            f"Current month spend : ${total_cost}\n"
            f"Your threshold      : ${COST_THRESHOLD}\n\n"
            f"You are within your budget. Keep it up!"
        ),
    )
    logger.info("All clear sent. Total: $%s", total_cost)


# ─────────────────────────────────────────────────────────────────────────────
def lambda_handler(event, context):
    """Lambda entry point — triggered by CloudWatch Events on a schedule."""
    logger.info("Cost check triggered. Event: %s", json.dumps(event))

    try:
        total_cost = get_current_month_cost()
        logger.info("Current month cost: $%s", total_cost)

        if total_cost > COST_THRESHOLD:
            services = get_cost_by_service()
            send_alert(total_cost, services)
            return {
                "statusCode": 200,
                "body": json.dumps({
                    "status":     "ALERT_SENT",
                    "total_cost": total_cost,
                    "threshold":  COST_THRESHOLD,
                })
            }
        else:
            send_all_clear(total_cost)
            return {
                "statusCode": 200,
                "body": json.dumps({
                    "status":     "ALL_CLEAR",
                    "total_cost": total_cost,
                    "threshold":  COST_THRESHOLD,
                })
            }

    except Exception as exc:
        logger.error("Cost check failed: %s", str(exc))
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(exc)})
        }