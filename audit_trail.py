# audit_trail.py
# Read CloudTrail — "who did what, when" (read-only).
# CloudTrail is AWS's security camera: every API action is logged.

from connect_client import connect_from_env
from datetime import datetime, timedelta, timezone

# Connect to the CLIENT's account (session default region = ap-south-1)
session = connect_from_env()

ct = session.client("cloudtrail")

DAYS_BACK = 30   # how far back to look (free event history goes ~90 days)

# Actions worth watching — create/delete/change ("mutating") events
WATCH = {
    "RunInstances", "TerminateInstances", "StopInstances",
    "CreateBucket", "DeleteBucket", "PutBucketPolicy", "PutBucketAcl",
    "CreateUser", "DeleteUser", "CreateRole", "DeleteRole",
    "AttachUserPolicy", "AttachRolePolicy", "CreateAccessKey",
    "AuthorizeSecurityGroupIngress",
}

start = datetime.now(timezone.utc) - timedelta(days=DAYS_BACK)

print(f"=== CloudTrail: notable actions in the last {DAYS_BACK} days ===\n")

paginator = ct.get_paginator("lookup_events")
found = False
for page in paginator.paginate(StartTime=start, EndTime=datetime.now(timezone.utc)):
    for event in page["Events"]:
        name = event["EventName"]
        if name in WATCH:
            who  = event.get("Username", "unknown")
            when = event["EventTime"].strftime("%Y-%m-%d %H:%M")
            print(f"  {when}   {who:18} {name}")
            found = True

if not found:
    print("  No notable create/delete/change actions in this window.")