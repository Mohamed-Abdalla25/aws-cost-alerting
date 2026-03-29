# AWS Cost Alerting System

## Overview

A serverless AWS cost monitoring system that runs on a daily schedule and sends an email alert if your AWS spending exceeds a defined threshold. Fully provisioned with Terraform.

## Architecture
```
CloudWatch Events (daily schedule)
   │
   ▼
Lambda Function
   ├── Checks current month spend via Cost Explorer API
   ├── Compares against threshold
   ├── Sends alert email via SNS if exceeded
   └── Sends all-clear email if within budget
```

## What Gets Deployed

| Resource | Purpose |
|---|---|
| `aws_lambda_function` | Runs the cost check on a schedule |
| `aws_sns_topic` | Sends email notifications |
| `aws_cloudwatch_event_rule` | Triggers Lambda every day at 9am UTC |
| `aws_iam_role` | Least-privilege role for Lambda |
| `aws_cloudwatch_log_group` | Stores Lambda logs for 14 days |

## Least-Privilege IAM

The Lambda's IAM policy is scoped to only what it needs:
- `ce:GetCostAndUsage` — read-only access to Cost Explorer
- `sns:Publish` — only on the specific alerts topic ARN
- `logs:*` — only on the Lambda's specific log group ARN

## Prerequisites

- AWS account
- Terraform >= 1.5
- AWS CLI configured with valid credentials

## Deploy
```bash
cd terraform
terraform init
terraform plan
terraform apply
```

You will be prompted to enter:
- Your **email address** for alerts
- Terraform will send a confirmation email — you must click confirm before alerts work

## Test Manually
```bash
aws lambda invoke \
  --function-name aws-cost-alerting \
  --payload '{}' \
  response.json && cat response.json
```

## Tear Down
```bash
terraform destroy
```

## How It Works

1. CloudWatch Events triggers the Lambda every day at 9am UTC
2. Lambda calls the AWS Cost Explorer API to get current month spend
3. If spend exceeds the threshold — sends a detailed breakdown email via SNS
4. If spend is within budget — sends an all-clear email

## Tech Stack

- **AWS Lambda** — Serverless compute
- **AWS Cost Explorer** — Billing data API
- **AWS SNS** — Email notifications
- **CloudWatch Events** — Scheduled trigger
- **Terraform** — Infrastructure as Code