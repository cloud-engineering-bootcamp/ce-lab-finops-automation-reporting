# Lab M7.10 - FinOps Automation and Reporting Solution

## Overview

This solution implements an automated FinOps reporting system using AWS Lambda, EventBridge, SNS, Cost Explorer API, and EC2 APIs.

The objective was to remove manual cost tracking and automatically generate:

1. Daily AWS cost reports
2. Weekly idle resource detection reports
3. Combined FinOps weekly digest reports

All reports are delivered through Amazon SNS email notifications.

---

# Architecture

```
                         Amazon EventBridge
                                |
        ------------------------------------------------
        |                       |                      |
        |                       |                      |
 Daily Cost Schedule     Weekly Idle Check     Weekly Digest
   08:00 UTC              Monday 09:00 UTC     Monday 10:00 UTC
        |                       |                      |
        v                       v                      v

daily-cost-report   idle-resource-checker   finops-weekly-digest
        |                       |                      |
        |                       |                      |
        ------------------------------------------------
                                |
                                v

                         Amazon SNS Topic

                    finops-daily-report

                                |
                                v

                          Email Notification
```

---

# Step 1 - Lab Environment Setup

## Repository Structure

Created the project structure:

```
ce-lab-finops-automation-reporting/

├── lambda/
│
├── daily-cost-report/
│       └── lambda_function.py
│
├── idle-resource-checker/
│       └── lambda_function.py
│
└── weekly-digest/
        └── lambda_function.py
```

---

# Step 2 - SNS Topic Configuration

Created SNS topic:

```
finops-daily-report
```

Purpose:

- Receive Lambda-generated reports
- Deliver notifications through email subscription

Email subscription was confirmed successfully.

SNS workflow:

```
Lambda
  |
  |
SNS Publish
  |
  |
Email Notification
```

---

# Step 3 - IAM Role Configuration

Created IAM role:

```
FinOpsLambdaRole
```

Attached permissions:

## AWS Managed Policy

```
AWSLambdaBasicExecutionRole
```

Purpose:

- CloudWatch logging
- Lambda execution permissions


## Custom Inline Policy

Permissions granted:

### Cost Explorer

```
ce:GetCostAndUsage
ce:GetCostForecast
```

Used for:

- Daily spending analysis
- Monthly cost calculation


### SNS

```
sns:Publish
```

Used for:

- Sending reports through SNS


### EC2 Read Access

```
ec2:DescribeVolumes
ec2:DescribeInstances
ec2:DescribeAddresses
```

Used for:

- Detecting unused resources

---

# Step 3 - Daily Cost Report Lambda

Lambda Function:

```
daily-cost-report
```

Runtime:

```
Python 3.12
```

## Function Purpose

Queries AWS Cost Explorer and generates daily cost intelligence.

Collected metrics:

- Previous day's total cost
- Month-to-date spending
- Day-over-day percentage change
- Top 5 AWS services by cost


## Cost Explorer API Usage

The Lambda uses:

```
ce.get_cost_and_usage()
```

with:

```
Granularity:
DAILY

Metric:
UnblendedCost

GroupBy:
SERVICE
```

---

## Deployment Result

Lambda deployed successfully.

SNS environment variable configured:

```
SNS_TOPIC_ARN
```

---

# Step 4 - Daily EventBridge Schedule

Created EventBridge rule:

```
finops-daily-cost-report
```

Schedule:

```
cron(0 8 * * ? *)
```

Execution:

```
Every day at 08:00 UTC
```

Trigger flow:

```
EventBridge
      |
      |
daily-cost-report Lambda
      |
      |
SNS Email
```

---

# Step 5 - Idle Resource Checker Lambda

Lambda Function:

```
idle-resource-checker
```

Purpose:

Identify unnecessary AWS resource costs.

The function checks:

---

## 1. Unattached EBS Volumes

Detection:

```
Volume Status = available
```

These volumes consume storage charges without being attached.

---

## 2. Stopped EC2 Instances

Detection:

```
instance-state-name = stopped
```

Checks unused compute resources.

---

## 3. Unused Elastic IP Addresses

Detection:

Checks addresses without:

```
InstanceId
NetworkInterfaceId
```

---

## Waste Estimation

Estimated monthly waste calculation:

```
EBS Volume:
count × $2.50

Elastic IP:
count × $3.60

Stopped EC2:
count × $0.50
```

---

# Step 6 - Weekly Idle Resource EventBridge Rule

Created rule:

```
finops-weekly-idle-check
```

Schedule:

```
cron(0 9 ? * MON *)
```

Execution:

```
Every Monday 09:00 UTC
```

---

# Step 7 - FinOps Weekly Digest

Lambda Function:

```
finops-weekly-digest
```

Purpose:

Combine:

- AWS cost information
- Idle resource findings

into one report.

Report contains:

## Cost Summary

- Weekly spending
- Average daily spending
- Month-to-date spending


## Daily Cost Breakdown

Displays daily costs with visual bars.


## Top Services

Lists highest-cost AWS services.


## Idle Resource Findings

Includes:

- Unattached EBS volumes
- Stopped EC2 instances
- Unused Elastic IPs


## Recommendations

Provides cleanup suggestions.

---

# Step 8 - Weekly Digest EventBridge Rule

Created rule:

```
finops-weekly-digest
```

Schedule:

```
cron(0 10 ? * MON *)
```

Execution:

```
Every Monday 10:00 UTC
```

---

# Testing Results

All Lambda functions were executed successfully.

## Daily Cost Report

Result:

```
StatusCode: 200
```

Email received successfully.

Report included:

- Daily total cost
- Month-to-date cost
- Day-over-day comparison

---

## Idle Resource Report

Result:

```
StatusCode: 200
```

Detected:

```
0 unattached volumes
0 stopped instances
0 unused EIPs
```

---

## Weekly Digest

Result:

```
StatusCode: 200
```

Combined report delivered successfully.

---

# Final Outcome

The FinOps automation platform was successfully implemented.

The solution provides:

✅ Automated cost reporting  
✅ Scheduled cloud governance checks  
✅ Idle resource identification  
✅ Email-based reporting  
✅ Weekly FinOps visibility  

This architecture can be extended to production environments by integrating Slack, Microsoft Teams, AWS Chatbot, or ticketing systems.