# security_audit.py
# Security posture audit — flag common AWS risks (read-only, reports only).
# Pairs with the cost audit: offer clients a combined "cost + security" review.

from connect_client import connect_from_env
from datetime import datetime, timezone
from botocore.exceptions import ClientError

# Connect to the CLIENT's account (session default region = ap-south-1)
session = connect_from_env()

iam = session.client("iam")
s3  = session.client("s3")

# Fetch ALL users once, paginated (handles >100 users)
users = []
for page in iam.get_paginator("list_users").paginate():
    users.extend(page["Users"])

KEY_MAX_AGE_DAYS = 90   # access keys older than this should be rotated

print("=== Security Posture Audit ===\n")

# --- CHECK 1: IAM users without MFA ---
print("[1] IAM users WITHOUT MFA (password-only login = risk):")
found = False
for user in users:
    name = user["UserName"]
    mfa = iam.list_mfa_devices(UserName=name)["MFADevices"]
    if not mfa:
        print(f"    - {name}: NO MFA")
        found = True
if not found:
    print("    All users have MFA.")

# --- CHECK 2: Old access keys ---
print(f"\n[2] Access keys older than {KEY_MAX_AGE_DAYS} days (should be rotated):")
found = False
for user in users:
    name = user["UserName"]
    for key in iam.list_access_keys(UserName=name)["AccessKeyMetadata"]:
        age = (datetime.now(timezone.utc) - key["CreateDate"]).days
        if age > KEY_MAX_AGE_DAYS:
            print(f"    - {name}: key ...{key['AccessKeyId'][-4:]} is {age} days old")
            found = True
if not found:
    print("    No stale keys.")

# --- CHECK 3: Public S3 buckets ---
print("\n[3] PUBLIC S3 buckets (open to the internet = data-leak risk):")
found = False
for b in s3.list_buckets()["Buckets"]:
    name = b["Name"]
    try:
        status = s3.get_bucket_policy_status(Bucket=name)["PolicyStatus"]
        if status["IsPublic"]:
            print(f"    - {name}: PUBLIC")
            found = True
    except ClientError:
        pass   # no bucket policy (or no access) = not public via policy
if not found:
    print("    No public buckets found.")

print("\n=== End of security audit ===")