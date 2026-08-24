import boto3
import os
from datetime import datetime, timedelta, timezone
 
def lambda_handler(event, context):
    ec2 = boto3.client("ec2")
    sns = boto3.client("sns")
    dry_run = os.environ.get("DRY_RUN", "true").lower() == "true"
 
    actions = []
    mode = "DRY RUN" if dry_run else "LIVE"
 
    addresses = ec2.describe_addresses()
    for addr in addresses["Addresses"]:
        if "InstanceId" not in addr and "NetworkInterfaceId" not in addr:
            alloc_id = addr["AllocationId"]
            if not dry_run:
                ec2.release_address(AllocationId=alloc_id)
            actions.append(f"{'[DRY RUN] ' if dry_run else ''}Released EIP {addr['PublicIp']} ({alloc_id})")
 
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    volumes = ec2.describe_volumes(Filters=[{"Name": "status", "Values": ["available"]}])
    for vol in volumes["Volumes"]:
        if vol["CreateTime"] < cutoff:
            if not dry_run:
                ec2.delete_volume(VolumeId=vol["VolumeId"])
            actions.append(
                f"{'[DRY RUN] ' if dry_run else ''}Deleted volume {vol['VolumeId']} "
                f"({vol['Size']}GB, created {vol['CreateTime'].strftime('%Y-%m-%d')})"
            )
 
    report = f"=== Auto-Cleanup Report ({mode}) ===\nActions: {len(actions)}\n\n"
    report += "\n".join(actions) if actions else "No resources to clean up."
 
    topic_arn = os.environ["SNS_TOPIC_ARN"]
    sns.publish(TopicArn=topic_arn, Subject=f"Auto-Cleanup ({mode}) — {len(actions)} actions", Message=report)
 
    return {"mode": mode, "actions_taken": len(actions), "details": actions}