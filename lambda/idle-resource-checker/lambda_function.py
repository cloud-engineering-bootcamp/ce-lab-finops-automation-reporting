import boto3
import os
from datetime import datetime, timezone

def lambda_handler(event, context):
    ec2 = boto3.client("ec2")
    sns = boto3.client("sns")
    findings = {"unattached_volumes": [], "stopped_instances": [], "unused_eips": []}

    # 1. Unattached EBS volumes
    vols = ec2.describe_volumes(Filters=[{"Name": "status", "Values": ["available"]}])
    for vol in vols["Volumes"]:
        findings["unattached_volumes"].append(f"{vol['VolumeId']} ({vol['Size']}GB)")

    # 2. Stopped EC2 instances
    instances = ec2.describe_instances(Filters=[{"Name": "instance-state-name", "Values": ["stopped"]}])
    for res in instances["Reservations"]:
        for inst in res["Instances"]:
            findings["stopped_instances"].append(inst["InstanceId"])

    # 3. Unused Elastic IPs
    eips = ec2.describe_addresses()
    for addr in eips["Addresses"]:
        if "InstanceId" not in addr and "NetworkInterfaceId" not in addr:
            findings["unused_eips"].append(addr["PublicIp"])

    total = len(findings["unattached_volumes"]) + len(findings["stopped_instances"]) + len(findings["unused_eips"])
    
    report = f"=== Idle Resource Report — {datetime.now(timezone.utc).date()} ===\n"
    report += f"Total Findings: {total}\n\n"
    report += f"Unattached Volumes: {findings['unattached_volumes'] if findings['unattached_volumes'] else 'None'}\n"
    report += f"Stopped Instances: {findings['stopped_instances'] if findings['stopped_instances'] else 'None'}\n"
    report += f"Unused EIPs: {findings['unused_eips'] if findings['unused_eips'] else 'None'}\n"

    sns.publish(
        TopicArn=os.environ["SNS_TOPIC_ARN"],
        Subject=f"FinOps Alert: {total} Idle Resources Found",
        Message=report
    )
    return {"statusCode": 200, "total_findings": total}
