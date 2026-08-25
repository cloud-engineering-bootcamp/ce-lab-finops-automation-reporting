# Lab M7.10 - FinOps Automation and Reporting

## Project Overview

This project implements an automated FinOps reporting solution on AWS.

The solution replaces manual cloud cost monitoring with automated Lambda-based reporting workflows.

The implementation uses:

- AWS Lambda
- Amazon EventBridge
- Amazon SNS
- AWS Cost Explorer API
- Amazon EC2 APIs
- IAM


---

# What I Built

## 1. Daily Cost Report Lambda

Function:

```
daily-cost-report
```

Purpose:

- Retrieve AWS daily spending
- Analyze cost by service
- Calculate month-to-date spending
- Compare daily cost changes
- Send email reports


---

## 2. Idle Resource Checker Lambda

Function:

```
idle-resource-checker
```

Purpose:

Detect unused AWS resources:

- Unattached EBS volumes
- Stopped EC2 instances
- Unused Elastic IP addresses


---

## 3. FinOps Weekly Digest Lambda

Function:

```
finops-weekly-digest
```

Purpose:

Combine:

- Cost information
- Resource waste findings

into one weekly report.


---

# AWS Architecture

```
EventBridge
     |
     |
Lambda Functions
     |
     |
SNS Topic
     |
     |
Email Notification
```


---

# Scheduling Configuration

## Daily Cost Report

EventBridge Rule:

```
finops-daily-cost-report
```

Schedule:

```
cron(0 8 * * ? *)
```

Runs:

```
Daily at 08:00 UTC
```


---

## Weekly Idle Resource Scan

EventBridge Rule:

```
finops-weekly-idle-check
```

Schedule:

```
cron(0 9 ? * MON *)
```

Runs:

```
Every Monday at 09:00 UTC
```


---

## Weekly FinOps Digest

EventBridge Rule:

```
finops-weekly-digest
```

Schedule:

```
cron(0 10 ? * MON *)
```

Runs:

```
Every Monday at 10:00 UTC
```


---

# SNS Configuration

SNS Topic:

```
finops-daily-report
```

Purpose:

Deliver automated reports through email.


Subscription status:

```
Confirmed
```


---

# IAM Permissions

Lambda execution role:

```
FinOpsLambdaRole
```


Permissions:

```
AWSLambdaBasicExecutionRole

ce:GetCostAndUsage

ce:GetCostForecast

sns:Publish

ec2:DescribeVolumes

ec2:DescribeInstances

ec2:DescribeAddresses
```


---

# Key Findings

## Daily Cost Report

Generated successfully.

Example output:

```
Daily Total:
$0.00

Month-to-Date:
$0.00
```


---

## Idle Resource Scan

Result:

```
Total findings: 0
```

Detected:

```
Unattached EBS Volumes: 0

Stopped EC2 Instances: 0

Unused Elastic IPs: 0
```


---

## Weekly Digest

Generated successfully.

Included:

- Weekly cost summary
- Daily cost breakdown
- Idle resource analysis
- Recommended actions


---

# Screenshots

## SNS Subscription Confirmation

```
screenshots/sns-confirmation.png
```


## Daily Cost Email

```
screenshots/daily-cost-email.png
```


## Idle Resource Email

```
screenshots/idle-resource-email.png
```


## Weekly Digest Email

```
screenshots/weekly-digest-email.png
```


---

# Repository Structure

```
ce-lab-finops-automation-reporting/

│
├── lambda/
│
│   ├── daily-cost-report/
│   │       └── lambda_function.py
│   │
│   ├── idle-resource-checker/
│   │       └── lambda_function.py
│   │
│   └── weekly-digest/
│           └── lambda_function.py
│
├── screenshots/
│
└── README.md
```


---

# Conclusion

The FinOps automation workflow was successfully implemented.

The solution automatically provides:

- Daily cost visibility
- Waste detection
- Scheduled reporting
- Email notifications
- Weekly cloud governance insights

This implementation demonstrates a practical AWS FinOps automation pattern suitable for production cloud environments.