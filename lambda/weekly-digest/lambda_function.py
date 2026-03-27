import boto3
import os
from datetime import datetime, timedelta

def lambda_handler(event, context):
    ce = boto3.client("ce", region_name="us-east-1")
    ec2 = boto3.client("ec2")
    sns = boto3.client("sns")
    
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    
    # 1. Fetch Weekly Costs
    costs = ce.get_cost_and_usage(
        TimePeriod={"Start": week_ago.isoformat(), "End": today.isoformat()},
        Granularity="DAILY",
        Metrics=["UnblendedCost"]
    )
    weekly_total = sum(float(day["Total"]["UnblendedCost"]["Amount"]) for day in costs["ResultsByTime"])
    
    # 2. Fetch Idle Resource Counts
    vols = ec2.describe_volumes(Filters=[{"Name": "status", "Values": ["available"]}])
    eips = ec2.describe_addresses()
    idle_vols = len(vols["Volumes"])
    idle_eips = sum(1 for a in eips["Addresses"] if "InstanceId" not in a and "NetworkInterfaceId" not in a)
    
    # 3. Format the Digest
    report = f"=== FINOPS WEEKLY DIGEST — Week of {week_ago} ===\n"
    report += f"{'='*45}\n"
    report += f"TOTAL WEEKLY SPEND:   \${weekly_total:.2f}\n"
    report += f"IDLE EBS VOLUMES:     {idle_vols}\n"
    report += f"UNUSED ELASTIC IPs:   {idle_eips}\n"
    report += f"{'='*45}\n"
    report += "Action: Review these resources to optimize your AWS bill!\n"

    sns.publish(
        TopicArn=os.environ["SNS_TOPIC_ARN"],
        Subject=f"Weekly FinOps Digest — Spend: \${weekly_total:.2f}",
        Message=report
    )
    return {"statusCode": 200, "weekly_total": weekly_total}
