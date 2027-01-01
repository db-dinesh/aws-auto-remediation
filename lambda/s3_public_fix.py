import os
import boto3
from botocore.exceptions import ClientError

s3 = boto3.client("s3")
sns = boto3.client("sns")

SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]

def already_blocked(bucket):
    try:
        cfg = s3.get_public_access_block(Bucket=bucket)
        return all(cfg["PublicAccessBlockConfiguration"].values())
    except ClientError:
        return False

def lambda_handler(event, context):
    bucket = event["detail"]["requestParameters"]["bucketName"]

    if already_blocked(bucket):
        return {"status": "already safe", "bucket": bucket}

    s3.put_public_access_block(
        Bucket=bucket,
        PublicAccessBlockConfiguration={
            "BlockPublicAcls": True,
            "IgnorePublicAcls": True,
            "BlockPublicPolicy": True,
            "RestrictPublicBuckets": True,
        },
    )

    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject="S3 bucket fixed",
        Message=f"Bucket {bucket} was changed. Block Public Access was turned on again.",
    )

    return {"status": "fixed", "bucket": bucket}
