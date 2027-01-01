import json
import os
import boto3

cloudtrail = boto3.client("cloudtrail")
sns = boto3.client("sns")

SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]


def lambda_handler(event, context):

    detail = event.get("detail", {})
    event_name = detail.get("eventName")

    request_parameters = detail.get("requestParameters") or {}

    trail_name = (
        request_parameters.get("name")
        or request_parameters.get("trailName")
    )

    if event_name == "StopLogging":

        if not trail_name:
            raise ValueError("CloudTrail trail name not found")

        cloudtrail.start_logging(
            Name=trail_name
        )

        message = (
            f"CloudTrail logging was stopped for {trail_name}. "
            "Automatic remediation completed. "
            "Logging has been enabled again."
        )

        subject = "CloudTrail Logging Restored"

    elif event_name == "DeleteTrail":

        message = (
            f"WARNING: CloudTrail trail deletion detected. "
            f"Trail name: {trail_name or 'Unknown'}. "
            "Automatic recovery was not performed. "
            "Please investigate and recreate the trail if required."
        )

        subject = "ALERT: CloudTrail Trail Deleted"

    else:
        return {
            "statusCode": 200,
            "body": "Event ignored"
        }

    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=subject,
        Message=message
    )

    return {
        "statusCode": 200,
        "body": json.dumps({
            "event": event_name,
            "trail": trail_name,
            "status": "Notification sent"
        })
    }
        
    }
