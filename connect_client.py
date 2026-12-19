# connect_client.py
# Corewing — connect to a CLIENT's AWS account with read-only, TEMPORARY access.
# Uses STS AssumeRole, so you never hold the client's secret keys.
# Returns a ready boto3 Session your other FinOps scripts can use directly.
import os
import boto3
from botocore.exceptions import ClientError

def connect(role_arn, external_id=None, region="us-east-1"):    
    """
    Assume the client's read-only role and return a ready-to-use boto3 Session.

    role_arn    : the client's role ARN, e.g.
                  "arn:aws:iam::CLIENT_ID:role/CorewingReadOnly"
    external_id : "the client's unique external ID"
    region      : default region for the returned session
    """
    sts = boto3.client("sts")

    params = {
        "RoleArn": role_arn,
        "RoleSessionName": "corewing-audit",   # shows up in the client's CloudTrail
    }
    if external_id:
        params["ExternalId"] = external_id

    # Borrow the role -> get TEMPORARY credentials (expire in ~1 hour)
    try:
        creds = sts.assume_role(**params)["Credentials"]
    except ClientError as e:
        code = e.response["Error"]["Code"]
        raise SystemExit(f"[connect] Could not assume role: {code} "
                         f"— check the Role ARN and External ID with the client.")
    

    # Build a session from those temporary credentials
    session = boto3.Session(
        aws_access_key_id=creds["AccessKeyId"],
        aws_secret_access_key=creds["SecretAccessKey"],
        aws_session_token=creds["SessionToken"],
        region_name=region,
    )
    return session

def connect_from_env():
    """Connect using client details from environment variables.
    Set these per client (never hardcode them in the file):
      CLIENT_ROLE_ARN      (required)
      CLIENT_EXTERNAL_ID   (required if the role uses one)
      CLIENT_REGION        (optional, defaults to us-east-1)
    """
    role_arn    = os.environ.get("CLIENT_ROLE_ARN")
    external_id = os.environ.get("CLIENT_EXTERNAL_ID")
    region      = os.environ.get("CLIENT_REGION", "us-east-1")

    if not role_arn:
        raise SystemExit(
            "Set the client env vars first. In PowerShell:\n"
            '  $env:CLIENT_ROLE_ARN    = "arn:aws:iam::CLIENT_ID:role/CorewingReadOnly"\n'
            '  $env:CLIENT_EXTERNAL_ID = "their-external-id"\n'
            '  $env:CLIENT_REGION      = "ap-south-1"'
        )
    return connect(role_arn, external_id, region=region)

# --- Demo: run this file directly to test a connection ---
if __name__ == "__main__":
    # Fill in the client's details. NEVER commit real values to GitHub.
    session = connect_from_env()

    # Prove it worked: whose account are we in now?
    who = session.client("sts").get_caller_identity()
    print(f"Connected to client account: {who['Account']}")

    # Sanity check: count their running EC2 instances
    ec2 = session.client("ec2")
    reservations = ec2.describe_instances(
        Filters=[{"Name": "instance-state-name", "Values": ["running"]}]
    )["Reservations"]
    count = sum(len(r["Instances"]) for r in reservations)
    print(f"Running EC2 instances in their account: {count}")