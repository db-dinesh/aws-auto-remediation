import os
import boto3
from botocore.exceptions import ClientError

iam = boto3.client("iam")
sns = boto3.client("sns")


def has_console_login(name):
    try:
        iam.get_login_profile(UserName=name)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchEntity":
            return False
        raise


def lambda_handler(event, context):
    missing = []

    paginator = iam.get_paginator("list_users")
    for page in paginator.paginate():
        for user in page["Users"]:
            name = user["UserName"]
            if not has_console_login(name):
                continue
            devices = iam.list_mfa_devices(UserName=name)["MFADevices"]
            if not devices:
                missing.append(name)

    if missing:
        message = (
            "These IAM users can log in to the console but have no MFA:\n"
            + "\n".join(missing)
        )
        sns.publish(
            TopicArn=os.environ["SNS_TOPIC_ARN"],
            Subject="IAM users without MFA",
            Message=message,
        )
        print(message)
    else:
        print("All console users have MFA")
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "iam:ListUsers",
        "iam:GetLoginProfile",
        "iam:ListMFADevices"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": "sns:Publish",
      "Resource": "arn:aws:sns:ap-south-1:459141724689:security-alerts"
    }
  ]
}
