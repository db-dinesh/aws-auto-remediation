import os
import boto3

ec2 = boto3.client("ec2")
sns = boto3.client("sns")

RISKY_PORTS = [22, 3389]
OPEN_V4 = "0.0.0.0/0"
OPEN_V6 = "::/0"


def get_group_id(detail):
    params = detail.get("requestParameters") or {}
    if params.get("groupId"):
        return params["groupId"]
    modify = params.get("ModifySecurityGroupRulesRequest") or {}
    return modify.get("GroupId")


def is_risky(perm):
    proto = str(perm.get("IpProtocol"))
    if proto == "-1":
        return True
    if proto not in ("tcp", "6"):
        return False
    start = perm.get("FromPort")
    end = perm.get("ToPort")
    if start is None or end is None:
        return False
    return any(start <= p <= end for p in RISKY_PORTS)


def lambda_handler(event, context):
    detail = event.get("detail", {})
    group_id = get_group_id(detail)
    if not group_id:
        print("No group id found in event")
        return

    group = ec2.describe_security_groups(GroupIds=[group_id])["SecurityGroups"][0]
    removed = []

    for perm in group.get("IpPermissions", []):
        if not is_risky(perm):
            continue

        v4 = [r for r in perm.get("IpRanges", []) if r.get("CidrIp") == OPEN_V4]
        v6 = [r for r in perm.get("Ipv6Ranges", []) if r.get("CidrIpv6") == OPEN_V6]
        if not v4 and not v6:
            continue

        revoke = {"IpProtocol": perm["IpProtocol"]}
        if "FromPort" in perm:
            revoke["FromPort"] = perm["FromPort"]
        if "ToPort" in perm:
            revoke["ToPort"] = perm["ToPort"]
        if v4:
            revoke["IpRanges"] = [{"CidrIp": OPEN_V4}]
        if v6:
            revoke["Ipv6Ranges"] = [{"CidrIpv6": OPEN_V6}]

        ec2.revoke_security_group_ingress(GroupId=group_id, IpPermissions=[revoke])
        removed.append(
            "protocol " + str(perm["IpProtocol"])
            + " ports " + str(perm.get("FromPort", "all"))
            + "-" + str(perm.get("ToPort", "all"))
        )

    if removed:
        message = (
            "Security group fixed: " + group_id + "\n"
            "Removed open rules: " + ", ".join(removed)
        )
        sns.publish(
            TopicArn=os.environ["SNS_TOPIC_ARN"],
            Subject="Open security group rule removed",
            Message=message,
        )
        print(message)
    else:
        print("Nothing risky found in " + group_id)


